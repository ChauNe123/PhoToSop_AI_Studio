"""Adobe Photoshop 2024 Local COM + ExtendScript + Action Manager Bridge.

100% Local via Windows COM (`win32com.client`), zero Adobe Cloud interaction.
All ExtendScript emitted by this module is strictly ES3-compatible and uses
Unicode-safe JSON escaping so Vietnamese text renders without mojibake.
"""

from __future__ import annotations

import ctypes
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import pythoncom
    import pywintypes
    import win32com.client
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "pywin32 (win32com) is required for PS2024Bridge. "
        "Run with the Python environment that has pywin32 installed."
    ) from exc


def _is_photoshop_running() -> bool:
    """Fast check whether Photoshop.exe is currently running (Windows)."""
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq Photoshop.exe", "/FO", "CSV", "/NH"],
            text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return "Photoshop.exe" in out
    except Exception:
        return False


def _has_any_photoshop_window() -> bool:
    """Check if Photoshop's main desktop window ('Photoshop' class) exists."""
    try:
        hwnd = ctypes.windll.user32.FindWindowW("Photoshop", None)
        return bool(hwnd)
    except Exception:
        return False


def _cleanup_ghost_embedding_photoshop() -> None:
    """Terminate orphaned headless/windowless `Photoshop.exe` processes when no desktop window exists.

    Cleans up both `/Automation -Embedding` zombies and any hung `Photoshop.exe`
    whose `MainWindowHandle == 0` so COM attach never hangs on a dead instance.
    """
    if _has_any_photoshop_window():
        return
    try:
        ps_cmd = (
            "Get-Process -Name 'Photoshop' -ErrorAction SilentlyContinue "
            "| Where-Object { $_.MainWindowHandle -eq 0 } "
            "| ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue }; "
            "Get-CimInstance Win32_Process -Filter \"Name='Photoshop.exe'\" "
            "| Where-Object { $_.CommandLine -match 'Embedding' } "
            "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            timeout=6,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except Exception:
        pass


DEFAULT_PS2024_EXE = Path(r"D:\photoshop\Adobe Photoshop 2024\Photoshop.exe")
PS_PROGIDS = (
    "Photoshop.Application.180",
    "Photoshop.Application",
)

# Ordered from bottom ([01]) to top ([06]) per MASTER_PLAN_V4_PS2024.md Section 4
STANDARD_GROUPS: Tuple[str, ...] = (
    "[01] BACKGROUND & ENVIRONMENT",
    "[02] SHADOWS (CONTACT & CAST)",
    "[03] MAIN SUBJECTS (SMART OBJECTS)",
    "[04] ATMOSPHERE & LIGHT EFFECTS",
    "[05] TYPOGRAPHY & BADGES",
    "[06] GLOBAL COLOR GRADING",
)

BLEND_MODE_MAP: Dict[str, str] = {
    "normal": "BlendMode.NORMAL",
    "multiply": "BlendMode.MULTIPLY",
    "screen": "BlendMode.SCREEN",
    "overlay": "BlendMode.OVERLAY",
    "soft_light": "BlendMode.SOFTLIGHT",
    "softlight": "BlendMode.SOFTLIGHT",
    "hard_light": "BlendMode.HARDLIGHT",
    "hardlight": "BlendMode.HARDLIGHT",
    "color_dodge": "BlendMode.COLORDODGE",
    "colordodge": "BlendMode.COLORDODGE",
    "linear_dodge": "BlendMode.LINEARDODGE",
    "lineardodge": "BlendMode.LINEARDODGE",
    "darken": "BlendMode.DARKEN",
    "lighten": "BlendMode.LIGHTEN",
    "color_burn": "BlendMode.COLORBURN",
    "linear_burn": "BlendMode.LINEARBURN",
    "difference": "BlendMode.DIFFERENCE",
    "exclusion": "BlendMode.EXCLUSION",
    "hue": "BlendMode.HUE",
    "saturation": "BlendMode.SATURATION",
    "color": "BlendMode.COLORBLEND",
    "luminosity": "BlendMode.LUMINOSITY",
    "pass_through": "BlendMode.PASSTHROUGH",
    "passthrough": "BlendMode.PASSTHROUGH",
}


class PS2024Error(RuntimeError):
    """Raised when an Adobe Photoshop 2024 COM or ExtendScript operation fails."""


def _js(value: Any) -> str:
    """Serialize any Python value to an ES3-safe ASCII JavaScript literal."""
    return json.dumps(value, ensure_ascii=True)


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def _posix_path(path: str | Path) -> str:
    return str(Path(path).resolve()).replace("\\", "/")


def _normalize_ps_text(text: str) -> str:
    """Normalize CRLF/LF newlines to CR (\\r) required by Photoshop textItem.contents (prevents tofu boxes)."""
    return str(text).replace("\r\n", "\r").replace("\n", "\r")


# ---------------------------------------------------------------------------
# ES3 ExtendScript Runtime Prelude (injected into every DoJavaScript call)
# ---------------------------------------------------------------------------
_JSX_PRELUDE = r"""
function __escStr(s) {
    var out = '"';
    for (var i = 0; i < s.length; i++) {
        var c = s.charCodeAt(i);
        if (c === 34) { out += '\\"'; }
        else if (c === 92) { out += '\\\\'; }
        else if (c === 8) { out += '\\b'; }
        else if (c === 12) { out += '\\f'; }
        else if (c === 10) { out += '\\n'; }
        else if (c === 13) { out += '\\r'; }
        else if (c === 9) { out += '\\t'; }
        else if (c < 32 || c > 126) {
            var h = c.toString(16);
            while (h.length < 4) { h = '0' + h; }
            out += '\\u' + h;
        } else {
            out += s.charAt(i);
        }
    }
    return out + '"';
}

function __toJson(v) {
    if (v === null || v === undefined) { return 'null'; }
    var t = typeof v;
    if (t === 'boolean') { return v ? 'true' : 'false'; }
    if (t === 'number') { return isFinite(v) ? String(v) : 'null'; }
    if (t === 'string') { return __escStr(v); }
    if (v instanceof Array) {
        var arr = [];
        for (var i = 0; i < v.length; i++) {
            arr.push(__toJson(v[i]));
        }
        return '[' + arr.join(',') + ']';
    }
    var parts = [];
    for (var k in v) {
        if (v.hasOwnProperty(k)) {
            var val = v[k];
            if (typeof val !== 'function' && typeof val !== 'undefined') {
                parts.push(__escStr(String(k)) + ':' + __toJson(val));
            }
        }
    }
    return '{' + parts.join(',') + '}';
}

function cTID(s) { return app.charIDToTypeID(s); }
function sTID(s) { return app.stringIDToTypeID(s); }

function __selectLayerById(id) {
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putIdentifier(cTID('Lyr '), id);
    desc.putReference(cTID('null'), ref);
    desc.putBoolean(cTID('MkVs'), false);
    executeAction(cTID('slct'), desc, DialogModes.NO);
}

function __findLayerById(container, id) {
    for (var i = 0; i < container.layers.length; i++) {
        var lyr = container.layers[i];
        if (lyr.id === id) { return lyr; }
        if (lyr.typename === 'LayerSet') {
            var found = __findLayerById(lyr, id);
            if (found) { return found; }
        }
    }
    return null;
}

function __findLayerByName(container, name) {
    for (var i = 0; i < container.layers.length; i++) {
        var lyr = container.layers[i];
        if (lyr.name === name) { return lyr; }
        if (lyr.typename === 'LayerSet') {
            var found = __findLayerByName(lyr, name);
            if (found) { return found; }
        }
    }
    return null;
}

function __findGroupByName(container, name) {
    if (!name) { return null; }
    var lowTarget = String(name).toLowerCase();
    var hasNumPrefix = (name.length >= 4 && name.charAt(0) === '[' && name.charAt(3) === ']');
    var prefix = hasNumPrefix ? lowTarget.substring(0, 4) : '';
    var prefixMatch = null;
    function walk(parent) {
        for (var i = 0; i < parent.layerSets.length; i++) {
            var grp = parent.layerSets[i];
            var gl = String(grp.name).toLowerCase();
            if (grp.name === name || gl === lowTarget) { return grp; }
            if (hasNumPrefix && !prefixMatch && gl.indexOf(prefix) === 0) {
                prefixMatch = grp;
            }
            var found = walk(grp);
            if (found) { return found; }
        }
        return null;
    }
    return walk(container) || prefixMatch;
}

function __ensureGroup(doc, name, parentName) {
    var existing = __findGroupByName(doc, name);
    if (existing) { return existing; }
    var target = doc;
    if (parentName) {
        var p = __findGroupByName(doc, parentName);
        if (p) { target = p; }
    }
    var g = target.layerSets.add();
    g.name = name;
    return g;
}

function __moveIntoGroup(doc, layer, groupName) {
    if (!groupName) { return; }
    var grp = __ensureGroup(doc, groupName, null);
    if (layer.parent !== grp) {
        layer.move(grp, ElementPlacement.INSIDE);
    }
}

function __setClippingMask(layerId, enabled, targetId) {
    var doc = app.activeDocument;
    var lyr = __findLayerById(doc, layerId);
    if (enabled && lyr && targetId !== undefined && targetId !== null) {
        var tgt = __findLayerById(doc, targetId);
        if (tgt && tgt.id !== lyr.id) {
            try { lyr.move(tgt, ElementPlacement.PLACEBEFORE); } catch (eM) {}
        }
    }
    __selectLayerById(layerId);
    var desc = new ActionDescriptor();
    var ref = new ActionReference();
    ref.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
    desc.putReference(cTID('null'), ref);
    try {
        executeAction(enabled ? cTID('GrpL') : cTID('Ungr'), desc, DialogModes.NO);
    } catch (eG) {}
    if (lyr && lyr.typename === 'ArtLayer') {
        try {
            if (enabled && !lyr.grouped) { lyr.grouped = true; }
            else if (!enabled && lyr.grouped) { lyr.grouped = false; }
        } catch (eD) {}
    }
}

function __applyBlendMode(layer, modeStr) {
    if (!modeStr) { return; }
    var m = String(modeStr).toLowerCase();
    var map = {
        'normal': BlendMode.NORMAL,
        'multiply': BlendMode.MULTIPLY,
        'screen': BlendMode.SCREEN,
        'overlay': BlendMode.OVERLAY,
        'soft_light': BlendMode.SOFTLIGHT,
        'softlight': BlendMode.SOFTLIGHT,
        'hard_light': BlendMode.HARDLIGHT,
        'hardlight': BlendMode.HARDLIGHT,
        'color_dodge': BlendMode.COLORDODGE,
        'colordodge': BlendMode.COLORDODGE,
        'linear_dodge': BlendMode.LINEARDODGE,
        'lineardodge': BlendMode.LINEARDODGE,
        'darken': BlendMode.DARKEN,
        'lighten': BlendMode.LIGHTEN,
        'color_burn': BlendMode.COLORBURN,
        'linear_burn': BlendMode.LINEARBURN,
        'difference': BlendMode.DIFFERENCE,
        'exclusion': BlendMode.EXCLUSION,
        'hue': BlendMode.HUE,
        'saturation': BlendMode.SATURATION,
        'color': BlendMode.COLORBLEND,
        'luminosity': BlendMode.LUMINOSITY,
        'pass_through': BlendMode.PASSTHROUGH,
        'passthrough': BlendMode.PASSTHROUGH
    };
    if (map[m]) { layer.blendMode = map[m]; }
}

function __layerMeta(layer) {
    var b = [0, 0, 0, 0];
    try {
        b = [
            Math.round(layer.bounds[0].as('px')),
            Math.round(layer.bounds[1].as('px')),
            Math.round(layer.bounds[2].as('px')),
            Math.round(layer.bounds[3].as('px'))
        ];
    } catch (e) {}
    return {
        id: layer.id,
        name: layer.name,
        typename: layer.typename,
        kind: (layer.typename === 'LayerSet') ? 'GROUP' : String(layer.kind),
        visible: !!layer.visible,
        opacity: Math.round(layer.opacity * 10) / 10,
        grouped: (layer.typename === 'ArtLayer') ? !!layer.grouped : false,
        bounds: b
    };
}

function __makeRgbDesc(r, g, b) {
    var c = new ActionDescriptor();
    c.putDouble(cTID('Rd  '), r);
    c.putDouble(cTID('Grn '), g);
    c.putDouble(cTID('Bl  '), b);
    return c;
}

function __getCurrentToolId() {
    try {
        var ref = new ActionReference();
        ref.putProperty(cTID('Prpr'), sTID('tool'));
        ref.putEnumerated(cTID('capp'), cTID('Ordn'), cTID('Trgt'));
        var desc = executeActionGet(ref);
        return typeIDToStringID(desc.getEnumerationType(sTID('tool')));
    } catch (e) {
        return '';
    }
}

function __getLayerAMFlags(layerId) {
    var out = { has_mask: false, has_vector_mask: false, effects: [], is_smart_object: false };
    try {
        var ref = new ActionReference();
        ref.putIdentifier(cTID('Lyr '), layerId);
        var d = executeActionGet(ref);
        if (d.hasKey(sTID('hasUserMask'))) { out.has_mask = d.getBoolean(sTID('hasUserMask')); }
        if (d.hasKey(sTID('hasVectorMask'))) { out.has_vector_mask = d.getBoolean(sTID('hasVectorMask')); }
        if (d.hasKey(sTID('smartObject'))) { out.is_smart_object = true; }
        if (d.hasKey(cTID('Lefx'))) {
            var fx = d.getObjectValue(cTID('Lefx'));
            var fxKeys = [
                ['DrSh', 'dropShadow'],
                ['IrSh', 'innerShadow'],
                ['OrGl', 'outerGlow'],
                ['IrGl', 'innerGlow'],
                ['ebbl', 'bevelEmboss'],
                ['FrFX', 'stroke'],
                ['SoFi', 'colorOverlay'],
                ['GrFl', 'gradientOverlay'],
                ['patternFill', 'patternOverlay'],
                ['ChFX', 'satin']
            ];
            for (var i = 0; i < fxKeys.length; i++) {
                var tid = (fxKeys[i][0].length === 4) ? cTID(fxKeys[i][0]) : sTID(fxKeys[i][0]);
                if (fx.hasKey(tid)) {
                    try {
                        var sub = fx.getObjectValue(tid);
                        if (!sub.hasKey(cTID('enab')) || sub.getBoolean(cTID('enab'))) {
                            out.effects.push(fxKeys[i][1]);
                        }
                    } catch (e2) {
                        out.effects.push(fxKeys[i][1]);
                    }
                }
            }
        }
    } catch (e) {}
    return out;
}
"""


class PS2024Bridge:
    """Windows COM + ExtendScript/Action Manager bridge for Adobe Photoshop 2024."""

    def __init__(
        self,
        ps_exe: Path | str = DEFAULT_PS2024_EXE,
        auto_launch: bool = True,
        launch_timeout_sec: float = 90.0,
    ) -> None:
        self.ps_exe = Path(ps_exe)
        self.auto_launch = auto_launch
        self.launch_timeout_sec = launch_timeout_sec
        self._app: Any = None
        self._installed_fonts_cache: Optional[List[Dict[str, str]]] = None

    # ------------------------------------------------------------------
    # Connection & Low-level ExtendScript Runner
    # ------------------------------------------------------------------
    def connect(self, force_reconnect: bool = False) -> Any:
        """Attach to running visible Photoshop 2024 instance or launch locally first.

        IMPORTANT: Never call COM `Dispatch()` when Photoshop is not running, because
        Windows COM spawns `Photoshop.exe /Automation -Embedding` (an invisible headless
        ghost process that hangs on exit). Instead, always launch `Photoshop.exe` as a
        normal visible desktop process first, wait for its main window, then attach via
        `win32com.client.Dispatch("Photoshop.Application.180")`.
        """
        if self._app is not None and not force_reconnect:
            try:
                _ = self._app.Version
                return self._app
            except Exception:
                self._app = None

        try:
            pythoncom.CoInitialize()
        except Exception:
            pass

        _cleanup_ghost_embedding_photoshop()
        if not _is_photoshop_running():
            if not self.auto_launch:
                raise PS2024Error("Adobe Photoshop 2024 is not running and auto_launch=False.")
            if not self.ps_exe.exists():
                raise PS2024Error(f"Adobe Photoshop 2024 executable not found: {self.ps_exe}")

            try:
                os.startfile(str(self.ps_exe))  # Launch via Windows Shell as normal desktop GUI
            except Exception:
                flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(
                    subprocess, "CREATE_NEW_PROCESS_GROUP", 0
                )
                subprocess.Popen([str(self.ps_exe)], close_fds=True, creationflags=flags)

            deadline = time.time() + self.launch_timeout_sec
            while time.time() < deadline:
                if _has_any_photoshop_window():
                    time.sleep(2.0)  # Let COM LocalServer32 finish registering
                    break
                time.sleep(0.5)
            else:
                raise PS2024Error(
                    f"Timed out waiting {self.launch_timeout_sec}s for Photoshop 2024 main window ({self.ps_exe})."
                )

        # Attach to the running singleton Photoshop COM server via Dispatch
        last_err: Optional[Exception] = None
        attach_deadline = time.time() + min(30.0, self.launch_timeout_sec)
        while time.time() < attach_deadline:
            for prog_id in PS_PROGIDS:
                try:
                    app = win32com.client.Dispatch(prog_id)
                    _ = app.Version
                    self._app = app
                    return self._app
                except Exception as exc:
                    last_err = exc
            time.sleep(0.5)

        raise PS2024Error(
            f"Unable to attach to Adobe Photoshop 2024 COM (progids={PS_PROGIDS}): {last_err}"
        )

    def is_connected(self) -> bool:
        try:
            app = self.connect()
            _ = app.Version
            return True
        except Exception:
            return False

    def eval_jsx(self, body_js: str, retries: int = 4) -> Any:
        """Execute ExtendScript body wrapped with ES3 JSON prelude and DialogModes.NO."""
        script = (
            _JSX_PRELUDE
            + "\n(function() {\n"
            + "  var __prevDialogs = app.displayDialogs;\n"
            + "  var __prevUnits = app.preferences.rulerUnits;\n"
            + "  app.displayDialogs = DialogModes.NO;\n"
            + "  app.preferences.rulerUnits = Units.PIXELS;\n"
            + "  try {\n"
            + "    var __res = (function() {\n"
            + body_js
            + "\n    })();\n"
            + "    return __toJson({ ok: true, data: __res });\n"
            + "  } catch (e) {\n"
            + "    return __toJson({ ok: false, error: String(e && e.message ? e.message : e), line: (e && e.line) ? e.line : -1 });\n"
            + "  } finally {\n"
            + "    try { app.displayDialogs = __prevDialogs; } catch (e1) {}\n"
            + "    try { app.preferences.rulerUnits = __prevUnits; } catch (e2) {}\n"
            + "  }\n"
            + "})();\n"
        )

        last_exc: Optional[Exception] = None
        for attempt in range(retries):
            app = self.connect(force_reconnect=(attempt > 0))
            try:
                raw = app.DoJavaScript(script)
                if raw is None or raw == "":
                    return None
                parsed = json.loads(raw)
                if not isinstance(parsed, dict):
                    return parsed
                if not parsed.get("ok", False):
                    raise PS2024Error(
                        f"ExtendScript error (line {parsed.get('line')}): {parsed.get('error')}"
                    )
                return parsed.get("data")
            except PS2024Error:
                raise
            except pywintypes.com_error as exc:
                last_exc = exc
                # RPC_E_CALL_REJECTED (-2147418111) or Server Busy -> retry with backoff
                time.sleep(0.35 * (attempt + 1))
            except Exception as exc:
                last_exc = exc
                time.sleep(0.25 * (attempt + 1))

        raise PS2024Error(f"COM DoJavaScript failed after {retries} attempts: {last_exc}")

    # ------------------------------------------------------------------
    # 1. App & Document Management
    # ------------------------------------------------------------------
    def get_app_info(self) -> Dict[str, Any]:
        return self.eval_jsx(
            """
            var docs = [];
            for (var i = 0; i < app.documents.length; i++) {
                var d = app.documents[i];
                var p = '';
                try { p = d.fullName.fsName; } catch (e) {}
                docs.push({ name: d.name, path: p, width: Math.round(d.width.as('px')), height: Math.round(d.height.as('px')) });
            }
            var activeName = '';
            var activePath = '';
            var activeLayer = null;
            if (app.documents.length > 0) {
                var ad = app.activeDocument;
                activeName = ad.name;
                try { activePath = ad.fullName.fsName; } catch (e) {}
                try {
                    var al = ad.activeLayer;
                    if (al) {
                        var isGrp = (al.typename === 'LayerSet');
                        activeLayer = {
                            id: al.id,
                            name: al.name,
                            kind: isGrp ? 'GROUP' : String(al.kind),
                            is_group: isGrp
                        };
                    }
                } catch (eL) {}
            }
            return {
                name: app.name,
                version: app.version,
                documents_count: app.documents.length,
                active_document: activeName,
                active_path: activePath,
                active_layer: activeLayer,
                current_tool: __getCurrentToolId(),
                documents: docs
            };
            """
        )

    def get_current_tool(self) -> str:
        return self.eval_jsx("return __getCurrentToolId();")

    def create_document(
        self,
        name: str,
        width: int = 1080,
        height: int = 1080,
        resolution: float = 72.0,
        fill_mode: str = "white",
    ) -> Dict[str, Any]:
        fill_map = {
            "white": "DocumentFill.WHITE",
            "background": "DocumentFill.BACKGROUNDCOLOR",
            "transparent": "DocumentFill.TRANSPARENT",
        }
        fill_expr = fill_map.get(fill_mode.lower(), "DocumentFill.WHITE")
        return self.eval_jsx(
            f"""
            var doc = app.documents.add(
                UnitValue({int(width)}, 'px'),
                UnitValue({int(height)}, 'px'),
                {float(resolution)},
                {_js(name)},
                NewDocumentMode.RGB,
                {fill_expr}
            );
            return {{
                name: doc.name,
                width: Math.round(doc.width.as('px')),
                height: Math.round(doc.height.as('px')),
                resolution: doc.resolution
            }};
            """
        )

    def open_document(self, path: str | Path) -> Dict[str, Any]:
        file_posix = _posix_path(path)
        return self.eval_jsx(
            f"""
            var f = new File({_js(file_posix)});
            if (!f.exists) {{ throw new Error('File does not exist: ' + f.fsName); }}
            var doc = app.open(f);
            var p = '';
            try {{ p = doc.fullName.fsName; }} catch (e) {{}}
            return {{
                name: doc.name,
                path: p,
                width: Math.round(doc.width.as('px')),
                height: Math.round(doc.height.as('px')),
                resolution: doc.resolution
            }};
            """
        )

    def save_document(self) -> Dict[str, Any]:
        return self.eval_jsx(
            """
            var doc = app.activeDocument;
            doc.save();
            var p = '';
            try { p = doc.fullName.fsName; } catch (e) {}
            return { saved: true, path: p, name: doc.name };
            """
        )

    def save_as_psd(self, path: str | Path, as_copy: bool = False) -> Dict[str, Any]:
        target = Path(path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        file_posix = str(target).replace("\\", "/")
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var opts = new PhotoshopSaveOptions();
            opts.alphaChannels = true;
            opts.annotations = true;
            opts.embedColorProfile = true;
            opts.layers = true;
            opts.maximizeCompatibility = true;
            var f = new File({_js(file_posix)});
            doc.saveAs(f, opts, {_js(bool(as_copy))}, Extension.LOWERCASE);
            var activePath = '';
            try {{ activePath = doc.fullName.fsName; }} catch (e) {{}}
            return {{
                saved_path: f.fsName,
                as_copy: {_js(bool(as_copy))},
                active_path: activePath
            }};
            """
        )

    def save_copy_psd(self, path: str | Path) -> Dict[str, Any]:
        """Save a PSD copy without changing the active document's bound file path (for Auto-Save/Snapshots)."""
        return self.save_as_psd(path, as_copy=True)

    def export_png(self, path: str | Path, max_dim: Optional[int] = None) -> Dict[str, Any]:
        target = Path(path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        file_posix = str(target).replace("\\", "/")
        max_dim_val = int(max_dim) if max_dim else 0
        return self.eval_jsx(
            f"""
            var src = app.activeDocument;
            var work = src;
            var isDup = false;
            var maxDim = {max_dim_val};
            if (maxDim > 0) {{
                var w = src.width.as('px');
                var h = src.height.as('px');
                if (w > maxDim || h > maxDim) {{
                    work = src.duplicate('__tmp_export__', true);
                    isDup = true;
                    if (w >= h) {{
                        work.resizeImage(UnitValue(maxDim, 'px'), null, null, ResampleMethod.BICUBICSHARPER);
                    }} else {{
                        work.resizeImage(null, UnitValue(maxDim, 'px'), null, ResampleMethod.BICUBICSHARPER);
                    }}
                }}
            }}
            try {{
                var f = new File({_js(file_posix)});
                var opts = new PNGSaveOptions();
                opts.compression = 6;
                opts.interlaced = false;
                work.saveAs(f, opts, true, Extension.LOWERCASE);
                return {{
                    exported_path: f.fsName,
                    width: Math.round(work.width.as('px')),
                    height: Math.round(work.height.as('px'))
                }};
            }} finally {{
                if (isDup) {{
                    work.close(SaveOptions.DONOTSAVECHANGES);
                    app.activeDocument = src;
                }}
            }}
            """
        )

    def export_jpg(self, path: str | Path, quality: int = 10) -> Dict[str, Any]:
        target = Path(path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        file_posix = str(target).replace("\\", "/")
        q = max(1, min(12, int(quality)))
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var f = new File({_js(file_posix)});
            var opts = new JPEGSaveOptions();
            opts.quality = {q};
            opts.embedColorProfile = true;
            opts.formatOptions = FormatOptions.STANDARDBASELINE;
            doc.saveAs(f, opts, true, Extension.LOWERCASE);
            return {{ exported_path: f.fsName, quality: {q} }};
            """
        )

    def close_document(self, save_changes: bool = False) -> Dict[str, Any]:
        opt = "SaveOptions.SAVECHANGES" if save_changes else "SaveOptions.DONOTSAVECHANGES"
        return self.eval_jsx(
            f"""
            if (app.documents.length === 0) {{ return {{ closed: false }}; }}
            var name = app.activeDocument.name;
            app.activeDocument.close({opt});
            return {{ closed: true, name: name }};
            """
        )

    def close_all_documents(self, save_changes: bool = False) -> Dict[str, Any]:
        opt = "SaveOptions.SAVECHANGES" if save_changes else "SaveOptions.DONOTSAVECHANGES"
        return self.eval_jsx(
            f"""
            var closed = [];
            while (app.documents.length > 0) {{
                closed.push(app.activeDocument.name);
                app.activeDocument.close({opt});
            }}
            return {{ closed_count: closed.length, closed: closed }};
            """
        )

    def switch_document(self, name_or_index: str | int) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            if (app.documents.length === 0) {{ throw new Error('No open documents in Photoshop 2024.'); }}
            var target = {_js(name_or_index)};
            var chosen = null;
            if (typeof target === 'number') {{
                if (target >= 0 && target < app.documents.length) {{ chosen = app.documents[target]; }}
            }} else {{
                var low = String(target).toLowerCase();
                for (var i = 0; i < app.documents.length; i++) {{
                    var d = app.documents[i];
                    if (d.name.toLowerCase() === low || d.name.toLowerCase().indexOf(low) >= 0) {{
                        chosen = d; break;
                    }}
                }}
            }}
            if (!chosen) {{ throw new Error('Document not found: ' + String(target)); }}
            app.activeDocument = chosen;
            var p = '';
            try {{ p = chosen.fullName.fsName; }} catch (e) {{}}
            return {{ name: chosen.name, path: p, width: Math.round(chosen.width.as('px')), height: Math.round(chosen.height.as('px')) }};
            """
        )

    # ------------------------------------------------------------------
    # 2. Modular 6-Group Architecture & Layer Organization
    # ------------------------------------------------------------------
    def _op_js_ensure_standard_groups(self) -> str:
        groups_js = _js(list(STANDARD_GROUPS))
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var names = {groups_js};
            var created = [];
            var groups = [];
            for (var i = 0; i < names.length; i++) {{
                var g = __findGroupByName(doc, names[i]);
                if (!g) {{
                    g = doc.layerSets.add();
                    g.name = names[i];
                    created.push(names[i]);
                }}
                groups.push(g);
            }}
            // Enforce exact stack order: [06] top -> [01] bottom
            for (var j = 1; j < groups.length; j++) {{
                try {{
                    groups[j].move(groups[j - 1], ElementPlacement.PLACEBEFORE);
                }} catch (e) {{}}
            }}
            var result = [];
            for (var k = 0; k < groups.length; k++) {{
                result.push({{ id: groups[k].id, name: groups[k].name }});
            }}
            return {{ groups: result, created: created }};
        }})()
        """

    def ensure_standard_groups(self) -> Dict[str, Any]:
        return self.eval_jsx(f"return ({self._op_js_ensure_standard_groups().strip()});")

    def _op_js_enforce_group_order(
        self,
        ordered_group_names: Sequence[str],
        bottom_to_top: bool = False,
    ) -> str:
        """Reorder top-level LayerSets into exact relative Z-order using PLACEBEFORE / PLACEATBEGINNING.

        By default `ordered_group_names` is TOP-TO-BOTTOM (index 0 = frontmost/topmost group in
        Photoshop Layers panel; last index = backmost/bottommost group among the listed groups).
        """
        cleaned: List[str] = []
        seen: set[str] = set()
        for raw in ordered_group_names or []:
            nm = str(raw or "").strip()
            if nm and nm.lower() not in seen:
                seen.add(nm.lower())
                cleaned.append(nm)
        if bottom_to_top:
            cleaned = list(reversed(cleaned))
        names_js = _js(cleaned)
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var wanted = {names_js};
            if (!wanted || wanted.length < 2) {{
                var cur0 = [];
                for (var c0 = 0; c0 < doc.layerSets.length; c0++) {{ cur0.push(doc.layerSets[c0].name); }}
                return {{ reordered: false, matched_count: wanted ? wanted.length : 0, final_top_level_groups: cur0 }};
            }}
            function findTopGroup(name) {{
                var low = String(name).toLowerCase();
                var hasNum = (name.length >= 4 && name.charAt(0) === '[' && name.charAt(3) === ']');
                var prefix = hasNum ? low.substring(0, 4) : '';
                var prefHit = null;
                for (var i = 0; i < doc.layerSets.length; i++) {{
                    var g = doc.layerSets[i];
                    var gl = String(g.name).toLowerCase();
                    if (g.name === name || gl === low) {{ return g; }}
                    if (hasNum && !prefHit && gl.indexOf(prefix) === 0) {{ prefHit = g; }}
                }}
                return prefHit;
            }}
            var matched = [];
            var matchedIds = {{}};
            for (var w = 0; w < wanted.length; w++) {{
                var grp = findTopGroup(wanted[w]);
                if (grp && !matchedIds[grp.id]) {{
                    matchedIds[grp.id] = true;
                    matched.push(grp);
                }}
            }}
            if (matched.length >= 2) {{
                // Find the topmost doc.layers slot currently occupied by any matched group
                var topIdx = doc.layers.length;
                for (var di = 0; di < doc.layers.length; di++) {{
                    if (matchedIds[doc.layers[di].id]) {{
                        topIdx = di;
                        break;
                    }}
                }}
                var anchor = (topIdx < doc.layers.length) ? doc.layers[topIdx] : doc.layers[0];
                var bottomGrp = matched[matched.length - 1];
                if (anchor && bottomGrp.id !== anchor.id) {{
                    try {{
                        bottomGrp.move(anchor, ElementPlacement.PLACEBEFORE);
                    }} catch (eTop) {{
                        try {{ bottomGrp.move(doc, ElementPlacement.PLACEATBEGINNING); }} catch (eBeg) {{}}
                    }}
                }}
                // Stack matched[k-2] .. matched[0] directly above matched[k-1] so index 0 is topmost
                for (var j = matched.length - 2; j >= 0; j--) {{
                    try {{
                        matched[j].move(matched[j + 1], ElementPlacement.PLACEBEFORE);
                    }} catch (eMv) {{}}
                }}
            }}
            var finalGroups = [];
            for (var fg = 0; fg < doc.layerSets.length; fg++) {{
                finalGroups.push(doc.layerSets[fg].name);
            }}
            var matchedNames = [];
            for (var mn = 0; mn < matched.length; mn++) {{
                matchedNames.push(matched[mn].name);
            }}
            return {{
                reordered: matched.length >= 2,
                matched_count: matched.length,
                matched_order: matchedNames,
                final_top_level_groups: finalGroups
            }};
        }})()
        """

    def enforce_group_order(
        self,
        ordered_group_names: Sequence[str],
        bottom_to_top: bool = False,
    ) -> Dict[str, Any]:
        """Enforce top-level Group Z-order in Photoshop 2024 (wrapped in 1 suspendHistory entry)."""
        return self.execute_batch(
            "Enforce Group Z-Order",
            [
                {
                    "op": "enforce_group_order",
                    "ordered_group_names": list(ordered_group_names),
                    "bottom_to_top": bool(bottom_to_top),
                }
            ],
        )

    def _op_js_reorder_layer_in_group(
        self,
        layer_id_expr: str = "null",
        layer_name: Optional[str] = None,
        position: Optional[str] = None,
        before_layer_id_expr: str = "null",
        before_layer_name: Optional[str] = None,
        after_layer_id_expr: str = "null",
        after_layer_name: Optional[str] = None,
    ) -> str:
        """Reorder a child layer inside its current Group/Document using PLACEATBEGINNING/PLACEATEND/PLACEBEFORE/PLACEAFTER."""
        pos_norm = str(position or "").strip().lower()
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var lid = {layer_id_expr};
            var lyr = (lid !== null) ? __findLayerById(doc, lid) : null;
            if (!lyr && {_js(layer_name)}) {{
                lyr = __findLayerByName(doc, {_js(layer_name)});
            }}
            if (!lyr) {{
                throw new Error('Layer not found for reorder_layer_in_group');
            }}
            var isBg = false;
            try {{ isBg = !!lyr.isBackgroundLayer; }} catch (eBg) {{}}
            if (isBg) {{
                throw new Error('Cannot reorder locked Background layer: ' + lyr.name);
            }}
            var parent = lyr.parent;
            var beforeId = {before_layer_id_expr};
            var afterId = {after_layer_id_expr};
            var beforeName = {_js(before_layer_name)};
            var afterName = {_js(after_layer_name)};
            var pos = {_js(pos_norm)};

            function findRel(rid, rname) {{
                var hit = (rid !== null) ? __findLayerById(doc, rid) : null;
                if (!hit && rname) {{
                    hit = __findLayerByName(parent, rname) || __findLayerByName(doc, rname);
                }}
                return hit;
            }}

            var movedBy = 'none';
            if (beforeId !== null || beforeName) {{
                var relB = findRel(beforeId, beforeName);
                if (!relB) {{ throw new Error('Reference layer (before) not found for reorder_layer_in_group'); }}
                if (relB.id !== lyr.id) {{
                    lyr.move(relB, ElementPlacement.PLACEBEFORE);
                    movedBy = 'before';
                }}
            }} else if (afterId !== null || afterName) {{
                var relA = findRel(afterId, afterName);
                if (!relA) {{ throw new Error('Reference layer (after) not found for reorder_layer_in_group'); }}
                var relBg = false;
                try {{ relBg = !!relA.isBackgroundLayer; }} catch (eRb) {{}}
                if (relBg) {{
                    if (relA.id !== lyr.id) {{
                        lyr.move(relA, ElementPlacement.PLACEBEFORE);
                        movedBy = 'before_background';
                    }}
                }} else if (relA.id !== lyr.id) {{
                    lyr.move(relA, ElementPlacement.PLACEAFTER);
                    movedBy = 'after';
                }}
            }} else if (pos === 'top' || pos === 'beginning' || pos === 'front') {{
                if (parent.typename === 'LayerSet') {{
                    try {{
                        lyr.move(parent, ElementPlacement.PLACEATBEGINNING);
                    }} catch (eBeg) {{
                        if (parent.layers.length > 0 && parent.layers[0].id !== lyr.id) {{
                            lyr.move(parent.layers[0], ElementPlacement.PLACEBEFORE);
                        }}
                    }}
                }} else if (doc.layers.length > 0 && doc.layers[0].id !== lyr.id) {{
                    lyr.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
                }}
                movedBy = 'top';
            }} else if (pos === 'bottom' || pos === 'end' || pos === 'back') {{
                if (parent.typename === 'LayerSet') {{
                    try {{
                        lyr.move(parent, ElementPlacement.PLACEATEND);
                    }} catch (eEnd) {{
                        if (parent.layers.length > 0) {{
                            var lastChild = parent.layers[parent.layers.length - 1];
                            if (lastChild.id !== lyr.id) {{
                                lyr.move(lastChild, ElementPlacement.PLACEAFTER);
                            }}
                        }}
                    }}
                }} else if (doc.layers.length > 0) {{
                    var lastIdx = doc.layers.length - 1;
                    var tailBg = false;
                    try {{ tailBg = !!doc.layers[lastIdx].isBackgroundLayer; }} catch (eTb) {{}}
                    if (tailBg && lastIdx > 0) {{ lastIdx -= 1; }}
                    var anchorBot = doc.layers[lastIdx];
                    if (anchorBot.id !== lyr.id) {{
                        lyr.move(anchorBot, tailBg ? ElementPlacement.PLACEBEFORE : ElementPlacement.PLACEAFTER);
                    }}
                }}
                movedBy = 'bottom';
            }}

            var curParent = lyr.parent;
            var siblingOrder = [];
            var newIndex = -1;
            for (var si = 0; si < curParent.layers.length; si++) {{
                var sLyr = curParent.layers[si];
                siblingOrder.push(sLyr.name);
                if (sLyr.id === lyr.id) {{ newIndex = si; }}
            }}
            var meta = __layerMeta(lyr);
            meta.moved_by = movedBy;
            meta.new_index = newIndex;
            meta.sibling_order = siblingOrder;
            return meta;
        }})()
        """

    def reorder_layer_in_group(
        self,
        layer_id: Optional[int] = None,
        layer_name: Optional[str] = None,
        position: Optional[str] = None,
        before_layer_id: Optional[int] = None,
        before_layer_name: Optional[str] = None,
        after_layer_id: Optional[int] = None,
        after_layer_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Reorder a layer inside its Group (top/bottom/before/after) wrapped in 1 suspendHistory step."""
        return self.execute_batch(
            f"Reorder Layer ({layer_name or layer_id})",
            [
                {
                    "op": "reorder_layer_in_group",
                    "layer_id": layer_id,
                    "layer_name": layer_name,
                    "position": position,
                    "before_layer_id": before_layer_id,
                    "before_layer_name": before_layer_name,
                    "after_layer_id": after_layer_id,
                    "after_layer_name": after_layer_name,
                }
            ],
        )

    def _op_js_enforce_text_line_spacing(
        self,
        min_gap_ratio: float = 0.18,
        min_gap_px: float = 8.0,
        target_layer_ids: Optional[Sequence[int]] = None,
    ) -> str:
        """Detect vertical bounds collisions between stacked Text Layers (incl. Vietnamese diacritics) and nudge `dy`."""
        ids_js = _js([int(i) for i in target_layer_ids]) if target_layer_ids else "null"
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var docH = doc.height.as('px');
            var minGapRatio = {float(min_gap_ratio)};
            var minGapPx = {float(min_gap_px)};
            var scopeIds = {ids_js};
            var scopeMap = null;
            if (scopeIds && scopeIds.length > 0) {{
                scopeMap = {{}};
                for (var si = 0; si < scopeIds.length; si++) {{ scopeMap[scopeIds[si]] = true; }}
            }}
            function hasVnDiacritics(str) {{
                if (!str) return false;
                for (var k = 0; k < str.length; k++) {{
                    if (str.charCodeAt(k) > 127) return true;
                }}
                return false;
            }}
            var items = [];
            function walk(container, parentId) {{
                for (var i = 0; i < container.layers.length; i++) {{
                    var lyr = container.layers[i];
                    if (!lyr.visible) continue;
                    if (lyr.typename === 'LayerSet') {{
                        walk(lyr, lyr.id);
                    }} else if (lyr.kind === LayerKind.TEXT) {{
                        try {{
                            var b = lyr.bounds;
                            var l = b[0].as('px'), t = b[1].as('px'), r = b[2].as('px'), bt = b[3].as('px');
                            var w = r - l, h = bt - t;
                            if (w <= 0 || h <= 0) continue;
                            var sz = h;
                            try {{ sz = lyr.textItem.size.as('px'); }} catch (eSz) {{}}
                            var txt = '';
                            try {{ txt = String(lyr.textItem.contents || ''); }} catch (eTx) {{}}
                            items.push({{
                                layer: lyr,
                                id: lyr.id,
                                name: lyr.name,
                                parentId: parentId,
                                left: l, top: t, right: r, bottom: bt,
                                width: w, height: h,
                                fontSize: sz,
                                hasVn: hasVnDiacritics(txt)
                            }});
                        }} catch (eB) {{}}
                    }}
                }}
            }}
            walk(doc, null);
            items.sort(function(a, b) {{
                if (a.top !== b.top) return a.top - b.top;
                return a.left - b.left;
            }});
            var adjustments = [];
            for (var i = 0; i < items.length; i++) {{
                var upper = items[i];
                for (var j = i + 1; j < items.length; j++) {{
                    var lower = items[j];
                    if (scopeMap && !scopeMap[upper.id] && !scopeMap[lower.id]) continue;
                    var overlapX = Math.min(upper.right, lower.right) - Math.max(upper.left, lower.left);
                    var minW = Math.max(1, Math.min(upper.width, lower.width));
                    if (overlapX <= 0 || (overlapX / minW) < 0.20) continue;
                    var hasVn = upper.hasVn || lower.hasVn;
                    var refSize = Math.min(upper.fontSize, lower.fontSize, upper.height, lower.height);
                    var ratio = hasVn ? minGapRatio : Math.max(0.10, minGapRatio * 0.67);
                    var reqGap = Math.max(minGapPx, Math.min(36.0, Math.round(refSize * ratio)));
                    var curGap = lower.top - upper.bottom;
                    // Only guard genuinely stacked/touching/colliding lines (ignore distant separate blocks)
                    if (curGap < reqGap) {{
                        var dy = Math.ceil(reqGap - curGap);
                        var maxRoom = Math.max(0, Math.floor((docH - 4) - lower.bottom));
                        var appliedDy = Math.min(dy, maxRoom);
                        if (appliedDy >= 1) {{
                            lower.layer.translate(UnitValue(0, 'px'), UnitValue(appliedDy, 'px'));
                            lower.top += appliedDy;
                            lower.bottom += appliedDy;
                            adjustments.push({{
                                id: lower.id,
                                name: lower.name,
                                upper_id: upper.id,
                                upper_name: upper.name,
                                gap_before_px: Math.round(curGap),
                                dy_px: appliedDy,
                                gap_after_px: Math.round(lower.top - upper.bottom),
                                has_vietnamese: hasVn
                            }});
                        }}
                    }}
                }}
            }}
            return {{
                checked_text_layers: items.length,
                adjusted_count: adjustments.length,
                adjustments: adjustments
            }};
        }})()
        """

    def enforce_text_line_spacing(
        self,
        min_gap_ratio: float = 0.18,
        min_gap_px: float = 8.0,
        target_layer_ids: Optional[Sequence[int]] = None,
    ) -> Dict[str, Any]:
        """Automatically separate vertically touching/overlapping Text Layers (Vietnamese diacritic safe)."""
        return self.execute_batch(
            "Enforce Text Line Spacing",
            [
                {
                    "op": "enforce_text_line_spacing",
                    "min_gap_ratio": float(min_gap_ratio),
                    "min_gap_px": float(min_gap_px),
                    "target_layer_ids": list(target_layer_ids) if target_layer_ids else None,
                }
            ],
        )

    def create_group(self, name: str, parent_group: Optional[str] = None) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var g = __ensureGroup(doc, {_js(name)}, {_js(parent_group)});
            return __layerMeta(g);
            """
        )

    def select_layer_by_id(self, layer_id: int) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            __selectLayerById({int(layer_id)});
            return __layerMeta(app.activeDocument.activeLayer);
            """
        )

    def select_layer_by_name(self, name: str) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var lyr = __findLayerByName(app.activeDocument, {_js(name)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {_js(name)}); }}
            __selectLayerById(lyr.id);
            return __layerMeta(lyr);
            """
        )

    # ------------------------------------------------------------------
    # 3. Smart Objects & Asset Placement
    # ------------------------------------------------------------------
    def _op_js_place_embedded_smart_object(
        self,
        file_path: str | Path,
        name: Optional[str] = None,
        group_name: Optional[str] = None,
        x: Optional[float] = None,
        y: Optional[float] = None,
        width: Optional[float] = None,
        height: Optional[float] = None,
        scale_pct: Optional[float] = None,
        opacity: Optional[float] = None,
        blend_mode: Optional[str] = None,
        full_frame: bool = False,
    ) -> str:
        posix = _posix_path(file_path)
        src_w, src_h, has_alpha = 0, 0, False
        try:
            from PIL import Image as _PILImage

            with _PILImage.open(file_path) as _im:
                src_w, src_h = int(_im.size[0]), int(_im.size[1])
                has_alpha = _im.mode in ("RGBA", "LA") or ("transparency" in _im.info)
        except Exception:
            pass

        return f"""
        (function() {{
            var doc = app.activeDocument;
            var docW = doc.width.as('px');
            var docH = doc.height.as('px');
            var f = new File({_js(posix)});
            if (!f.exists) {{ throw new Error('Asset file not found: ' + f.fsName); }}
            var desc = new ActionDescriptor();
            desc.putPath(cTID('null'), f);
            desc.putEnumerated(cTID('FTcs'), cTID('QCSt'), cTID('Qcsa'));
            var ofs = new ActionDescriptor();
            ofs.putUnitDouble(cTID('Hrzn'), cTID('#Pxl'), 0.0);
            ofs.putUnitDouble(cTID('Vrtc'), cTID('#Pxl'), 0.0);
            desc.putObject(cTID('Ofst'), cTID('Ofst'), ofs);
            executeAction(cTID('Plc '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            if ({_js(name)}) {{ lyr.name = {_js(name)}; }}
            if ({_js(opacity)} !== null) {{ lyr.opacity = {_js(opacity)}; }}
            if ({_js(blend_mode)} !== null) {{ __applyBlendMode(lyr, {_js(blend_mode)}); }}
            if ({_js(group_name)}) {{ __moveIntoGroup(doc, lyr, {_js(group_name)}); }}

            var srcW = {src_w};
            var srcH = {src_h};
            var hasAlpha = {_js(bool(has_alpha))};
            var targetW = {_js(width)};
            var targetH = {_js(height)};
            var scalePct = {_js(scale_pct)};
            var tx = {_js(x)};
            var ty = {_js(y)};

            // Preserve full-frame transparent PNG alignment (do not shift trimmed alpha bounds to 0,0!)
            var isFullFrame = {_js(bool(full_frame))};
            if (!isFullFrame && hasAlpha && srcW > 0 && srcH > 0) {{
                var sameAsDoc = (Math.abs(srcW - docW) <= 2 && Math.abs(srcH - docH) <= 2);
                var reqFullDoc = (tx === 0 && ty === 0 && (targetW === null || Math.abs(targetW - docW) <= 2));
                if (sameAsDoc && (tx === null || tx === 0) && (ty === null || ty === 0)) {{
                    isFullFrame = true;
                }} else if (reqFullDoc && sameAsDoc) {{
                    isFullFrame = true;
                }}
            }}

            if (isFullFrame) {{
                // Photoshop Place already centered the full PNG frame cleanly on canvas
                if (srcW > 0 && srcH > 0) {{
                    var wantW = (targetW !== null) ? targetW : docW;
                    var wantH = (targetH !== null) ? targetH : docH;
                    var curScaleW = (wantW / srcW) * 100.0;
                    var curScaleH = (wantH / srcH) * 100.0;
                    if (Math.abs(curScaleW - 100.0) > 0.5 || Math.abs(curScaleH - 100.0) > 0.5) {{
                        lyr.resize(curScaleW, curScaleH, AnchorPosition.MIDDLECENTER);
                    }}
                }}
            }} else {{
                // Standard cutout / object placement with top-left (x, y)
                var b = lyr.bounds;
                var curW = b[2].as('px') - b[0].as('px');
                var curH = b[3].as('px') - b[1].as('px');
                if (curW > 0 && curH > 0) {{
                    if (targetW !== null && targetH !== null) {{
                        lyr.resize((targetW / curW) * 100.0, (targetH / curH) * 100.0, AnchorPosition.MIDDLECENTER);
                    }} else if (targetW !== null) {{
                        var sW = (targetW / curW) * 100.0;
                        lyr.resize(sW, sW, AnchorPosition.MIDDLECENTER);
                    }} else if (targetH !== null) {{
                        var sH = (targetH / curH) * 100.0;
                        lyr.resize(sH, sH, AnchorPosition.MIDDLECENTER);
                    }} else if (scalePct !== null) {{
                        lyr.resize(scalePct, scalePct, AnchorPosition.MIDDLECENTER);
                    }}
                }}

                if (tx !== null || ty !== null) {{
                    var nb = lyr.bounds;
                    var dx = (tx !== null) ? (tx - nb[0].as('px')) : 0;
                    var dy = (ty !== null) ? (ty - nb[1].as('px')) : 0;
                    lyr.translate(UnitValue(dx, 'px'), UnitValue(dy, 'px'));
                }}
            }}
            return __layerMeta(lyr);
        }})()
        """

    def place_embedded_smart_object(
        self,
        file_path: str | Path,
        name: Optional[str] = None,
        group_name: Optional[str] = None,
        parent_group: Optional[str] = None,
        x: Optional[float] = None,
        y: Optional[float] = None,
        width: Optional[float] = None,
        height: Optional[float] = None,
        scale_pct: Optional[float] = None,
        opacity: Optional[float] = None,
        blend_mode: Optional[str] = None,
        full_frame: bool = False,
    ) -> Dict[str, Any]:
        eff_group = parent_group or group_name
        return self.eval_jsx(
            f"return ({self._op_js_place_embedded_smart_object(file_path, name, eff_group, x, y, width, height, scale_pct, opacity, blend_mode, full_frame).strip()});"
        )

    def convert_to_smart_object(self, layer_id: Optional[int] = None) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var lid = {_js(layer_id)};
            if (lid !== null) {{ __selectLayerById(lid); }}
            executeAction(sTID('newPlacedLayer'), undefined, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
            """
        )

    # ------------------------------------------------------------------
    # 4. Non-Destructive Fill & Adjustment Layers (Action Manager)
    # ------------------------------------------------------------------
    def _op_js_solid_color_fill(
        self,
        hex_color: str,
        name: str = "Solid_Color",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> str:
        r, g, b = _hex_to_rgb(hex_color)
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(sTID('contentLayer'));
            desc.putReference(cTID('null'), ref);
            var layerDesc = new ActionDescriptor();
            var solidDesc = new ActionDescriptor();
            solidDesc.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
            layerDesc.putObject(cTID('Type'), sTID('solidColorLayer'), solidDesc);
            desc.putObject(cTID('Usng'), sTID('contentLayer'), layerDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_solid_color_fill(
        self,
        hex_color: str,
        name: str = "Solid_Color",
        group_name: Optional[str] = None,
        parent_group: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_solid_color_fill(hex_color, name, parent_group or group_name, _js(target_layer_id), clipping_mask, opacity, blend_mode).strip()});"
        )

    def _op_js_create_gradient_fill(
        self,
        stops: Sequence[Dict[str, Any]],
        gradient_type: str = "linear",
        angle: float = 90.0,
        scale: float = 100.0,
        reverse: bool = False,
        dither: bool = True,
        name: str = "Gradient_Fill",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> str:
        """Create a real Photoshop Gradient Fill Layer (`linear`, `radial`, `angle`, `reflected`, `diamond`)."""
        type_map = {
            "linear": "Lnr ",
            "radial": "Rdl ",
            "angle": "Angl",
            "reflected": "Rflc",
            "diamond": "Dmnd",
        }
        ps_grad_type = type_map.get(str(gradient_type or "linear").lower(), "Lnr ")

        norm_stops: List[Dict[str, Any]] = []
        raw_stops = list(stops or [])
        if len(raw_stops) < 2:
            raw_stops = [
                {"pos": 0, "hex": "#0F172A", "opacity": 100},
                {"pos": 100, "hex": "#1E293B", "opacity": 100},
            ]
        max_pos = max(float(s.get("pos", s.get("position", 0.0))) for s in raw_stops)
        is_ratio = max_pos <= 1.05
        for idx, s in enumerate(raw_stops):
            raw_p = float(s.get("pos", s.get("position", idx / max(1, len(raw_stops) - 1))))
            pct = raw_p * 100.0 if is_ratio else raw_p
            lctn = max(0, min(4096, int(round((pct / 100.0) * 4096.0))))
            r, g, b = _hex_to_rgb(str(s.get("hex") or s.get("hex_color") or s.get("color") or "#000000"))
            opct = max(0.0, min(100.0, float(s.get("opacity", 100.0))))
            norm_stops.append({"lctn": lctn, "r": r, "g": g, "b": b, "opct": opct})
        norm_stops.sort(key=lambda item: item["lctn"])

        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(sTID('contentLayer'));
            desc.putReference(cTID('null'), ref);
            var layerDesc = new ActionDescriptor();
            var gradLayerDesc = new ActionDescriptor();
            gradLayerDesc.putUnitDouble(cTID('Angl'), cTID('#Ang'), {float(angle)});
            gradLayerDesc.putEnumerated(cTID('Type'), cTID('GrdT'), cTID({_js(ps_grad_type)}));
            gradLayerDesc.putUnitDouble(cTID('Scl '), cTID('#Prc'), {float(scale)});
            gradLayerDesc.putBoolean(cTID('Rvrs'), {_js(bool(reverse))});
            gradLayerDesc.putBoolean(cTID('Dthr'), {_js(bool(dither))});

            var gradDesc = new ActionDescriptor();
            gradDesc.putString(cTID('Nm  '), {_js(name)});
            gradDesc.putEnumerated(cTID('GrdF'), cTID('GrdF'), cTID('CstS'));
            gradDesc.putDouble(cTID('Intr'), 4096.0);

            var stops = {_js(norm_stops)};
            var clrList = new ActionList();
            var trList = new ActionList();
            for (var i = 0; i < stops.length; i++) {{
                var st = stops[i];
                var cs = new ActionDescriptor();
                cs.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc(st.r, st.g, st.b));
                cs.putEnumerated(cTID('Type'), cTID('Clry'), cTID('UsrS'));
                cs.putInteger(cTID('Lctn'), st.lctn);
                cs.putInteger(cTID('Mdpn'), 50);
                clrList.putObject(cTID('Clrt'), cs);

                var ts = new ActionDescriptor();
                ts.putUnitDouble(cTID('Opct'), cTID('#Prc'), st.opct);
                ts.putInteger(cTID('Lctn'), st.lctn);
                ts.putInteger(cTID('Mdpn'), 50);
                trList.putObject(cTID('TrnS'), ts);
            }}
            gradDesc.putList(cTID('Clrs'), clrList);
            gradDesc.putList(cTID('Trns'), trList);
            gradLayerDesc.putObject(cTID('Grad'), cTID('Grdn'), gradDesc);
            layerDesc.putObject(cTID('Type'), sTID('gradientLayer'), gradLayerDesc);
            desc.putObject(cTID('Usng'), sTID('contentLayer'), layerDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_gradient_fill(
        self,
        stops: Sequence[Dict[str, Any]],
        gradient_type: str = "linear",
        angle: float = 90.0,
        scale: float = 100.0,
        reverse: bool = False,
        dither: bool = True,
        name: str = "Gradient_Fill",
        parent_group: Optional[str] = None,
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_create_gradient_fill(stops, gradient_type, angle, scale, reverse, dither, name, parent_group or group_name, _js(target_layer_id), clipping_mask, opacity, blend_mode).strip()});"
        )

    def _op_js_add_shape_layer(
        self,
        shape: str = "rectangle",
        x: float = 100.0,
        y: float = 100.0,
        width: float = 300.0,
        height: float = 80.0,
        hex_color: str = "#FFFFFF",
        corner_radius: float = 0.0,
        thickness: Optional[float] = None,
        x1: Optional[float] = None,
        y1: Optional[float] = None,
        x2: Optional[float] = None,
        y2: Optional[float] = None,
        angle: float = 0.0,
        stroke_color: Optional[str] = None,
        stroke_width: float = 0.0,
        opacity: float = 100.0,
        blend_mode: str = "normal",
        name: Optional[str] = None,
        group_name: Optional[str] = None,
    ) -> str:
        """Create a real Photoshop Vector Shape Layer (`rectangle`, `rounded_rect`, `ellipse`, `line`)."""
        import math

        sh_kind = str(shape or "rectangle").strip().lower()
        r, g, b = _hex_to_rgb(hex_color)
        rot_angle = float(angle)
        left, top, right, bottom = float(x), float(y), float(x) + float(width), float(y) + float(height)
        rad = float(corner_radius) if sh_kind in ("rounded_rect", "rounded_rectangle", "pill") else 0.0

        if sh_kind == "line":
            thick = max(1.0, float(thickness if thickness is not None else min(height, 12.0)))
            if x1 is not None and y1 is not None and x2 is not None and y2 is not None:
                dx = float(x2) - float(x1)
                dy = float(y2) - float(y1)
                length = max(2.0, math.hypot(dx, dy))
                cx = (float(x1) + float(x2)) / 2.0
                cy = (float(y1) + float(y2)) / 2.0
                rot_angle = math.degrees(math.atan2(dy, dx))
                left = cx - length / 2.0
                right = cx + length / 2.0
                top = cy - thick / 2.0
                bottom = cy + thick / 2.0
            else:
                bottom = top + thick
            if rad <= 0.0 and corner_radius > 0.0:
                rad = float(corner_radius)

        if sh_kind == "pill" and rad <= 0.0:
            rad = max(1.0, (bottom - top) / 2.0)

        ps_shape_code = "Elps" if sh_kind in ("ellipse", "circle", "oval") else "Rctn"
        layer_name = name or f"Shape_{sh_kind.capitalize()}"
        stroke_rgb = _hex_to_rgb(stroke_color) if stroke_color and float(stroke_width) > 0 else None

        return f"""
        (function() {{
            var doc = app.activeDocument;
            if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(sTID('contentLayer'));
            desc.putReference(cTID('null'), ref);

            var layerDesc = new ActionDescriptor();
            var solidDesc = new ActionDescriptor();
            solidDesc.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
            layerDesc.putObject(cTID('Type'), sTID('solidColorLayer'), solidDesc);

            var shpDesc = new ActionDescriptor();
            shpDesc.putUnitDouble(cTID('Top '), cTID('#Pxl'), {top});
            shpDesc.putUnitDouble(cTID('Left'), cTID('#Pxl'), {left});
            shpDesc.putUnitDouble(cTID('Btom'), cTID('#Pxl'), {bottom});
            shpDesc.putUnitDouble(cTID('Rght'), cTID('#Pxl'), {right});
            if ({_js(ps_shape_code)} === 'Rctn' && {rad} > 0.0) {{
                shpDesc.putUnitDouble(sTID('topLeft'), cTID('#Pxl'), {rad});
                shpDesc.putUnitDouble(sTID('topRight'), cTID('#Pxl'), {rad});
                shpDesc.putUnitDouble(sTID('bottomLeft'), cTID('#Pxl'), {rad});
                shpDesc.putUnitDouble(sTID('bottomRight'), cTID('#Pxl'), {rad});
            }}
            layerDesc.putObject(cTID('Shp '), cTID({_js(ps_shape_code)}), shpDesc);

            var stRgb = {_js(list(stroke_rgb) if stroke_rgb else None)};
            if (stRgb !== null) {{
                var stDesc = new ActionDescriptor();
                stDesc.putInteger(sTID('strokeStyleVersion'), 2);
                stDesc.putBoolean(sTID('strokeEnabled'), true);
                stDesc.putBoolean(sTID('fillEnabled'), true);
                stDesc.putUnitDouble(sTID('strokeStyleLineWidth'), cTID('#Pxl'), {float(stroke_width)});
                var stCont = new ActionDescriptor();
                stCont.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc(stRgb[0], stRgb[1], stRgb[2]));
                stDesc.putObject(sTID('strokeStyleContent'), sTID('solidColorLayer'), stCont);
                layerDesc.putObject(sTID('strokeStyle'), sTID('strokeStyle'), stDesc);
            }}

            desc.putObject(cTID('Usng'), sTID('contentLayer'), layerDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(layer_name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});

            if (Math.abs({rot_angle}) > 0.01) {{
                var tDesc = new ActionDescriptor();
                var tRef = new ActionReference();
                tRef.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
                tDesc.putReference(cTID('null'), tRef);
                tDesc.putEnumerated(cTID('FTcs'), cTID('QCSt'), cTID('Qcsa'));
                tDesc.putUnitDouble(cTID('Angl'), cTID('#Ang'), {rot_angle});
                tDesc.putEnumerated(cTID('Intr'), cTID('Intp'), cTID('Bcbc'));
                executeAction(cTID('Trnf'), tDesc, DialogModes.NO);
            }}

            if ({_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            return __layerMeta(lyr);
        }})()
        """

    def add_shape_layer(
        self,
        shape: str = "rectangle",
        x: float = 100.0,
        y: float = 100.0,
        width: float = 300.0,
        height: float = 80.0,
        hex_color: str = "#FFFFFF",
        corner_radius: float = 0.0,
        thickness: Optional[float] = None,
        x1: Optional[float] = None,
        y1: Optional[float] = None,
        x2: Optional[float] = None,
        y2: Optional[float] = None,
        angle: float = 0.0,
        stroke_color: Optional[str] = None,
        stroke_width: float = 0.0,
        opacity: float = 100.0,
        blend_mode: str = "normal",
        name: Optional[str] = None,
        parent_group: Optional[str] = None,
        group_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_add_shape_layer(shape, x, y, width, height, hex_color, corner_radius, thickness, x1, y1, x2, y2, angle, stroke_color, stroke_width, opacity, blend_mode, name, parent_group or group_name).strip()});"
        )

    def _op_js_transform_layer(
        self,
        layer_id_expr: str = "null",
        layer_name: Optional[str] = None,
        dx: float = 0.0,
        dy: float = 0.0,
        scale_x: float = 100.0,
        scale_y: float = 100.0,
        angle: float = 0.0,
        skew_x: float = 0.0,
        skew_y: float = 0.0,
        perspective_corners: Optional[Sequence[Sequence[float]]] = None,
    ) -> str:
        """Transform Layer / Smart Object / Text Layer via native PS 2024 Action Manager `Trnf`."""
        corners_list = (
            [[float(pt[0]), float(pt[1])] for pt in perspective_corners[:4]]
            if perspective_corners and len(perspective_corners) >= 4
            else None
        )
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var lid = {layer_id_expr};
            var lyr = null;
            if (lid !== null) {{ lyr = __findLayerById(doc, lid); }}
            if (!lyr && {_js(layer_name)}) {{ lyr = __findLayerByName(doc, {_js(layer_name)}); }}
            if (!lyr) {{ lyr = doc.activeLayer; }}
            if (!lyr) {{ throw new Error('Layer not found for transform_layer'); }}
            __selectLayerById(lyr.id);

            var dx = {float(dx)}, dy = {float(dy)};
            var sx = {float(scale_x)}, sy = {float(scale_y)};
            var ang = {float(angle)};
            var skx = {float(skew_x)}, sky = {float(skew_y)};
            var hasAffine = (
                Math.abs(dx) > 0.01 || Math.abs(dy) > 0.01 ||
                Math.abs(sx - 100.0) > 0.01 || Math.abs(sy - 100.0) > 0.01 ||
                Math.abs(ang) > 0.01 || Math.abs(skx) > 0.01 || Math.abs(sky) > 0.01
            );

            if (hasAffine) {{
                var tDesc = new ActionDescriptor();
                var tRef = new ActionReference();
                tRef.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
                tDesc.putReference(cTID('null'), tRef);
                tDesc.putEnumerated(cTID('FTcs'), cTID('QCSt'), cTID('Qcsa'));
                if (Math.abs(dx) > 0.01 || Math.abs(dy) > 0.01) {{
                    var ofs = new ActionDescriptor();
                    ofs.putUnitDouble(cTID('Hrzn'), cTID('#Pxl'), dx);
                    ofs.putUnitDouble(cTID('Vrtc'), cTID('#Pxl'), dy);
                    tDesc.putObject(cTID('Ofst'), cTID('Ofst'), ofs);
                }}
                if (Math.abs(sx - 100.0) > 0.01 || Math.abs(sy - 100.0) > 0.01) {{
                    tDesc.putUnitDouble(cTID('Wdth'), cTID('#Prc'), sx);
                    tDesc.putUnitDouble(cTID('Hght'), cTID('#Prc'), sy);
                }}
                if (Math.abs(skx) > 0.01 || Math.abs(sky) > 0.01) {{
                    var skw = new ActionDescriptor();
                    skw.putUnitDouble(cTID('Hrzn'), cTID('#Ang'), skx);
                    skw.putUnitDouble(cTID('Vrtc'), cTID('#Ang'), sky);
                    tDesc.putObject(cTID('Skew'), cTID('Pnt '), skw);
                }}
                if (Math.abs(ang) > 0.01) {{
                    tDesc.putUnitDouble(cTID('Angl'), cTID('#Ang'), ang);
                }}
                tDesc.putEnumerated(cTID('Intr'), cTID('Intp'), cTID('Bcbc'));
                executeAction(cTID('Trnf'), tDesc, DialogModes.NO);
                lyr = doc.activeLayer;
            }}

            var corners = {_js(corners_list)};
            if (corners !== null && corners.length === 4) {{
                // Ensure Smart Object for non-destructive 4-corner envelope warp on Text/Vector layers
                if (lyr.typename === 'ArtLayer' && lyr.kind !== LayerKind.SMARTOBJECT && lyr.kind !== LayerKind.NORMAL) {{
                    executeAction(sTID('newPlacedLayer'), undefined, DialogModes.NO);
                    lyr = doc.activeLayer;
                }}
                var dw = doc.width.as('px');
                var dh = doc.height.as('px');
                var maxC = 0;
                for (var ci = 0; ci < 4; ci++) {{
                    if (Math.abs(corners[ci][0]) > maxC) maxC = Math.abs(corners[ci][0]);
                    if (Math.abs(corners[ci][1]) > maxC) maxC = Math.abs(corners[ci][1]);
                }}
                var isNorm = (maxC <= 1.05);
                var pts = [];
                for (var cj = 0; cj < 4; cj++) {{
                    pts.push([
                        isNorm ? corners[cj][0] * dw : corners[cj][0],
                        isNorm ? corners[cj][1] * dh : corners[cj][1]
                    ]);
                }}
                var tl = pts[0], tr = pts[1], br = pts[2], bl = pts[3];
                function bilerp(u, v) {{
                    var px = (1 - u) * (1 - v) * tl[0] + u * (1 - v) * tr[0] + u * v * br[0] + (1 - u) * v * bl[0];
                    var py = (1 - u) * (1 - v) * tl[1] + u * (1 - v) * tr[1] + u * v * br[1] + (1 - u) * v * bl[1];
                    return [px, py];
                }}
                var lb = lyr.bounds;
                var bL = lb[0].as('px'), bT = lb[1].as('px'), bR = lb[2].as('px'), bB = lb[3].as('px');
                var wDesc = new ActionDescriptor();
                var wRef = new ActionReference();
                wRef.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
                wDesc.putReference(cTID('null'), wRef);
                wDesc.putEnumerated(cTID('FTcs'), cTID('QCSt'), cTID('Qcsa'));

                var warpDesc = new ActionDescriptor();
                warpDesc.putEnumerated(sTID('warpStyle'), sTID('warpStyle'), sTID('warpCustom'));
                warpDesc.putDouble(sTID('warpValue'), 0.0);
                warpDesc.putDouble(sTID('warpPerspective'), 0.0);
                warpDesc.putDouble(sTID('warpPerspectiveOther'), 0.0);
                warpDesc.putEnumerated(sTID('warpRotate'), cTID('Ornt'), cTID('Hrzn'));
                var bDesc = new ActionDescriptor();
                bDesc.putUnitDouble(cTID('Top '), cTID('#Pxl'), bT);
                bDesc.putUnitDouble(cTID('Left'), cTID('#Pxl'), bL);
                bDesc.putUnitDouble(cTID('Btom'), cTID('#Pxl'), bB);
                bDesc.putUnitDouble(cTID('Rght'), cTID('#Pxl'), bR);
                warpDesc.putObject(sTID('bounds'), cTID('Rctn'), bDesc);
                warpDesc.putInteger(sTID('uOrder'), 4);
                warpDesc.putInteger(sTID('vOrder'), 4);
                var envDesc = new ActionDescriptor();
                var mList = new ActionList();
                for (var rr = 0; rr < 4; rr++) {{
                    for (var cc = 0; cc < 4; cc++) {{
                        var mp = bilerp(cc / 3.0, rr / 3.0);
                        var pd = new ActionDescriptor();
                        pd.putUnitDouble(cTID('Hrzn'), cTID('#Pxl'), mp[0]);
                        pd.putUnitDouble(cTID('Vrtc'), cTID('#Pxl'), mp[1]);
                        mList.putObject(sTID('rationalPoint'), pd);
                    }}
                }}
                envDesc.putList(sTID('meshPoints'), mList);
                warpDesc.putObject(sTID('customEnvelopeWarp'), sTID('customEnvelopeWarp'), envDesc);
                wDesc.putObject(sTID('warp'), sTID('warp'), warpDesc);
                wDesc.putEnumerated(cTID('Intr'), cTID('Intp'), cTID('Bcbc'));
                executeAction(cTID('Trnf'), wDesc, DialogModes.NO);
                lyr = doc.activeLayer;
            }}
            return __layerMeta(lyr);
        }})()
        """

    def transform_layer(
        self,
        layer_id: Optional[int] = None,
        layer_name: Optional[str] = None,
        dx: float = 0.0,
        dy: float = 0.0,
        scale_x: float = 100.0,
        scale_y: float = 100.0,
        angle: float = 0.0,
        skew_x: float = 0.0,
        skew_y: float = 0.0,
        perspective_corners: Optional[Sequence[Sequence[float]]] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_transform_layer(_js(layer_id), layer_name, dx, dy, scale_x, scale_y, angle, skew_x, skew_y, perspective_corners).strip()});"
        )

    def _op_js_curves_adjustment(
        self,
        points: Sequence[Sequence[float]] = ((0, 0), (128, 138), (255, 255)),
        name: str = "Curves_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        channel: str = "composite",
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> str:
        ch_map = {
            "composite": "Cmps",
            "rgb": "Cmps",
            "red": "Rd  ",
            "green": "Grn ",
            "blue": "Bl  ",
        }
        ch_code = ch_map.get(channel.lower(), "Cmps")
        pts_list = [[float(p[0]), float(p[1])] for p in points]
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}

            // Step 1: Create default Curves Adjustment Layer
            var mkDesc = new ActionDescriptor();
            var mkRef = new ActionReference();
            mkRef.putClass(cTID('AdjL'));
            mkDesc.putReference(cTID('null'), mkRef);
            var mkAdj = new ActionDescriptor();
            var mkCrvs = new ActionDescriptor();
            mkCrvs.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindDefault'));
            mkAdj.putObject(cTID('Type'), cTID('Crvs'), mkCrvs);
            mkDesc.putObject(cTID('Usng'), cTID('AdjL'), mkAdj);
            executeAction(cTID('Mk  '), mkDesc, DialogModes.NO);

            // Step 2: Apply custom curve points via setd
            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
            setDesc.putReference(cTID('null'), setRef);
            var crvsDesc = new ActionDescriptor();
            crvsDesc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));

            var adjList = new ActionList();
            var curveEntry = new ActionDescriptor();
            var chRef = new ActionReference();
            chRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID({_js(ch_code)}));
            curveEntry.putReference(cTID('Chnl'), chRef);

            var pts = {_js(pts_list)};
            var ptList = new ActionList();
            for (var i = 0; i < pts.length; i++) {{
                var ptDesc = new ActionDescriptor();
                ptDesc.putDouble(cTID('Hrzn'), pts[i][0]);
                ptDesc.putDouble(cTID('Vrtc'), pts[i][1]);
                ptList.putObject(cTID('Pnt '), ptDesc);
            }}
            curveEntry.putList(cTID('Crv '), ptList);
            adjList.putObject(cTID('CrvA'), curveEntry);
            crvsDesc.putList(cTID('Adjs'), adjList);
            setDesc.putObject(cTID('T   '), cTID('Crvs'), crvsDesc);
            executeAction(cTID('setd'), setDesc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_curves_adjustment(
        self,
        points: Sequence[Sequence[float]] = ((0, 0), (128, 138), (255, 255)),
        name: str = "Curves_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        channel: str = "composite",
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_curves_adjustment(points, name, group_name, _js(target_layer_id), clipping_mask, channel, opacity, blend_mode).strip()});"
        )

    def _op_js_hue_saturation_adjustment(
        self,
        hue: int = 0,
        saturation: int = 0,
        lightness: int = 0,
        colorize: bool = False,
        name: str = "HueSat_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> str:
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}

            // Step 1: Create default Hue/Saturation Adjustment Layer
            var mkDesc = new ActionDescriptor();
            var mkRef = new ActionReference();
            mkRef.putClass(cTID('AdjL'));
            mkDesc.putReference(cTID('null'), mkRef);
            var mkAdj = new ActionDescriptor();
            var mkHs = new ActionDescriptor();
            mkHs.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindDefault'));
            mkHs.putBoolean(cTID('Clrz'), false);
            mkAdj.putObject(cTID('Type'), cTID('HStr'), mkHs);
            mkDesc.putObject(cTID('Usng'), cTID('AdjL'), mkAdj);
            executeAction(cTID('Mk  '), mkDesc, DialogModes.NO);

            // Step 2: Apply custom Hue/Sat/Lightness via setd
            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
            setDesc.putReference(cTID('null'), setRef);
            var hsDesc = new ActionDescriptor();
            hsDesc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
            hsDesc.putBoolean(cTID('Clrz'), {_js(bool(colorize))});

            var adjList = new ActionList();
            var entry = new ActionDescriptor();
            entry.putInteger(cTID('H   '), {int(hue)});
            entry.putInteger(cTID('Strt'), {int(saturation)});
            entry.putInteger(cTID('Lght'), {int(lightness)});
            adjList.putObject(cTID('Hst2'), entry);
            hsDesc.putList(cTID('Adjs'), adjList);
            setDesc.putObject(cTID('T   '), cTID('HStr'), hsDesc);
            executeAction(cTID('setd'), setDesc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_hue_saturation_adjustment(
        self,
        hue: int = 0,
        saturation: int = 0,
        lightness: int = 0,
        colorize: bool = False,
        name: str = "HueSat_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
        blend_mode: str = "normal",
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_hue_saturation_adjustment(hue, saturation, lightness, colorize, name, group_name, _js(target_layer_id), clipping_mask, opacity, blend_mode).strip()});"
        )

    def _op_js_levels_adjustment(
        self,
        shadow_in: int = 0,
        gamma: float = 1.0,
        highlight_in: int = 255,
        name: str = "Levels_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> str:
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}

            // Step 1: Create default Levels Adjustment Layer
            var mkDesc = new ActionDescriptor();
            var mkRef = new ActionReference();
            mkRef.putClass(cTID('AdjL'));
            mkDesc.putReference(cTID('null'), mkRef);
            var mkAdj = new ActionDescriptor();
            var mkLv = new ActionDescriptor();
            mkLv.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindDefault'));
            mkAdj.putObject(cTID('Type'), cTID('Lvls'), mkLv);
            mkDesc.putObject(cTID('Usng'), cTID('AdjL'), mkAdj);
            executeAction(cTID('Mk  '), mkDesc, DialogModes.NO);

            // Step 2: Apply custom Levels via setd
            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
            setDesc.putReference(cTID('null'), setRef);
            var lvDesc = new ActionDescriptor();
            lvDesc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));

            var adjList = new ActionList();
            var entry = new ActionDescriptor();
            var chRef = new ActionReference();
            chRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Cmps'));
            entry.putReference(cTID('Chnl'), chRef);
            var inList = new ActionList();
            inList.putInteger({int(shadow_in)});
            inList.putInteger({int(highlight_in)});
            entry.putList(cTID('Inpt'), inList);
            entry.putDouble(cTID('Gmm '), {float(gamma)});
            adjList.putObject(cTID('LvlA'), entry);
            lvDesc.putList(cTID('Adjs'), adjList);
            setDesc.putObject(cTID('T   '), cTID('Lvls'), lvDesc);
            executeAction(cTID('setd'), setDesc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_levels_adjustment(
        self,
        shadow_in: int = 0,
        gamma: float = 1.0,
        highlight_in: int = 255,
        name: str = "Levels_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_levels_adjustment(shadow_in, gamma, highlight_in, name, group_name, _js(target_layer_id), clipping_mask, opacity).strip()});"
        )

    def _op_js_color_balance_adjustment(
        self,
        shadows: Sequence[int] = (0, 0, 0),
        midtones: Sequence[int] = (0, 0, 0),
        highlights: Sequence[int] = (0, 0, 0),
        preserve_luminosity: bool = True,
        name: str = "ColorBalance_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> str:
        sh = [int(v) for v in shadows]
        md = [int(v) for v in midtones]
        hl = [int(v) for v in highlights]
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}

            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(cTID('AdjL'));
            desc.putReference(cTID('null'), ref);

            var adjDesc = new ActionDescriptor();
            var cbDesc = new ActionDescriptor();

            var shL = new ActionList(); shL.putInteger({sh[0]}); shL.putInteger({sh[1]}); shL.putInteger({sh[2]});
            var mdL = new ActionList(); mdL.putInteger({md[0]}); mdL.putInteger({md[1]}); mdL.putInteger({md[2]});
            var hlL = new ActionList(); hlL.putInteger({hl[0]}); hlL.putInteger({hl[1]}); hlL.putInteger({hl[2]});
            cbDesc.putList(cTID('ShdL'), shL);
            cbDesc.putList(cTID('MdtL'), mdL);
            cbDesc.putList(cTID('HghL'), hlL);
            cbDesc.putBoolean(cTID('PrsL'), {_js(bool(preserve_luminosity))});

            adjDesc.putObject(cTID('Type'), cTID('ClrB'), cbDesc);
            desc.putObject(cTID('Usng'), cTID('AdjL'), adjDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
        }})()
        """

    def create_color_balance_adjustment(
        self,
        shadows: Sequence[int] = (0, 0, 0),
        midtones: Sequence[int] = (0, 0, 0),
        highlights: Sequence[int] = (0, 0, 0),
        preserve_luminosity: bool = True,
        name: str = "ColorBalance_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_color_balance_adjustment(shadows, midtones, highlights, preserve_luminosity, name, group_name, _js(target_layer_id), clipping_mask, opacity).strip()});"
        )

    def create_selective_color_adjustment(
        self,
        color_target: str = "neutrals",
        cyan: float = 0.0,
        magenta: float = 0.0,
        yellow: float = 0.0,
        black: float = 0.0,
        relative: bool = True,
        name: str = "SelectiveColor_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> Dict[str, Any]:
        target_map = {
            "reds": "Rds ",
            "yellows": "Ylws",
            "greens": "Grns",
            "cyans": "Cyns",
            "blues": "Bls ",
            "magentas": "Mgnt",
            "whites": "Whts",
            "neutrals": "Ntrl",
            "blacks": "Blks",
        }
        col_code = target_map.get(color_target.lower(), "Ntrl")
        method_code = "Rltv" if relative else "Absl"
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var targetId = {_js(target_layer_id)};
            if (targetId !== null) {{ __selectLayerById(targetId); }}

            // Step 1: Create default Selective Color Adjustment Layer
            var mkDesc = new ActionDescriptor();
            var mkRef = new ActionReference();
            mkRef.putClass(cTID('AdjL'));
            mkDesc.putReference(cTID('null'), mkRef);
            var mkAdj = new ActionDescriptor();
            var mkSc = new ActionDescriptor();
            mkSc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindDefault'));
            mkAdj.putObject(cTID('Type'), cTID('SlcC'), mkSc);
            mkDesc.putObject(cTID('Usng'), cTID('AdjL'), mkAdj);
            executeAction(cTID('Mk  '), mkDesc, DialogModes.NO);

            // Step 2: Apply custom Selective Color via setd
            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
            setDesc.putReference(cTID('null'), setRef);
            var scDesc = new ActionDescriptor();
            scDesc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
            scDesc.putEnumerated(cTID('Mthd'), cTID('CrcM'), cTID({_js(method_code)}));

            var list = new ActionList();
            var entry = new ActionDescriptor();
            entry.putEnumerated(cTID('Clrs'), cTID('Clrs'), cTID({_js(col_code)}));
            entry.putUnitDouble(cTID('Cyn '), cTID('#Prc'), {float(cyan)});
            entry.putUnitDouble(cTID('Mgnt'), cTID('#Prc'), {float(magenta)});
            entry.putUnitDouble(cTID('Ylw '), cTID('#Prc'), {float(yellow)});
            entry.putUnitDouble(cTID('Blck'), cTID('#Prc'), {float(black)});
            list.putObject(cTID('ClrC'), entry);
            scDesc.putList(cTID('ClrC'), list);
            setDesc.putObject(cTID('T   '), cTID('SlcC'), scDesc);
            executeAction(cTID('setd'), setDesc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
            """
        )

    def create_gradient_map_adjustment(
        self,
        shadow_hex: str = "#000000",
        highlight_hex: str = "#00FF76",
        name: str = "GradientMap_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 35.0,
        blend_mode: str = "soft_light",
    ) -> Dict[str, Any]:
        r1, g1, b1 = _hex_to_rgb(shadow_hex)
        r2, g2, b2 = _hex_to_rgb(highlight_hex)
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var targetId = {_js(target_layer_id)};
            if (targetId !== null) {{ __selectLayerById(targetId); }}

            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(cTID('AdjL'));
            desc.putReference(cTID('null'), ref);

            var adjDesc = new ActionDescriptor();
            var gmDesc = new ActionDescriptor();
            var gradDesc = new ActionDescriptor();
            gradDesc.putString(cTID('Nm  '), 'Custom');
            gradDesc.putEnumerated(cTID('GrdF'), cTID('GrdF'), cTID('CstS'));
            gradDesc.putDouble(cTID('Intr'), 4096.0);

            var clrList = new ActionList();
            var s1 = new ActionDescriptor();
            s1.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r1}, {g1}, {b1}));
            s1.putEnumerated(cTID('Type'), cTID('Clry'), cTID('UsrS'));
            s1.putInteger(cTID('Lctn'), 0);
            s1.putInteger(cTID('Mdpn'), 50);
            clrList.putObject(cTID('Clrt'), s1);

            var s2 = new ActionDescriptor();
            s2.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r2}, {g2}, {b2}));
            s2.putEnumerated(cTID('Type'), cTID('Clry'), cTID('UsrS'));
            s2.putInteger(cTID('Lctn'), 4096);
            s2.putInteger(cTID('Mdpn'), 50);
            clrList.putObject(cTID('Clrt'), s2);
            gradDesc.putList(cTID('Clrs'), clrList);

            var trList = new ActionList();
            var t1 = new ActionDescriptor();
            t1.putUnitDouble(cTID('Opct'), cTID('#Prc'), 100.0);
            t1.putInteger(cTID('Lctn'), 0);
            t1.putInteger(cTID('Mdpn'), 50);
            trList.putObject(cTID('TrnS'), t1);
            var t2 = new ActionDescriptor();
            t2.putUnitDouble(cTID('Opct'), cTID('#Prc'), 100.0);
            t2.putInteger(cTID('Lctn'), 4096);
            t2.putInteger(cTID('Mdpn'), 50);
            trList.putObject(cTID('TrnS'), t2);
            gradDesc.putList(cTID('Trns'), trList);

            gmDesc.putObject(cTID('Grad'), cTID('Grdn'), gradDesc);
            adjDesc.putObject(cTID('Type'), cTID('GdMp'), gmDesc);
            desc.putObject(cTID('Usng'), cTID('AdjL'), adjDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            __applyBlendMode(lyr, {_js(blend_mode)});
            if (targetId === null && {_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}
            if ({_js(bool(clipping_mask))}) {{
                __setClippingMask(lyr.id, true, targetId);
            }}
            return __layerMeta(lyr);
            """
        )

    # ------------------------------------------------------------------
    # 5. Masks, Clipping Masks, Layer Styles & Smart Filters
    # ------------------------------------------------------------------
    def set_clipping_mask(self, layer_id: int, enabled: bool = True) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            __setClippingMask({int(layer_id)}, {_js(bool(enabled))});
            return __layerMeta(app.activeDocument.activeLayer);
            """
        )

    def _op_js_add_layer_mask(
        self, layer_id_expr: str = "null", reveal_all: bool = True
    ) -> str:
        mode_id = "RvlA" if reveal_all else "HdAl"
        return f"""
        (function() {{
            var lid = {layer_id_expr};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            desc.putClass(cTID('Nw  '), cTID('Chnl'));
            var ref = new ActionReference();
            ref.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Msk '));
            desc.putReference(cTID('At  '), ref);
            desc.putEnumerated(cTID('Usng'), cTID('UsrM'), cTID({_js(mode_id)}));
            executeAction(cTID('Mk  '), desc, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
        }})()
        """

    def add_layer_mask(
        self, layer_id: Optional[int] = None, reveal_all: bool = True
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_add_layer_mask(_js(layer_id), reveal_all).strip()});"
        )

    def _op_js_apply_gaussian_blur(
        self, radius: float = 5.0, layer_id_expr: str = "null"
    ) -> str:
        return f"""
        (function() {{
            var lid = {layer_id_expr};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            desc.putUnitDouble(cTID('Rds '), cTID('#Pxl'), {float(radius)});
            executeAction(cTID('GsnB'), desc, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
        }})()
        """

    def apply_gaussian_blur(
        self, radius: float = 5.0, layer_id: Optional[int] = None
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_apply_gaussian_blur(radius, _js(layer_id)).strip()});"
        )

    def _op_js_apply_layer_style(
        self,
        layer_id_expr: str = "null",
        drop_shadow: Optional[Dict[str, Any]] = None,
        stroke: Optional[Dict[str, Any]] = None,
        outer_glow: Optional[Dict[str, Any]] = None,
        color_overlay: Optional[Dict[str, Any]] = None,
    ) -> str:
        fx_blocks: List[str] = []

        if drop_shadow:
            r, g, b = _hex_to_rgb(drop_shadow.get("color", "#000000"))
            op = float(drop_shadow.get("opacity", 65.0))
            ang = float(drop_shadow.get("angle", 120.0))
            dist = float(drop_shadow.get("distance", 12.0))
            spread = float(drop_shadow.get("spread", 0.0))
            size = float(drop_shadow.get("size", 18.0))
            fx_blocks.append(
                f"""
                var ds = new ActionDescriptor();
                ds.putBoolean(cTID('enab'), true);
                ds.putEnumerated(cTID('Md  '), cTID('BlnM'), cTID('Mltp'));
                ds.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
                ds.putUnitDouble(cTID('Opct'), cTID('#Prc'), {op});
                ds.putBoolean(cTID('uglg'), false);
                ds.putUnitDouble(cTID('lagl'), cTID('#Ang'), {ang});
                ds.putUnitDouble(cTID('Dstn'), cTID('#Pxl'), {dist});
                ds.putUnitDouble(cTID('Ckmt'), cTID('#Pxl'), {spread});
                ds.putUnitDouble(cTID('blur'), cTID('#Pxl'), {size});
                fxDesc.putObject(cTID('DrSh'), cTID('DrSh'), ds);
                """
            )

        if stroke:
            r, g, b = _hex_to_rgb(stroke.get("color", "#FFFFFF"))
            op = float(stroke.get("opacity", 100.0))
            size = float(stroke.get("size", 3.0))
            pos_map = {"outside": "OutF", "inside": "InsF", "center": "CtrF"}
            pos_code = pos_map.get(str(stroke.get("position", "outside")).lower(), "OutF")
            fx_blocks.append(
                f"""
                var st = new ActionDescriptor();
                st.putBoolean(cTID('enab'), true);
                st.putEnumerated(cTID('Styl'), cTID('FStl'), cTID({_js(pos_code)}));
                st.putEnumerated(cTID('PntT'), cTID('FrFl'), cTID('SClr'));
                st.putEnumerated(cTID('Md  '), cTID('BlnM'), cTID('Nrml'));
                st.putUnitDouble(cTID('Opct'), cTID('#Prc'), {op});
                st.putUnitDouble(cTID('Sz  '), cTID('#Pxl'), {size});
                st.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
                fxDesc.putObject(cTID('FrFX'), cTID('FrFX'), st);
                """
            )

        if outer_glow:
            r, g, b = _hex_to_rgb(outer_glow.get("color", "#00FF76"))
            op = float(outer_glow.get("opacity", 75.0))
            size = float(outer_glow.get("size", 24.0))
            spread = float(outer_glow.get("spread", 0.0))
            fx_blocks.append(
                f"""
                var og = new ActionDescriptor();
                og.putBoolean(cTID('enab'), true);
                og.putEnumerated(cTID('Md  '), cTID('BlnM'), cTID('Scrn'));
                og.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
                og.putUnitDouble(cTID('Opct'), cTID('#Prc'), {op});
                og.putUnitDouble(cTID('Ckmt'), cTID('#Pxl'), {spread});
                og.putUnitDouble(cTID('blur'), cTID('#Pxl'), {size});
                fxDesc.putObject(cTID('OrGl'), cTID('OrGl'), og);
                """
            )

        if color_overlay:
            r, g, b = _hex_to_rgb(color_overlay.get("color", "#00FF76"))
            op = float(color_overlay.get("opacity", 100.0))
            fx_blocks.append(
                f"""
                var co = new ActionDescriptor();
                co.putBoolean(cTID('enab'), true);
                co.putEnumerated(cTID('Md  '), cTID('BlnM'), cTID('Nrml'));
                co.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
                co.putUnitDouble(cTID('Opct'), cTID('#Prc'), {op});
                fxDesc.putObject(cTID('SoFi'), cTID('SoFi'), co);
                """
            )

        joined_fx = "\n".join(fx_blocks)
        return f"""
        (function() {{
            var lid = {layer_id_expr};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putProperty(cTID('Prpr'), cTID('Lefx'));
            ref.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
            desc.putReference(cTID('null'), ref);
            var fxDesc = new ActionDescriptor();
            fxDesc.putUnitDouble(cTID('Scl '), cTID('#Prc'), 100.0);
            {joined_fx}
            desc.putObject(cTID('T   '), cTID('Lefx'), fxDesc);
            executeAction(cTID('setd'), desc, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
        }})()
        """

    def apply_layer_style(
        self,
        layer_id: Optional[int] = None,
        drop_shadow: Optional[Dict[str, Any]] = None,
        stroke: Optional[Dict[str, Any]] = None,
        outer_glow: Optional[Dict[str, Any]] = None,
        color_overlay: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_apply_layer_style(_js(layer_id), drop_shadow, stroke, outer_glow, color_overlay).strip()});"
        )

    def set_blend_if(
        self,
        layer_id: Optional[int] = None,
        this_black: Tuple[int, int] = (0, 0),
        this_white: Tuple[int, int] = (255, 255),
        under_black: Tuple[int, int] = (0, 0),
        under_white: Tuple[int, int] = (255, 255),
    ) -> Dict[str, Any]:
        """Configure Blending Options -> Blend If (Gray channel) via Action Manager."""
        return self.eval_jsx(
            f"""
            var lid = {_js(layer_id)};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putEnumerated(cTID('Lyr '), cTID('Ordn'), cTID('Trgt'));
            desc.putReference(cTID('null'), ref);
            var lyrDesc = new ActionDescriptor();
            var list = new ActionList();
            var rangeDesc = new ActionDescriptor();
            var chRef = new ActionReference();
            chRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Gry '));
            rangeDesc.putReference(cTID('Chnl'), chRef);
            rangeDesc.putInteger(cTID('SrcB'), {int(this_black[0])});
            rangeDesc.putInteger(cTID('Srcl'), {int(this_black[1])});
            rangeDesc.putInteger(cTID('SrcW'), {int(this_white[0])});
            rangeDesc.putInteger(cTID('Srcm'), {int(this_white[1])});
            rangeDesc.putInteger(cTID('DstB'), {int(under_black[0])});
            rangeDesc.putInteger(cTID('Dstl'), {int(under_black[1])});
            rangeDesc.putInteger(cTID('DstW'), {int(under_white[0])});
            rangeDesc.putInteger(cTID('Dstt'), {int(under_white[1])});
            list.putObject(cTID('Blnd'), rangeDesc);
            lyrDesc.putList(cTID('Blnd'), list);
            desc.putObject(cTID('T   '), cTID('Lyr '), lyrDesc);
            executeAction(cTID('setd'), desc, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
            """
        )

    def select_subject(self) -> Dict[str, Any]:
        return self.eval_jsx(
            """
            var desc = new ActionDescriptor();
            desc.putBoolean(sTID('sampleAllLayers'), false);
            executeAction(sTID('autoCutout'), desc, DialogModes.NO);
            return { selected: true };
            """
        )

    # ------------------------------------------------------------------
    # 6. Editable Vietnamese Typography (Real `app.fonts` Resolution + `max_width_px` Auto-Fit)
    # ------------------------------------------------------------------
    def list_installed_fonts(self, refresh: bool = False) -> List[Dict[str, str]]:
        """Query Adobe Photoshop 2024 `app.fonts` (cached per bridge instance for speed)."""
        if self._installed_fonts_cache is not None and not refresh:
            return self._installed_fonts_cache
        try:
            res = self.eval_jsx(
                """
                var out = [];
                for (var i = 0; i < app.fonts.length; i++) {
                    var f = app.fonts[i];
                    out.push({
                        ps: String(f.postScriptName || ''),
                        name: String(f.name || ''),
                        family: String(f.family || ''),
                        style: String(f.style || '')
                    });
                }
                return { fonts: out };
                """
            )
            fonts = list(res.get("fonts") or [])
            if fonts:
                self._installed_fonts_cache = fonts
            return fonts
        except Exception:
            return self._installed_fonts_cache or []

    @staticmethod
    def _parse_font_spec(raw: str) -> Tuple[str, int, bool]:
        """Extract `(normalized_family, weight_100_to_900, is_italic)` from any font/PostScript name."""
        import re as _re

        s = str(raw or "").strip()
        low = s.lower()
        is_italic = ("italic" in low) or ("oblique" in low) or bool(_re.search(r"[-_\s]it$", low))

        weight = 400
        if any(k in low for k in ("black", "heavy", "ultrabold", "ultra-bold", "fat")):
            weight = 900
        elif any(k in low for k in ("extrabold", "extra-bold", "xbold")):
            weight = 800
        elif any(k in low for k in ("semibold", "semi-bold", "demibold", "demi-bold", "demi")):
            weight = 600
        elif "bold" in low:
            weight = 700
        elif any(k in low for k in ("medium", "med")):
            weight = 500
        elif any(k in low for k in ("extralight", "extra-light", "ultralight")):
            weight = 200
        elif "thin" in low or "hairline" in low:
            weight = 100
        elif "light" in low:
            weight = 300

        # Strip weight/style tokens & MT/PS suffixes to obtain clean base family key
        fam = _re.sub(
            r"(?i)(extra\s*bold|semi\s*bold|demi\s*bold|ultra\s*bold|extra\s*light|ultra\s*light|"
            r"black|heavy|bold|semibold|extrabold|medium|regular|normal|light|thin|italic|oblique|mt|ps)",
            " ",
            s,
        )
        fam_clean = _re.sub(r"[^a-z0-9]+", "", fam.lower())
        return fam_clean, weight, is_italic

    def resolve_font_name(self, requested_font: Optional[str], prefer_vietnamese: bool = True) -> str:
        """Resolve any requested font name against live Photoshop 2024 `app.fonts`.

        Prevents Photoshop from silently dropping to a thin default font when casing or
        PostScript naming differs (e.g. `FZPoppins-Bold` -> `FzPoppins-Bold`, or missing
        display family -> installed Vietnamese-safe font with matching Bold/Black/Italic weight).
        """
        import re as _re

        req = str(requested_font or "Arial-BoldMT").strip() or "Arial-BoldMT"
        installed = self.list_installed_fonts()
        if not installed:
            return req

        req_low = req.lower()
        req_alnum = _re.sub(r"[^a-z0-9]+", "", req_low)

        # Priority 1: Exact PostScript Name or Display Name match (case-insensitive)
        for f in installed:
            ps = f.get("ps", "")
            nm = f.get("name", "")
            if ps.lower() == req_low or nm.lower() == req_low:
                return ps
        for f in installed:
            ps = f.get("ps", "")
            if _re.sub(r"[^a-z0-9]+", "", ps.lower()) == req_alnum:
                return ps

        # Exclude icon/symbol/emoji/non-Latin fonts from fallback candidates
        banned_tokens = (
            "emoji", "symbol", "wingding", "webding", "marlett", "hololens",
            "mdl2", "fluent", "icons", "dingbat", "math", "braille",
        )
        non_vn_script_tokens = (
            "yugothic", "yumincho", "msgothic", "msmincho", "meiryo", "simsun",
            "simhei", "malgun", "mingliu", "gulim", "batang", "fangsong", "kaiti",
            "dengxian", "yahei", "jhenghei", "nirmala", "gadugi", "ebrima",
            "myanmar", "javanese", "mongolian", "tibetan", "phagspa", "taile",
            "leelawadee", "mvboli", "sylfaen",
        )
        # Known strong Vietnamese-supporting families commonly installed on Windows/Design workstations
        vn_priority_families = (
            "fzpoppins", "bevietnam", "montserrat", "poppins", "svn", "utm", "dfvn",
            "inter", "roboto", "opensans", "notosans", "segoeui", "arial", "tahoma", "verdana",
        )

        req_fam, req_weight, req_italic = self._parse_font_spec(req)
        # Strip Vietnamese foundry prefixes (fz/svn/utm/dfvn) to match across foundries cleanly
        req_fam_core = _re.sub(r"^(fz|svn|utm|dfvn|iciel)", "", req_fam) or req_fam

        best_ps: Optional[str] = None
        best_score = -10_000

        for f in installed:
            ps = f.get("ps", "")
            fam_raw = f.get("family", "")
            sty_raw = f.get("style", "")
            full_low = f"{ps} {fam_raw} {sty_raw}".lower()
            if not ps or any(b in full_low for b in banned_tokens):
                continue

            cand_fam_clean = _re.sub(r"[^a-z0-9]+", "", fam_raw.lower())
            if not cand_fam_clean:
                # Non-ASCII family name (e.g. CJK) -> derive clean key from PostScript prefix
                cand_fam_clean = _re.sub(r"[^a-z0-9]+", "", ps.split("-")[0].lower())
            cand_fam_core = _re.sub(r"^(fz|svn|utm|dfvn|iciel)", "", cand_fam_clean) or cand_fam_clean
            _, cand_weight, cand_italic = self._parse_font_spec(f"{ps} {sty_raw}")

            score = 0
            # Family affinity (require non-empty >=3 char core to avoid empty-string substring match!)
            if req_fam and cand_fam_clean and (cand_fam_clean == req_fam or (len(req_fam_core) >= 3 and cand_fam_core == req_fam_core)):
                score += 120
            elif len(req_fam_core) >= 4 and len(cand_fam_core) >= 3 and (req_fam_core in cand_fam_clean or cand_fam_core in req_fam):
                score += 85

            # Penalize non-Vietnamese CJK/Indic fonts unless explicitly requested
            if prefer_vietnamese and any(tok in full_low for tok in non_vn_script_tokens) and not any(tok in req_low for tok in non_vn_script_tokens):
                score -= 90

            # Weight match (strictly preserve Bold/ExtraBold/Black; never silently drop Bold -> Regular/Thin!)
            w_diff = abs(req_weight - cand_weight)
            if w_diff == 0:
                score += 60
            elif w_diff <= 100:
                score += 42
            elif w_diff <= 200:
                score += 18
            else:
                score -= int(w_diff / 10)
            if req_weight >= 700 and cand_weight < 600:
                score -= 65  # Hard penalty against falling back to thin/regular when Bold/Black requested

            # Italic match
            if req_italic == cand_italic:
                score += 35
            else:
                score -= 25

            # Vietnamese Unicode family preference
            if prefer_vietnamese:
                for vn_idx, vn_tok in enumerate(vn_priority_families):
                    if vn_tok in cand_fam_clean or vn_tok in ps.lower():
                        score += max(8, 28 - vn_idx)
                        break

            # Prefer standard width over Condensed/Narrow unless requested
            if ("narrow" in full_low or "condensed" in full_low) and ("narrow" not in req_low and "condensed" not in req_low):
                score -= 12

            if score > best_score:
                best_score = score
                best_ps = ps

        return best_ps or "Arial-BoldMT"

    def _op_js_add_text_layer(
        self,
        text: str,
        name: Optional[str] = None,
        group_name: Optional[str] = None,
        x: float = 540.0,
        y: float = 200.0,
        font_name: str = "Arial-BoldMT",
        font_size: float = 48.0,
        hex_color: str = "#FFFFFF",
        alignment: str = "center",
        tracking: int = 0,
        leading: Optional[float] = None,
        faux_bold: bool = False,
        max_width_px: Optional[float] = None,
    ) -> str:
        r, g, b = _hex_to_rgb(hex_color)
        align_map = {
            "left": "Justification.LEFT",
            "center": "Justification.CENTER",
            "right": "Justification.RIGHT",
        }
        align_expr = align_map.get(alignment.lower(), "Justification.CENTER")
        ps_text = _normalize_ps_text(text)
        layer_name = name or ps_text.replace("\r", " ")[:36]
        resolved_font = self.resolve_font_name(font_name)
        eff_leading = leading
        if eff_leading is None and "\r" in ps_text and any(ord(ch) > 127 for ch in ps_text):
            # Safe Vietnamese multi-line leading so stacked diacritics (Ồ, Ề, Ệ, Ằ, Ụ) never collide
            eff_leading = round(float(font_size) * 1.28, 1)
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var target = doc;
            if ({_js(group_name)}) {{
                target = __ensureGroup(doc, {_js(group_name)}, null);
            }}
            var lyr = target.artLayers.add();
            lyr.kind = LayerKind.TEXT;
            lyr.name = {_js(layer_name)};
            var ti = lyr.textItem;
            ti.contents = {_js(ps_text)};
            ti.position = [UnitValue({float(x)}, 'px'), UnitValue({float(y)}, 'px')];
            ti.size = UnitValue({float(font_size)}, 'px');
            var appliedFont = {_js(resolved_font)};
            try {{ ti.font = appliedFont; }} catch (eFont) {{
                try {{ ti.font = 'Arial-BoldMT'; appliedFont = 'Arial-BoldMT'; }} catch (eFallback) {{}}
            }}
            ti.justification = {align_expr};
            ti.fauxBold = {_js(bool(faux_bold))};
            if ({int(tracking)} !== 0) {{ ti.tracking = {int(tracking)}; }}
            if ({_js(eff_leading)} !== null) {{
                ti.useAutoLeading = false;
                ti.leading = UnitValue({_js(eff_leading)}, 'px');
            }}
            var col = new SolidColor();
            col.rgb.red = {r};
            col.rgb.green = {g};
            col.rgb.blue = {b};
            ti.color = col;

            // Auto-fit width (`max_width_px`, default 92% of canvas width; pass 0 to disable)
            var reqMaxW = {_js(max_width_px)};
            var dw = doc.width.as('px');
            var limitW = (reqMaxW === null) ? (dw * 0.92) : Number(reqMaxW);
            var autoFitted = false;
            if (limitW > 0) {{
                for (var iter = 0; iter < 5; iter++) {{
                    var tb = lyr.bounds;
                    var curW = tb[2].as('px') - tb[0].as('px');
                    if (curW <= limitW || curW <= 1) {{ break; }}
                    var ratio = (limitW / curW) * 0.985;
                    var curSz = ti.size.as('px');
                    var newSz = Math.max(8.0, curSz * ratio);
                    if (Math.abs(newSz - curSz) < 0.25) {{ break; }}
                    ti.size = UnitValue(newSz, 'px');
                    if (!ti.useAutoLeading) {{
                        try {{ ti.leading = UnitValue(Math.max(9.0, ti.leading.as('px') * ratio), 'px'); }} catch (eLd) {{}}
                    }}
                    autoFitted = true;
                }}
                // Keep text safely inside canvas horizontal margins (2%) if it still overhangs one edge
                var fb = lyr.bounds;
                var fW = fb[2].as('px') - fb[0].as('px');
                var margin = Math.max(8, dw * 0.02);
                var shiftX = 0;
                if (fb[0].as('px') < margin && fW <= (dw - 2 * margin)) {{
                    shiftX = margin - fb[0].as('px');
                }} else if (fb[2].as('px') > (dw - margin) && fW <= (dw - 2 * margin)) {{
                    shiftX = (dw - margin) - fb[2].as('px');
                }}
                if (Math.abs(shiftX) >= 1.0) {{
                    lyr.translate(UnitValue(shiftX, 'px'), UnitValue(0, 'px'));
                }}
            }}

            var meta = __layerMeta(lyr);
            meta.text_content = ti.contents;
            meta.resolved_font = appliedFont;
            meta.final_font_size = Math.round(ti.size.as('px') * 10) / 10;
            meta.auto_fitted = autoFitted;
            return meta;
        }})()
        """

    def add_text_layer(
        self,
        text: str,
        name: Optional[str] = None,
        group_name: Optional[str] = None,
        parent_group: Optional[str] = None,
        x: float = 540.0,
        y: float = 200.0,
        font_name: str = "Arial-BoldMT",
        font_size: float = 48.0,
        hex_color: str = "#FFFFFF",
        alignment: str = "center",
        tracking: int = 0,
        leading: Optional[float] = None,
        faux_bold: bool = False,
        max_width_px: Optional[float] = None,
    ) -> Dict[str, Any]:
        eff_group = parent_group or group_name
        return self.eval_jsx(
            f"return ({self._op_js_add_text_layer(text, name, eff_group, x, y, font_name, font_size, hex_color, alignment, tracking, leading, faux_bold, max_width_px).strip()});"
        )

    def update_text_layer(
        self,
        layer_id: int,
        new_text: Optional[str] = None,
        hex_color: Optional[str] = None,
        font_size: Optional[float] = None,
        font_name: Optional[str] = None,
        max_width_px: Optional[float] = None,
    ) -> Dict[str, Any]:
        ps_new_text = _normalize_ps_text(new_text) if new_text is not None else None
        resolved_font = self.resolve_font_name(font_name) if font_name is not None else None
        rgb_js = ""
        if hex_color:
            r, g, b = _hex_to_rgb(hex_color)
            rgb_js = (
                f"var col = new SolidColor(); col.rgb.red = {r}; col.rgb.green = {g}; col.rgb.blue = {b}; ti.color = col;"
            )
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var lyr = __findLayerById(doc, {int(layer_id)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {int(layer_id)}); }}
            if (lyr.kind !== LayerKind.TEXT) {{ throw new Error('Layer is not a TEXT layer: ' + lyr.name); }}
            var ti = lyr.textItem;
            if ({_js(ps_new_text)} !== null) {{ ti.contents = {_js(ps_new_text)}; }}
            if ({_js(font_size)} !== null) {{ ti.size = UnitValue({_js(font_size)}, 'px'); }}
            if ({_js(resolved_font)} !== null) {{ try {{ ti.font = {_js(resolved_font)}; }} catch (e) {{}} }}
            {rgb_js}
            var reqMaxW = {_js(max_width_px)};
            if (reqMaxW !== null && Number(reqMaxW) > 0) {{
                var limitW = Number(reqMaxW);
                for (var iter = 0; iter < 5; iter++) {{
                    var tb = lyr.bounds;
                    var curW = tb[2].as('px') - tb[0].as('px');
                    if (curW <= limitW || curW <= 1) {{ break; }}
                    var ratio = (limitW / curW) * 0.985;
                    ti.size = UnitValue(Math.max(8.0, ti.size.as('px') * ratio), 'px');
                }}
            }}
            var meta = __layerMeta(lyr);
            meta.text_content = ti.contents;
            meta.final_font_size = Math.round(ti.size.as('px') * 10) / 10;
            return meta;
            """
        )

    # ------------------------------------------------------------------
    # 7. Layer Property, Transform, Duplicate & Delete Operations
    # ------------------------------------------------------------------
    def set_layer_properties(
        self,
        layer_id: int,
        visible: Optional[bool] = None,
        opacity: Optional[float] = None,
        fill_opacity: Optional[float] = None,
        blend_mode: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var lyr = __findLayerById(app.activeDocument, {int(layer_id)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {int(layer_id)}); }}
            if ({_js(name)} !== null) {{ lyr.name = {_js(name)}; }}
            if ({_js(visible)} !== null) {{ lyr.visible = {_js(visible)}; }}
            if ({_js(opacity)} !== null) {{ lyr.opacity = {_js(opacity)}; }}
            if ({_js(fill_opacity)} !== null && lyr.typename === 'ArtLayer') {{ lyr.fillOpacity = {_js(fill_opacity)}; }}
            if ({_js(blend_mode)} !== null) {{ __applyBlendMode(lyr, {_js(blend_mode)}); }}
            return __layerMeta(lyr);
            """
        )

    def transform_layer(
        self,
        layer_id: int,
        dx: float = 0.0,
        dy: float = 0.0,
        scale_x: float = 100.0,
        scale_y: float = 100.0,
        angle: float = 0.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var lyr = __findLayerById(app.activeDocument, {int(layer_id)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {int(layer_id)}); }}
            if ({float(scale_x)} !== 100.0 || {float(scale_y)} !== 100.0) {{
                lyr.resize({float(scale_x)}, {float(scale_y)}, AnchorPosition.MIDDLECENTER);
            }}
            if ({float(angle)} !== 0.0) {{
                lyr.rotate({float(angle)}, AnchorPosition.MIDDLECENTER);
            }}
            if ({float(dx)} !== 0.0 || {float(dy)} !== 0.0) {{
                lyr.translate(UnitValue({float(dx)}, 'px'), UnitValue({float(dy)}, 'px'));
            }}
            return __layerMeta(lyr);
            """
        )

    def duplicate_layer(
        self,
        layer_id: int,
        new_name: Optional[str] = None,
        target_group: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var lyr = __findLayerById(doc, {int(layer_id)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {int(layer_id)}); }}
            var dup = lyr.duplicate();
            if ({_js(new_name)}) {{ dup.name = {_js(new_name)}; }}
            if ({_js(target_group)}) {{ __moveIntoGroup(doc, dup, {_js(target_group)}); }}
            return __layerMeta(dup);
            """
        )

    def delete_layer(self, layer_id: int) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var lyr = __findLayerById(app.activeDocument, {int(layer_id)});
            if (!lyr) {{ throw new Error('Layer not found: ' + {int(layer_id)}); }}
            var name = lyr.name;
            lyr.remove();
            return {{ deleted: true, id: {int(layer_id)}, name: name }};
            """
        )

    # ------------------------------------------------------------------
    # 7B. V4.1 Pro Retouch, Exposure, Photo Filter & In-Place Layer Update (~ SỬA)
    # ------------------------------------------------------------------
    def _op_js_exposure_adjustment(
        self,
        exposure: float = 0.0,
        offset: float = 0.0,
        gamma_correction: float = 1.0,
        name: str = "Exposure_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> str:
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}
            var mkDesc = new ActionDescriptor();
            var mkRef = new ActionReference();
            mkRef.putClass(cTID('AdjL'));
            mkDesc.putReference(cTID('null'), mkRef);
            var mkAdj = new ActionDescriptor();
            var mkExp = new ActionDescriptor();
            mkExp.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindDefault'));
            mkAdj.putObject(cTID('Type'), cTID('Exps'), mkExp);
            mkDesc.putObject(cTID('Usng'), cTID('AdjL'), mkAdj);
            executeAction(cTID('Mk  '), mkDesc, DialogModes.NO);

            var setDesc = new ActionDescriptor();
            var setRef = new ActionReference();
            setRef.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
            setDesc.putReference(cTID('null'), setRef);
            var expDesc = new ActionDescriptor();
            expDesc.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
            expDesc.putDouble(cTID('Exps'), {float(exposure)});
            expDesc.putDouble(cTID('Ofst'), {float(offset)});
            expDesc.putDouble(sTID('gammaCorrection'), {float(gamma_correction)});
            setDesc.putObject(cTID('T   '), cTID('Exps'), expDesc);
            executeAction(cTID('setd'), setDesc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            if (targetId === null && {_js(group_name)}) {{ __moveIntoGroup(doc, lyr, {_js(group_name)}); }}
            if ({_js(bool(clipping_mask))}) {{ __setClippingMask(lyr.id, true); }}
            return __layerMeta(lyr);
        }})()
        """

    def create_exposure_adjustment(
        self,
        exposure: float = 0.0,
        offset: float = 0.0,
        gamma_correction: float = 1.0,
        name: str = "Exposure_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_exposure_adjustment(exposure, offset, gamma_correction, name, group_name, _js(target_layer_id), clipping_mask, opacity).strip()});"
        )

    def _op_js_photo_filter_adjustment(
        self,
        hex_color: str = "#EC8A00",
        density: float = 25.0,
        preserve_luminosity: bool = True,
        name: str = "PhotoFilter_Adjust",
        group_name: Optional[str] = None,
        target_layer_id_expr: str = "null",
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> str:
        r, g, b = _hex_to_rgb(hex_color)
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var targetId = {target_layer_id_expr};
            if (targetId !== null) {{ __selectLayerById(targetId); }}
            else if ({_js(group_name)}) {{
                var __preG = __ensureGroup(doc, {_js(group_name)}, null);
                __selectLayerById(__preG.id);
            }}
            var desc = new ActionDescriptor();
            var ref = new ActionReference();
            ref.putClass(cTID('AdjL'));
            desc.putReference(cTID('null'), ref);
            var adjDesc = new ActionDescriptor();
            var pfDesc = new ActionDescriptor();
            pfDesc.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc({r}, {g}, {b}));
            pfDesc.putInteger(cTID('Dnst'), {int(density)});
            pfDesc.putBoolean(cTID('PrsL'), {_js(bool(preserve_luminosity))});
            adjDesc.putObject(cTID('Type'), sTID('photoFilter'), pfDesc);
            desc.putObject(cTID('Usng'), cTID('AdjL'), adjDesc);
            executeAction(cTID('Mk  '), desc, DialogModes.NO);

            var lyr = doc.activeLayer;
            lyr.name = {_js(name)};
            lyr.opacity = {float(opacity)};
            if (targetId === null && {_js(group_name)}) {{ __moveIntoGroup(doc, lyr, {_js(group_name)}); }}
            if ({_js(bool(clipping_mask))}) {{ __setClippingMask(lyr.id, true); }}
            return __layerMeta(lyr);
        }})()
        """

    def create_photo_filter_adjustment(
        self,
        hex_color: str = "#EC8A00",
        density: float = 25.0,
        preserve_luminosity: bool = True,
        name: str = "PhotoFilter_Adjust",
        group_name: Optional[str] = None,
        target_layer_id: Optional[int] = None,
        clipping_mask: bool = False,
        opacity: float = 100.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_photo_filter_adjustment(hex_color, density, preserve_luminosity, name, group_name, _js(target_layer_id), clipping_mask, opacity).strip()});"
        )

    def _op_js_high_pass(
        self,
        radius: float = 3.0,
        layer_id_expr: str = "null",
        blend_mode: Optional[str] = None,
        opacity: Optional[float] = None,
    ) -> str:
        return f"""
        (function() {{
            var lid = {layer_id_expr};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            desc.putUnitDouble(cTID('Rds '), cTID('#Pxl'), {float(radius)});
            executeAction(cTID('HghP'), desc, DialogModes.NO);
            var lyr = app.activeDocument.activeLayer;
            if ({_js(blend_mode)} !== null) {{ __applyBlendMode(lyr, {_js(blend_mode)}); }}
            if ({_js(opacity)} !== null) {{ lyr.opacity = {_js(opacity)}; }}
            return __layerMeta(lyr);
        }})()
        """

    def apply_high_pass(
        self,
        radius: float = 3.0,
        layer_id: Optional[int] = None,
        blend_mode: Optional[str] = None,
        opacity: Optional[float] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_high_pass(radius, _js(layer_id), blend_mode, opacity).strip()});"
        )

    def _op_js_surface_blur(
        self,
        radius: float = 6.0,
        threshold: int = 15,
        layer_id_expr: str = "null",
    ) -> str:
        return f"""
        (function() {{
            var lid = {layer_id_expr};
            if (lid !== null) {{ __selectLayerById(lid); }}
            var desc = new ActionDescriptor();
            desc.putUnitDouble(cTID('Rds '), cTID('#Pxl'), {float(radius)});
            desc.putInteger(cTID('Thsh'), {int(threshold)});
            executeAction(sTID('surfaceBlur'), desc, DialogModes.NO);
            return __layerMeta(app.activeDocument.activeLayer);
        }})()
        """

    def apply_surface_blur(
        self,
        radius: float = 6.0,
        threshold: int = 15,
        layer_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_surface_blur(radius, threshold, _js(layer_id)).strip()});"
        )

    def _op_js_frequency_separation(
        self,
        blur_radius: float = 5.0,
        high_pass_radius: float = 2.5,
        group_name: str = "FreqSep_Retouch",
        low_opacity: float = 75.0,
        high_opacity: float = 45.0,
    ) -> str:
        return f"""
        (function() {{
            var doc = app.activeDocument;
            // Pick a rasterizable base layer (background or first artLayer)
            var baseLyr = null;
            for (var i = doc.artLayers.length - 1; i >= 0; i--) {{
                if (doc.artLayers[i].visible) {{ baseLyr = doc.artLayers[i]; break; }}
            }}
            if (!baseLyr) {{ baseLyr = doc.activeLayer; }}
            var grp = __ensureGroup(doc, {_js(group_name)}, null);

            var lowLyr = baseLyr.duplicate();
            lowLyr.name = 'Low_Freq_Color';
            lowLyr.move(grp, ElementPlacement.INSIDE);
            __selectLayerById(lowLyr.id);
            var gDesc = new ActionDescriptor();
            gDesc.putUnitDouble(cTID('Rds '), cTID('#Pxl'), {float(blur_radius)});
            executeAction(cTID('GsnB'), gDesc, DialogModes.NO);
            lowLyr.opacity = {float(low_opacity)};

            var highLyr = baseLyr.duplicate();
            highLyr.name = 'High_Freq_Texture';
            highLyr.move(grp, ElementPlacement.INSIDE);
            __selectLayerById(highLyr.id);
            var hDesc = new ActionDescriptor();
            hDesc.putUnitDouble(cTID('Rds '), cTID('#Pxl'), {float(high_pass_radius)});
            executeAction(cTID('HghP'), hDesc, DialogModes.NO);
            highLyr.blendMode = BlendMode.LINEARLIGHT;
            highLyr.opacity = {float(high_opacity)};

            return {{
                group_id: grp.id,
                group_name: grp.name,
                low_layer_id: lowLyr.id,
                high_layer_id: highLyr.id
            }};
        }})()
        """

    def create_frequency_separation(
        self,
        blur_radius: float = 5.0,
        high_pass_radius: float = 2.5,
        group_name: str = "FreqSep_Retouch",
        low_opacity: float = 75.0,
        high_opacity: float = 45.0,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_frequency_separation(blur_radius, high_pass_radius, group_name, low_opacity, high_opacity).strip()});"
        )

    def _op_js_update_layer_color_or_adjustment(
        self,
        layer_id_expr: str = "null",
        layer_name: Optional[str] = None,
        adjustment_type: str = "auto",
        hex_color: Optional[str] = None,
        hue: Optional[int] = None,
        saturation: Optional[int] = None,
        lightness: Optional[int] = None,
        colorize: Optional[bool] = None,
        points: Optional[Sequence[Sequence[float]]] = None,
        channel: str = "composite",
        shadows: Optional[Sequence[int]] = None,
        midtones: Optional[Sequence[int]] = None,
        highlights: Optional[Sequence[int]] = None,
        exposure: Optional[float] = None,
        offset: Optional[float] = None,
        gamma_correction: Optional[float] = None,
        shadow_in: Optional[int] = None,
        gamma: Optional[float] = None,
        highlight_in: Optional[int] = None,
        density: Optional[float] = None,
        opacity: Optional[float] = None,
        blend_mode: Optional[str] = None,
        visible: Optional[bool] = None,
        new_name: Optional[str] = None,
    ) -> str:
        """Modify an existing Solid Color or Adjustment Layer IN-PLACE (~ SỬA, no duplicate trash layer)."""
        rgb_tuple = _hex_to_rgb(hex_color) if hex_color else None
        pts_list = [[float(p[0]), float(p[1])] for p in points] if points else None
        ch_map = {"composite": "Cmps", "rgb": "Cmps", "red": "Rd  ", "green": "Grn ", "blue": "Bl  "}
        ch_code = ch_map.get(channel.lower(), "Cmps")
        sh = [int(v) for v in shadows] if shadows else None
        md = [int(v) for v in midtones] if midtones else None
        hl = [int(v) for v in highlights] if highlights else None

        return f"""
        (function() {{
            var doc = app.activeDocument;
            var lid = {layer_id_expr};
            var lyr = null;
            if (lid !== null) {{ lyr = __findLayerById(doc, lid); }}
            if (!lyr && {_js(layer_name)}) {{ lyr = __findLayerByName(doc, {_js(layer_name)}); }}
            if (!lyr) {{ throw new Error('Target layer not found for in-place update: ' + String(lid || {_js(layer_name)})); }}

            __selectLayerById(lyr.id);
            var kindStr = (lyr.typename === 'LayerSet') ? 'GROUP' : String(lyr.kind);
            var adjType = {_js(adjustment_type)}.toLowerCase();
            if (adjType === 'auto') {{
                if (kindStr === 'LayerKind.SOLIDFILL') adjType = 'solid_color';
                else if (kindStr === 'LayerKind.HUESATURATION') adjType = 'hue_saturation';
                else if (kindStr === 'LayerKind.CURVES') adjType = 'curves';
                else if (kindStr === 'LayerKind.COLORBALANCE') adjType = 'color_balance';
                else if (kindStr === 'LayerKind.EXPOSURE') adjType = 'exposure';
                else if (kindStr === 'LayerKind.LEVELS') adjType = 'levels';
                else if (kindStr === 'LayerKind.PHOTOFILTER') adjType = 'photo_filter';
            }}

            var rgbVal = {_js(list(rgb_tuple) if rgb_tuple else None)};
            if (adjType === 'solid_color' && rgbVal !== null) {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(sTID('contentLayer'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var solid = new ActionDescriptor();
                solid.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc(rgbVal[0], rgbVal[1], rgbVal[2]));
                d.putObject(cTID('T   '), sTID('solidColorLayer'), solid);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'hue_saturation') {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var hs = new ActionDescriptor();
                hs.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
                if ({_js(colorize)} !== null) {{ hs.putBoolean(cTID('Clrz'), {_js(colorize)}); }}
                var list = new ActionList();
                var entry = new ActionDescriptor();
                entry.putInteger(cTID('H   '), {int(hue or 0)});
                entry.putInteger(cTID('Strt'), {int(saturation or 0)});
                entry.putInteger(cTID('Lght'), {int(lightness or 0)});
                list.putObject(cTID('Hst2'), entry);
                hs.putList(cTID('Adjs'), list);
                d.putObject(cTID('T   '), cTID('HStr'), hs);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'curves' && {_js(pts_list)} !== null) {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var crvs = new ActionDescriptor();
                crvs.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
                var aList = new ActionList();
                var ce = new ActionDescriptor();
                var chRef = new ActionReference();
                chRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID({_js(ch_code)}));
                ce.putReference(cTID('Chnl'), chRef);
                var pts = {_js(pts_list)};
                var pList = new ActionList();
                for (var i = 0; i < pts.length; i++) {{
                    var pd = new ActionDescriptor();
                    pd.putDouble(cTID('Hrzn'), pts[i][0]);
                    pd.putDouble(cTID('Vrtc'), pts[i][1]);
                    pList.putObject(cTID('Pnt '), pd);
                }}
                ce.putList(cTID('Crv '), pList);
                aList.putObject(cTID('CrvA'), ce);
                crvs.putList(cTID('Adjs'), aList);
                d.putObject(cTID('T   '), cTID('Crvs'), crvs);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'color_balance') {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var cb = new ActionDescriptor();
                var shv = {_js(sh or [0, 0, 0])};
                var mdv = {_js(md or [0, 0, 0])};
                var hlv = {_js(hl or [0, 0, 0])};
                var shL = new ActionList(); shL.putInteger(shv[0]); shL.putInteger(shv[1]); shL.putInteger(shv[2]);
                var mdL = new ActionList(); mdL.putInteger(mdv[0]); mdL.putInteger(mdv[1]); mdL.putInteger(mdv[2]);
                var hlL = new ActionList(); hlL.putInteger(hlv[0]); hlL.putInteger(hlv[1]); hlL.putInteger(hlv[2]);
                cb.putList(cTID('ShdL'), shL);
                cb.putList(cTID('MdtL'), mdL);
                cb.putList(cTID('HghL'), hlL);
                cb.putBoolean(cTID('PrsL'), true);
                d.putObject(cTID('T   '), cTID('ClrB'), cb);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'exposure') {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var ex = new ActionDescriptor();
                ex.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
                ex.putDouble(cTID('Exps'), {float(exposure or 0.0)});
                ex.putDouble(cTID('Ofst'), {float(offset or 0.0)});
                ex.putDouble(sTID('gammaCorrection'), {float(gamma_correction if gamma_correction is not None else 1.0)});
                d.putObject(cTID('T   '), cTID('Exps'), ex);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'levels') {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var lv = new ActionDescriptor();
                lv.putEnumerated(sTID('presetKind'), sTID('presetKindType'), sTID('presetKindCustom'));
                var aList = new ActionList();
                var le = new ActionDescriptor();
                var chRef = new ActionReference();
                chRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Cmps'));
                le.putReference(cTID('Chnl'), chRef);
                var inp = new ActionList();
                inp.putInteger({int(shadow_in if shadow_in is not None else 0)});
                inp.putInteger({int(highlight_in if highlight_in is not None else 255)});
                le.putList(cTID('Inpt'), inp);
                le.putDouble(cTID('Gmm '), {float(gamma if gamma is not None else 1.0)});
                aList.putObject(cTID('LvlA'), le);
                lv.putList(cTID('Adjs'), aList);
                d.putObject(cTID('T   '), cTID('Lvls'), lv);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }} else if (adjType === 'photo_filter' && rgbVal !== null) {{
                var d = new ActionDescriptor();
                var r = new ActionReference();
                r.putEnumerated(cTID('AdjL'), cTID('Ordn'), cTID('Trgt'));
                d.putReference(cTID('null'), r);
                var pf = new ActionDescriptor();
                pf.putObject(cTID('Clr '), cTID('RGBC'), __makeRgbDesc(rgbVal[0], rgbVal[1], rgbVal[2]));
                pf.putInteger(cTID('Dnst'), {int(density if density is not None else 25)});
                pf.putBoolean(cTID('PrsL'), true);
                d.putObject(cTID('T   '), sTID('photoFilter'), pf);
                executeAction(cTID('setd'), d, DialogModes.NO);
            }}

            if ({_js(new_name)} !== null) {{ lyr.name = {_js(new_name)}; }}
            if ({_js(visible)} !== null) {{ lyr.visible = {_js(visible)}; }}
            if ({_js(opacity)} !== null) {{ lyr.opacity = {_js(opacity)}; }}
            if ({_js(blend_mode)} !== null) {{ __applyBlendMode(lyr, {_js(blend_mode)}); }}
            return __layerMeta(lyr);
        }})()
        """

    def update_layer_color_or_adjustment(
        self,
        layer_id: Optional[int] = None,
        layer_name: Optional[str] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        return self.eval_jsx(
            f"return ({self._op_js_update_layer_color_or_adjustment(_js(layer_id), layer_name, **kwargs).strip()});"
        )

    # ------------------------------------------------------------------
    # 8. History Control & Single-Step suspendHistory() Batch Execution
    # ------------------------------------------------------------------
    def get_history_info(self) -> Dict[str, Any]:
        return self.eval_jsx(
            """
            var doc = app.activeDocument;
            var states = [];
            var activeIdx = -1;
            var activeName = '';
            try { activeName = doc.activeHistoryState.name; } catch (e) {}
            for (var i = 0; i < doc.historyStates.length; i++) {
                var hs = doc.historyStates[i];
                var isAct = (hs === doc.activeHistoryState);
                if (isAct) { activeIdx = i; }
                states.push({ index: i, name: hs.name, snapshot: !!hs.snapshot, active: isAct });
            }
            return {
                history_count: doc.historyStates.length,
                active_history_index: activeIdx,
                active_history_name: activeName,
                states: states
            };
            """
        )

    def undo(self, steps: int = 1) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var activeIdx = -1;
            for (var i = 0; i < doc.historyStates.length; i++) {{
                if (doc.historyStates[i] === doc.activeHistoryState) {{ activeIdx = i; break; }}
            }}
            var targetIdx = activeIdx - {int(steps)};
            if (targetIdx < 0) {{ targetIdx = 0; }}
            if (activeIdx >= 0 && targetIdx !== activeIdx) {{
                doc.activeHistoryState = doc.historyStates[targetIdx];
            }}
            return {{
                previous_index: activeIdx,
                active_history_index: targetIdx,
                active_history_name: doc.activeHistoryState.name,
                history_count: doc.historyStates.length
            }};
            """
        )

    def redo(self, steps: int = 1) -> Dict[str, Any]:
        return self.eval_jsx(
            f"""
            var doc = app.activeDocument;
            var activeIdx = -1;
            for (var i = 0; i < doc.historyStates.length; i++) {{
                if (doc.historyStates[i] === doc.activeHistoryState) {{ activeIdx = i; break; }}
            }}
            var maxIdx = doc.historyStates.length - 1;
            var targetIdx = activeIdx + {int(steps)};
            if (targetIdx > maxIdx) {{ targetIdx = maxIdx; }}
            if (activeIdx >= 0 && targetIdx !== activeIdx) {{
                doc.activeHistoryState = doc.historyStates[targetIdx];
            }}
            return {{
                previous_index: activeIdx,
                active_history_index: targetIdx,
                active_history_name: doc.activeHistoryState.name,
                history_count: doc.historyStates.length
            }};
            """
        )

    def _build_batch_op_js(self, op: Dict[str, Any]) -> str:
        """Translate a declarative operation dict into an ES3 JS expression for suspendHistory."""
        kind = op["op"]

        def _ref_expr(id_key: str = "target_layer_id", ref_key: str = "target_ref") -> str:
            if op.get(ref_key):
                return f"(__vars[{_js(op[ref_key])}] ? __vars[{_js(op[ref_key])}].id : null)"
            return _js(op.get(id_key))

        def _group_opt() -> Optional[str]:
            return op.get("parent_group") or op.get("group_name") or op.get("target_group")

        if kind == "ensure_standard_groups":
            return self._op_js_ensure_standard_groups()
        if kind == "place_smart_object":
            return self._op_js_place_embedded_smart_object(
                file_path=op["file_path"],
                name=op.get("name"),
                group_name=_group_opt(),
                x=op.get("x"),
                y=op.get("y"),
                width=op.get("width"),
                height=op.get("height"),
                scale_pct=op.get("scale_pct"),
                opacity=op.get("opacity"),
                blend_mode=op.get("blend_mode"),
                full_frame=bool(op.get("full_frame", False)),
            )
        if kind == "solid_color":
            return self._op_js_solid_color_fill(
                hex_color=op["hex_color"],
                name=op.get("name", "Solid_Color"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
                blend_mode=op.get("blend_mode", "normal"),
            )
        if kind == "curves":
            return self._op_js_curves_adjustment(
                points=op.get("points", ((0, 0), (128, 138), (255, 255))),
                name=op.get("name", "Curves_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                channel=op.get("channel", "composite"),
                opacity=float(op.get("opacity", 100.0)),
                blend_mode=op.get("blend_mode", "normal"),
            )
        if kind == "hue_saturation":
            return self._op_js_hue_saturation_adjustment(
                hue=int(op.get("hue", 0)),
                saturation=int(op.get("saturation", 0)),
                lightness=int(op.get("lightness", 0)),
                colorize=bool(op.get("colorize", False)),
                name=op.get("name", "HueSat_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
                blend_mode=op.get("blend_mode", "normal"),
            )
        if kind == "levels":
            return self._op_js_levels_adjustment(
                shadow_in=int(op.get("shadow_in", 0)),
                gamma=float(op.get("gamma", 1.0)),
                highlight_in=int(op.get("highlight_in", 255)),
                name=op.get("name", "Levels_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
            )
        if kind == "color_balance":
            return self._op_js_color_balance_adjustment(
                shadows=op.get("shadows", (0, 0, 0)),
                midtones=op.get("midtones", (0, 0, 0)),
                highlights=op.get("highlights", (0, 0, 0)),
                preserve_luminosity=bool(op.get("preserve_luminosity", True)),
                name=op.get("name", "ColorBalance_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
            )
        if kind == "add_layer_mask":
            return self._op_js_add_layer_mask(
                layer_id_expr=_ref_expr("layer_id", "target_ref"),
                reveal_all=bool(op.get("reveal_all", True)),
            )
        if kind == "gaussian_blur":
            return self._op_js_apply_gaussian_blur(
                radius=float(op.get("radius", 5.0)),
                layer_id_expr=_ref_expr("layer_id", "target_ref"),
            )
        if kind == "layer_style":
            return self._op_js_apply_layer_style(
                layer_id_expr=_ref_expr("layer_id", "target_ref"),
                drop_shadow=op.get("drop_shadow"),
                stroke=op.get("stroke"),
                outer_glow=op.get("outer_glow"),
                color_overlay=op.get("color_overlay"),
            )
        if kind == "add_text":
            return self._op_js_add_text_layer(
                text=op["text"],
                name=op.get("name"),
                group_name=_group_opt(),
                x=float(op.get("x", 540.0)),
                y=float(op.get("y", 200.0)),
                font_name=op.get("font_name", "Arial-BoldMT"),
                font_size=float(op.get("font_size", 48.0)),
                hex_color=op.get("hex_color", "#FFFFFF"),
                alignment=op.get("alignment", "center"),
                tracking=int(op.get("tracking", 0)),
                leading=op.get("leading"),
                faux_bold=bool(op.get("faux_bold", False)),
                max_width_px=op.get("max_width_px"),
            )
        if kind == "exposure":
            return self._op_js_exposure_adjustment(
                exposure=float(op.get("exposure", 0.0)),
                offset=float(op.get("offset", 0.0)),
                gamma_correction=float(op.get("gamma_correction", 1.0)),
                name=op.get("name", "Exposure_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
            )
        if kind == "photo_filter":
            return self._op_js_photo_filter_adjustment(
                hex_color=op.get("hex_color", "#EC8A00"),
                density=float(op.get("density", 25.0)),
                preserve_luminosity=bool(op.get("preserve_luminosity", True)),
                name=op.get("name", "PhotoFilter_Adjust"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
            )
        if kind == "high_pass":
            return self._op_js_high_pass(
                radius=float(op.get("radius", 3.0)),
                layer_id_expr=_ref_expr("layer_id", "target_ref"),
                blend_mode=op.get("blend_mode"),
                opacity=op.get("opacity"),
            )
        if kind == "surface_blur":
            return self._op_js_surface_blur(
                radius=float(op.get("radius", 6.0)),
                threshold=int(op.get("threshold", 15)),
                layer_id_expr=_ref_expr("layer_id", "target_ref"),
            )
        if kind == "frequency_separation":
            return self._op_js_frequency_separation(
                blur_radius=float(op.get("blur_radius", 5.0)),
                high_pass_radius=float(op.get("high_pass_radius", 2.5)),
                group_name=_group_opt() or "FreqSep_Retouch",
                low_opacity=float(op.get("low_opacity", 75.0)),
                high_opacity=float(op.get("high_opacity", 45.0)),
            )
        if kind == "update_layer_color_or_adjustment":
            lid_key = "layer_id" if op.get("layer_id") is not None else "target_layer_id"
            return self._op_js_update_layer_color_or_adjustment(
                layer_id_expr=_ref_expr(lid_key, "target_ref"),
                layer_name=op.get("layer_name"),
                adjustment_type=op.get("adjustment_type", "auto"),
                hex_color=op.get("hex_color"),
                hue=op.get("hue"),
                saturation=op.get("saturation"),
                lightness=op.get("lightness"),
                colorize=op.get("colorize"),
                points=op.get("points"),
                channel=op.get("channel", "composite"),
                shadows=op.get("shadows"),
                midtones=op.get("midtones"),
                highlights=op.get("highlights"),
                exposure=op.get("exposure"),
                offset=op.get("offset"),
                gamma_correction=op.get("gamma_correction"),
                shadow_in=op.get("shadow_in"),
                gamma=op.get("gamma"),
                highlight_in=op.get("highlight_in"),
                density=op.get("density"),
                opacity=op.get("opacity"),
                blend_mode=op.get("blend_mode"),
                visible=op.get("visible"),
                new_name=op.get("new_name"),
            )
        if kind == "set_layer_properties":
            lid_key = "layer_id" if op.get("layer_id") is not None else "target_layer_id"
            lid_e = _ref_expr(lid_key, "target_ref")
            return f"""(function() {{
                var lyr = null;
                var lid = {lid_e};
                if (lid !== null) lyr = __findLayerById(app.activeDocument, lid);
                if (!lyr && {_js(op.get("layer_name"))}) lyr = __findLayerByName(app.activeDocument, {_js(op.get("layer_name"))});
                if (!lyr) throw new Error('Layer not found for set_layer_properties');
                if ({_js(op.get("new_name") or op.get("name"))} !== null) lyr.name = {_js(op.get("new_name") or op.get("name"))};
                if ({_js(op.get("visible"))} !== null) lyr.visible = {_js(op.get("visible"))};
                if ({_js(op.get("opacity"))} !== null) lyr.opacity = {_js(op.get("opacity"))};
                if ({_js(op.get("fill_opacity"))} !== null && lyr.typename === 'ArtLayer') lyr.fillOpacity = {_js(op.get("fill_opacity"))};
                if ({_js(op.get("blend_mode"))} !== null) __applyBlendMode(lyr, {_js(op.get("blend_mode"))});
                return __layerMeta(lyr);
            }})()"""
        if kind == "update_text":
            lid_e = _ref_expr("layer_id", "target_ref")
            raw_new_txt = op.get("new_text") if op.get("new_text") is not None else op.get("text")
            ps_new_txt = _normalize_ps_text(raw_new_txt) if raw_new_txt is not None else None
            res_font = self.resolve_font_name(op.get("font_name")) if op.get("font_name") else None
            rgb_js = ""
            if op.get("hex_color"):
                r, g, b = _hex_to_rgb(op["hex_color"])
                rgb_js = f"var col = new SolidColor(); col.rgb.red = {r}; col.rgb.green = {g}; col.rgb.blue = {b}; ti.color = col;"
            return f"""(function() {{
                var lid = {lid_e};
                var lyr = (lid !== null) ? __findLayerById(app.activeDocument, lid) : __findLayerByName(app.activeDocument, {_js(op.get("layer_name"))});
                if (!lyr || lyr.kind !== LayerKind.TEXT) throw new Error('Text layer not found');
                var ti = lyr.textItem;
                if ({_js(ps_new_txt)} !== null) ti.contents = {_js(ps_new_txt)};
                if ({_js(op.get("font_size"))} !== null) ti.size = UnitValue({_js(op.get("font_size"))}, 'px');
                if ({_js(res_font)} !== null) {{ try {{ ti.font = {_js(res_font)}; }} catch (e) {{}} }}
                {rgb_js}
                var reqMaxW = {_js(op.get("max_width_px"))};
                if (reqMaxW !== null && Number(reqMaxW) > 0) {{
                    var limitW = Number(reqMaxW);
                    for (var iter = 0; iter < 5; iter++) {{
                        var tb = lyr.bounds;
                        var curW = tb[2].as('px') - tb[0].as('px');
                        if (curW <= limitW || curW <= 1) {{ break; }}
                        var ratio = (limitW / curW) * 0.985;
                        ti.size = UnitValue(Math.max(8.0, ti.size.as('px') * ratio), 'px');
                    }}
                }}
                var m = __layerMeta(lyr); m.text_content = ti.contents; return m;
            }})()"""
        if kind == "transform_layer":
            lid_key = "layer_id" if op.get("layer_id") is not None else "target_layer_id"
            return self._op_js_transform_layer(
                layer_id_expr=_ref_expr(lid_key, "target_ref"),
                layer_name=op.get("layer_name"),
                dx=float(op.get("dx", 0.0)),
                dy=float(op.get("dy", 0.0)),
                scale_x=float(op.get("scale_x", 100.0)),
                scale_y=float(op.get("scale_y", 100.0)),
                angle=float(op.get("angle", 0.0)),
                skew_x=float(op.get("skew_x", 0.0)),
                skew_y=float(op.get("skew_y", 0.0)),
                perspective_corners=op.get("perspective_corners"),
            )
        if kind in ("create_gradient_fill", "gradient_fill"):
            return self._op_js_create_gradient_fill(
                stops=op.get("stops") or [],
                gradient_type=op.get("gradient_type") or op.get("type") or "linear",
                angle=float(op.get("angle", 90.0)),
                scale=float(op.get("scale", 100.0)),
                reverse=bool(op.get("reverse", False)),
                dither=bool(op.get("dither", True)),
                name=op.get("name", "Gradient_Fill"),
                group_name=_group_opt(),
                target_layer_id_expr=_ref_expr(),
                clipping_mask=bool(op.get("clipping_mask", False)),
                opacity=float(op.get("opacity", 100.0)),
                blend_mode=op.get("blend_mode", "normal"),
            )
        if kind in ("add_shape_layer", "shape_layer"):
            return self._op_js_add_shape_layer(
                shape=op.get("shape") or op.get("shape_type") or "rectangle",
                x=float(op.get("x", 100.0)),
                y=float(op.get("y", 100.0)),
                width=float(op.get("width", 300.0)),
                height=float(op.get("height", 80.0)),
                hex_color=op.get("hex_color") or op.get("color") or "#FFFFFF",
                corner_radius=float(op.get("corner_radius", op.get("radius", 0.0))),
                thickness=op.get("thickness"),
                x1=op.get("x1"),
                y1=op.get("y1"),
                x2=op.get("x2"),
                y2=op.get("y2"),
                angle=float(op.get("angle", 0.0)),
                stroke_color=op.get("stroke_color"),
                stroke_width=float(op.get("stroke_width", 0.0)),
                opacity=float(op.get("opacity", 100.0)),
                blend_mode=op.get("blend_mode", "normal"),
                name=op.get("name"),
                group_name=_group_opt(),
            )
        if kind == "duplicate_layer":
            lid_e = _ref_expr("layer_id", "target_ref")
            grp_target = _group_opt()
            return f"""(function() {{
                var doc = app.activeDocument;
                var lid = {lid_e};
                var lyr = (lid !== null) ? __findLayerById(doc, lid) : (__findLayerByName(doc, {_js(op.get("layer_name"))}) || doc.activeLayer);
                if (!lyr) throw new Error('Layer not found for duplicate_layer');
                var dup = lyr.duplicate();
                if ({_js(op.get("new_name") or op.get("name"))}) dup.name = {_js(op.get("new_name") or op.get("name"))};
                if ({_js(grp_target)}) __moveIntoGroup(doc, dup, {_js(grp_target)});
                return __layerMeta(dup);
            }})()"""
        if kind == "delete_layer":
            lid_e = _ref_expr("layer_id", "target_ref")
            return f"""(function() {{
                var lid = {lid_e};
                var lyr = (lid !== null) ? __findLayerById(app.activeDocument, lid) : __findLayerByName(app.activeDocument, {_js(op.get("layer_name"))});
                if (!lyr) return {{ deleted: false }};
                var n = lyr.name; var i = lyr.id; lyr.remove();
                return {{ deleted: true, id: i, name: n }};
            }})()"""
        if kind in ("remove_regions", "inpaint_regions"):
            return self._op_js_content_aware_remove_regions(
                boxes=op.get("boxes") or op.get("regions") or [],
                name=op.get("name", "Cleaned_Object_Removal"),
                expand_pct=float(op.get("expand_pct", 0.015)),
                feather_px=float(op.get("feather_px", 6.0)),
                target_layer_id_expr=_ref_expr("layer_id" if op.get("layer_id") is not None else "target_layer_id", "target_ref"),
                group_name=_group_opt(),
            )
        if kind == "enforce_group_order":
            return self._op_js_enforce_group_order(
                ordered_group_names=op.get("ordered_group_names") or op.get("groups") or [],
                bottom_to_top=bool(op.get("bottom_to_top", False)),
            )
        if kind == "reorder_layer_in_group":
            lid_key = "layer_id" if op.get("layer_id") is not None else "target_layer_id"
            return self._op_js_reorder_layer_in_group(
                layer_id_expr=_ref_expr(lid_key, "target_ref"),
                layer_name=op.get("layer_name") or op.get("name"),
                position=op.get("position"),
                before_layer_id_expr=_ref_expr("before_layer_id", "before_ref"),
                before_layer_name=op.get("before_layer_name"),
                after_layer_id_expr=_ref_expr("after_layer_id", "after_ref"),
                after_layer_name=op.get("after_layer_name"),
            )
        if kind == "enforce_text_line_spacing":
            return self._op_js_enforce_text_line_spacing(
                min_gap_ratio=float(op.get("min_gap_ratio", 0.18)),
                min_gap_px=float(op.get("min_gap_px", 8.0)),
                target_layer_ids=op.get("target_layer_ids"),
            )
        if kind in ("select_subject_mask", "remove_background"):
            lid_key = "layer_id" if op.get("layer_id") is not None else "target_layer_id"
            return self._op_js_select_subject_mask(
                layer_id_expr=_ref_expr(lid_key, "target_ref"),
                name=op.get("name"),
                duplicate_if_background=bool(op.get("duplicate_if_background", True)),
                hide_background=bool(op.get("hide_background", True)),
                feather_px=float(op.get("feather_px", 0.0)),
                invert=bool(op.get("invert", False)),
                sample_all_layers=bool(op.get("sample_all_layers", False)),
                group_name=_group_opt(),
            )
        raise ValueError(f"Unsupported batch op: {kind!r}")

    def _op_js_content_aware_remove_regions(
        self,
        boxes: Sequence[Sequence[float]],
        name: str = "Cleaned_Object_Removal",
        expand_pct: float = 0.015,
        feather_px: float = 6.0,
        target_layer_id_expr: str = "null",
        group_name: Optional[str] = None,
    ) -> str:
        """100% Native Photoshop 2024 Non-Destructive Content-Aware Fill on a new layer above Background (or in parent_group)."""
        boxes_js = _js([[float(v) for v in b[:4]] for b in boxes if isinstance(b, (list, tuple)) and len(b) >= 4])
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var w = doc.width.as('px');
            var h = doc.height.as('px');
            var boxes = {boxes_js};
            if (!boxes || boxes.length === 0) {{
                throw new Error('No valid boxes for native Content-Aware Fill remove_regions');
            }}
            var tid = {target_layer_id_expr};
            var srcLyr = (tid !== null) ? __findLayerById(doc, tid) : null;
            if (!srcLyr) {{
                srcLyr = doc.layers[doc.layers.length - 1];
            }}
            var dup = srcLyr.duplicate();
            dup.name = {_js(name)};
            try {{ dup.move(srcLyr, ElementPlacement.PLACEBEFORE); }} catch (eM) {{}}
            __selectLayerById(dup.id);
            if (dup.kind === LayerKind.SMARTOBJECT) {{
                try {{ dup.rasterize(RasterizeType.ENTIRELAYER); }} catch (eR) {{}}
            }}

            var maxVal = 0;
            for (var i = 0; i < boxes.length; i++) {{
                for (var j = 0; j < 4; j++) {{
                    if (Math.abs(boxes[i][j]) > maxVal) maxVal = Math.abs(boxes[i][j]);
                }}
            }}
            var isRatio = (maxVal <= 1.05);
            var isPct = (!isRatio && maxVal <= 100.0 && Math.min(w, h) >= 200);
            var padX = Math.max(4, w * {float(expand_pct)});
            var padY = Math.max(4, h * {float(expand_pct)});

            doc.selection.deselect();
            for (var b = 0; b < boxes.length; b++) {{
                var bx1 = boxes[b][0], by1 = boxes[b][1], bx2 = boxes[b][2], by2 = boxes[b][3];
                if (bx1 > bx2) {{ var t1 = bx1; bx1 = bx2; bx2 = t1; }}
                if (by1 > by2) {{ var t2 = by1; by1 = by2; by2 = t2; }}
                if (isRatio) {{ bx1 *= w; bx2 *= w; by1 *= h; by2 *= h; }}
                else if (isPct) {{ bx1 = (bx1 / 100.0) * w; bx2 = (bx2 / 100.0) * w; by1 = (by1 / 100.0) * h; by2 = (by2 / 100.0) * h; }}
                var x1 = Math.max(0, Math.min(w - 1, Math.round(bx1 - padX)));
                var y1 = Math.max(0, Math.min(h - 1, Math.round(by1 - padY)));
                var x2 = Math.max(x1 + 2, Math.min(w, Math.round(bx2 + padX)));
                var y2 = Math.max(y1 + 2, Math.min(h, Math.round(by2 + padY * 1.35)));
                var region = [[x1, y1], [x2, y1], [x2, y2], [x1, y2]];
                doc.selection.select(region, b === 0 ? SelectionType.REPLACE : SelectionType.EXTEND, {float(feather_px)}, true);
            }}

            var flDesc = new ActionDescriptor();
            flDesc.putEnumerated(cTID('Usng'), cTID('FlCn'), sTID('contentAware'));
            flDesc.putBoolean(sTID('contentAwareColorAdaptationFill'), true);
            flDesc.putUnitDouble(cTID('Opct'), cTID('#Prc'), 100.0);
            flDesc.putEnumerated(cTID('Md  '), cTID('BlnM'), cTID('Nrml'));
            executeAction(cTID('Fl  '), flDesc, DialogModes.NO);
            doc.selection.deselect();
            if ({_js(group_name)}) {{
                __moveIntoGroup(doc, dup, {_js(group_name)});
            }}
            return __layerMeta(dup);
        }})()
        """

    def _op_js_select_subject_mask(
        self,
        layer_id_expr: str = "null",
        name: Optional[str] = None,
        duplicate_if_background: bool = True,
        hide_background: bool = True,
        feather_px: float = 0.0,
        invert: bool = False,
        sample_all_layers: bool = False,
        group_name: Optional[str] = None,
    ) -> str:
        """100% Native Photoshop 2024 `Select Subject` (`autoCutout`) + Non-Destructive Layer Mask."""
        return f"""
        (function() {{
            var doc = app.activeDocument;
            var lid = {layer_id_expr};
            var lyr = (lid !== null) ? __findLayerById(doc, lid) : doc.activeLayer;
            if (!lyr) {{ lyr = doc.layers[doc.layers.length - 1]; }}

            var wasBg = false;
            try {{ wasBg = !!lyr.isBackgroundLayer; }} catch (eBg) {{}}
            var bgOrig = null;
            var wantName = {_js(name)};
            var shouldDup = (
                {_js(bool(duplicate_if_background))} && (
                    wasBg || (lid === null && wantName && lyr.name !== wantName)
                )
            );

            if (shouldDup) {{
                bgOrig = wasBg ? lyr : null;
                var dup = lyr.duplicate();
                dup.name = wantName || 'Subject_Cutout';
                try {{ dup.move(lyr, ElementPlacement.PLACEBEFORE); }} catch (eM) {{}}
                lyr = dup;
            }} else if (wasBg) {{
                lyr.isBackgroundLayer = false;
                if (wantName) {{ lyr.name = wantName; }}
            }} else if (wantName) {{
                lyr.name = wantName;
            }}

            __selectLayerById(lyr.id);
            doc.selection.deselect();

            // Run native Adobe Photoshop 2024 Select Subject (`autoCutout`)
            var scDesc = new ActionDescriptor();
            scDesc.putBoolean(sTID('sampleAllLayers'), {_js(bool(sample_all_layers))});
            executeAction(sTID('autoCutout'), scDesc, DialogModes.NO);

            if ({float(feather_px)} > 0.0) {{
                try {{ doc.selection.feather({float(feather_px)}); }} catch (eF) {{}}
            }}
            if ({_js(bool(invert))}) {{
                try {{ doc.selection.invert(); }} catch (eInv) {{}}
            }}

            // Remove existing layer mask if present so Make Mask never conflicts
            var amBefore = __getLayerAMFlags(lyr.id);
            if (amBefore.has_mask) {{
                try {{
                    var dDesc = new ActionDescriptor();
                    var dRef = new ActionReference();
                    dRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Msk '));
                    dDesc.putReference(cTID('null'), dRef);
                    executeAction(cTID('Dlt '), dDesc, DialogModes.NO);
                }} catch (eDel) {{}}
            }}

            // Create Non-Destructive Layer Mask (Reveal Selection) editable with Brush B
            var mDesc = new ActionDescriptor();
            mDesc.putClass(cTID('Nw  '), cTID('Chnl'));
            var mRef = new ActionReference();
            mRef.putEnumerated(cTID('Chnl'), cTID('Chnl'), cTID('Msk '));
            mDesc.putReference(cTID('At  '), mRef);
            mDesc.putEnumerated(cTID('Usng'), cTID('UsrM'), cTID('RvlS'));
            executeAction(cTID('Mk  '), mDesc, DialogModes.NO);
            doc.selection.deselect();

            if ({_js(group_name)}) {{
                __moveIntoGroup(doc, lyr, {_js(group_name)});
            }}

            if (bgOrig && {_js(bool(hide_background))}) {{
                try {{ bgOrig.visible = false; }} catch (eVis) {{}}
            }}

            var meta = __layerMeta(lyr);
            meta.has_mask = true;
            return meta;
        }})()
        """

    def remove_regions(
        self,
        boxes: Sequence[Sequence[float]],
        name: str = "Cleaned_Object_Removal",
        expand_pct: float = 0.015,
        feather_px: float = 6.0,
        parent_group: Optional[str] = None,
        group_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Non-destructively remove objects in `boxes` using 100% Native Photoshop 2024 Content-Aware Fill."""
        return self.execute_batch(
            f"Remove Objects ({name})",
            [
                {
                    "op": "remove_regions",
                    "boxes": [list(b) for b in boxes],
                    "name": name,
                    "expand_pct": expand_pct,
                    "feather_px": feather_px,
                    "parent_group": parent_group or group_name,
                }
            ],
        )

    def select_subject_and_mask(
        self,
        layer_id: Optional[int] = None,
        name: Optional[str] = "Subject_Cutout",
        duplicate_if_background: bool = True,
        hide_background: bool = True,
        feather_px: float = 0.0,
        invert: bool = False,
        parent_group: Optional[str] = None,
        group_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Cut out subject using 100% Native Photoshop 2024 `Select Subject` + Non-Destructive Layer Mask."""
        return self.execute_batch(
            f"Select Subject Mask ({name or 'Subject'})",
            [
                {
                    "op": "select_subject_mask",
                    "layer_id": layer_id,
                    "name": name,
                    "duplicate_if_background": duplicate_if_background,
                    "hide_background": hide_background,
                    "feather_px": feather_px,
                    "invert": invert,
                    "parent_group": parent_group or group_name,
                }
            ],
        )

    def export_deliverables(
        self,
        project_dir: Optional[str | Path] = None,
        stem: Optional[str] = None,
        hide_reference_layers: bool = True,
        reference_patterns: Sequence[str] = ("00_REFERENCE", "REFERENCE", "REF_"),
        save_psd: bool = True,
        export_png: bool = True,
        export_jpg: bool = True,
        jpg_quality: int = 11,
        write_report: bool = True,
        workspace_root: Optional[str | Path] = None,
    ) -> Dict[str, Any]:
        """Save Master .psd + export clean .png/.jpg + design report 100% INSIDE `projects/`.

        - Guarantees ALL deliverables live inside `D:\\PhoToSop_AI_Studio\\projects\\<TenProject>\\`
          (or `projects\\_adhoc_exports\\<stem>\\` for ad-hoc photos) — NEVER writes into external
          reference folders.
        - When `hide_reference_layers=True`, temporarily hides matching reference layers/groups
          (e.g. `00_REFERENCE`) during PNG/JPG export using a scratch copy so the active document's
          layers and History panel remain 100% intact.
        """
        from datetime import datetime
        import re as _re

        ws_root = Path(workspace_root) if workspace_root else Path(__file__).resolve().parent.parent
        projects_root = (ws_root / "projects").resolve()
        projects_root.mkdir(parents=True, exist_ok=True)

        fp = self.get_layer_tree_fingerprint()
        if not fp.get("has_document"):
            raise PS2024Error("No active document in Photoshop 2024 to export deliverables.")

        raw_doc_stem = Path(str(fp.get("doc_name") or "Design")).stem
        safe_stem = _re.sub(r"[^A-Za-z0-9_-]+", "_", (stem or raw_doc_stem)).strip("_") or "Design"

        # Enforce 100% centralized storage inside D:\PhoToSop_AI_Studio\projects\
        pdir: Optional[Path] = None
        if project_dir:
            cand = Path(project_dir).resolve()
            try:
                cand.relative_to(projects_root)
                pdir = cand
            except ValueError:
                # Reject external write path; redirect safely into projects/_adhoc_exports/
                pdir = None

        if pdir is not None:
            pdir.mkdir(parents=True, exist_ok=True)
            exports_dir = pdir / "exports"
            exports_dir.mkdir(parents=True, exist_ok=True)
            meta_file = pdir / "project_meta.json"
            psd_filename = f"{safe_stem}_Master.psd"
            if meta_file.exists():
                try:
                    meta_data = json.loads(meta_file.read_text(encoding="utf-8"))
                    if meta_data.get("psd_file"):
                        psd_filename = str(meta_data["psd_file"])
                except Exception:
                    pass
            psd_path = pdir / psd_filename
        else:
            exports_dir = projects_root / "_adhoc_exports" / safe_stem
            exports_dir.mkdir(parents=True, exist_ok=True)
            psd_path = exports_dir / f"{safe_stem}_Master.psd"

        ts_tag = datetime.now().strftime("%Y%m%d_%H%M%S")
        png_path = exports_dir / f"{safe_stem}_{ts_tag}.png"
        jpg_path = exports_dir / f"{safe_stem}_{ts_tag}.jpg"
        report_path = exports_dir / f"{safe_stem}_{ts_tag}_report.json"

        saved_psd_str: Optional[str] = None
        if save_psd:
            self.save_as_psd(psd_path, as_copy=False)
            saved_psd_str = str(psd_path)

        # Export PNG & JPG from a temporary duplicate doc with reference layers hidden
        # so active document visibility & History panel are NEVER disturbed!
        patterns_lower = [str(p).strip().lower() for p in reference_patterns if str(p).strip()]
        png_posix = str(png_path.resolve()).replace("\\", "/")
        jpg_posix = str(jpg_path.resolve()).replace("\\", "/")
        q_val = max(1, min(12, int(jpg_quality)))

        exp_res = self.eval_jsx(
            f"""
            var src = app.activeDocument;
            var work = src.duplicate('__tmp_deliverables__', false);
            var hiddenRefs = [];
            try {{
                var pats = {_js(patterns_lower)};
                function matchesRef(name) {{
                    var low = String(name || '').toLowerCase();
                    for (var k = 0; k < pats.length; k++) {{
                        if (low.indexOf(pats[k]) >= 0) return true;
                    }}
                    return false;
                }}
                function hideRefs(container) {{
                    for (var i = 0; i < container.layers.length; i++) {{
                        var l = container.layers[i];
                        if (matchesRef(l.name)) {{
                            if (l.visible) {{
                                l.visible = false;
                                hiddenRefs.push(l.name);
                            }}
                        }} else if (l.typename === 'LayerSet') {{
                            hideRefs(l);
                        }}
                    }}
                }}
                if ({_js(bool(hide_reference_layers))}) {{
                    hideRefs(work);
                }}
                var outPng = null;
                if ({_js(bool(export_png))}) {{
                    var fp = new File({_js(png_posix)});
                    var po = new PNGSaveOptions();
                    po.compression = 6;
                    po.interlaced = false;
                    work.saveAs(fp, po, true, Extension.LOWERCASE);
                    outPng = fp.fsName;
                }}
                var outJpg = null;
                if ({_js(bool(export_jpg))}) {{
                    var fj = new File({_js(jpg_posix)});
                    var jo = new JPEGSaveOptions();
                    jo.quality = {q_val};
                    jo.embedColorProfile = true;
                    jo.formatOptions = FormatOptions.STANDARDBASELINE;
                    work.saveAs(fj, jo, true, Extension.LOWERCASE);
                    outJpg = fj.fsName;
                }}
                return {{
                    png_path: outPng,
                    jpg_path: outJpg,
                    hidden_reference_layers: hiddenRefs,
                    width: Math.round(work.width.as('px')),
                    height: Math.round(work.height.as('px'))
                }};
            }} finally {{
                work.close(SaveOptions.DONOTSAVECHANGES);
                app.activeDocument = src;
            }}
            """
        )

        result_payload: Dict[str, Any] = {
            "ok": True,
            "project_dir": str(pdir) if pdir else None,
            "exports_dir": str(exports_dir),
            "psd_path": saved_psd_str,
            "png_path": exp_res.get("png_path"),
            "jpg_path": exp_res.get("jpg_path"),
            "hidden_reference_layers": exp_res.get("hidden_reference_layers") or [],
            "width": exp_res.get("width"),
            "height": exp_res.get("height"),
            "layer_count": fp.get("layer_count", 0),
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }

        if write_report:
            report_path.write_text(json.dumps(result_payload, ensure_ascii=False, indent=2), encoding="utf-8")
            result_payload["report_path"] = str(report_path)
        return result_payload

    def execute_batch(
        self, history_name: str, operations: Sequence[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Run multiple operations wrapped in ONE `suspendHistory()` entry (1 Ctrl+Z undoes all).

        Any `export_deliverables` op is executed cleanly right after `suspendHistory()` finishes
        so saving files never conflicts with Photoshop's history snapshot.
        """
        ps_ops: List[Dict[str, Any]] = []
        export_ops: List[Dict[str, Any]] = []
        for op in operations:
            if str(op.get("op") or "") == "export_deliverables":
                export_ops.append(op)
            else:
                ps_ops.append(op)

        batch_out: Dict[str, Any] = {
            "history_name": history_name,
            "steps_count": 0,
            "results": [],
            "vars": {},
        }

        if ps_ops:
            step_lines: List[str] = []
            for idx, op in enumerate(ps_ops):
                expr = self._build_batch_op_js(op).strip()
                save_as = op.get("save_as")
                step_lines.append(f"  __curStep = 'step {idx} ({op['op']})';")
                step_lines.append(f"  var __r_{idx} = {expr};")
                step_lines.append(
                    f"  __batchResults.push({{ index: {idx}, op: {_js(op['op'])}, result: __r_{idx} }});"
                )
                if save_as:
                    step_lines.append(f"  __vars[{_js(save_as)}] = __r_{idx};")

            inner_body = "\n".join(step_lines)
            script = f"""
            __batchResults = [];
            __batchError = null;
            __curStep = 'init';
            __vars = {{}};
            __psStudioBatchRunner = function() {{
                try {{
{inner_body}
                }} catch (e) {{
                    __batchError = __curStep + ': ' + String(e && e.message ? e.message : e);
                }}
            }};
            app.activeDocument.suspendHistory({_js(history_name)}, '__psStudioBatchRunner()');
            if (__batchError !== null) {{
                throw new Error('Batch [' + {_js(history_name)} + '] failed: ' + __batchError);
            }}
            return {{
                history_name: {_js(history_name)},
                steps_count: __batchResults.length,
                results: __batchResults,
                vars: __vars
            }};
            """
            batch_out = self.eval_jsx(script)

        if export_ops:
            for eop in export_ops:
                exp = self.export_deliverables(
                    project_dir=eop.get("project_dir"),
                    stem=eop.get("stem") or eop.get("name"),
                    hide_reference_layers=bool(eop.get("hide_reference_layers", True)),
                    reference_patterns=eop.get("reference_patterns") or ("00_REFERENCE", "REFERENCE", "REF_"),
                    save_psd=bool(eop.get("save_psd", True)),
                    export_png=bool(eop.get("export_png", True)),
                    export_jpg=bool(eop.get("export_jpg", True)),
                    jpg_quality=int(eop.get("jpg_quality", 11)),
                    write_report=bool(eop.get("write_report", True)),
                )
                batch_out["results"].append({"index": len(batch_out["results"]), "op": "export_deliverables", "result": exp})
                batch_out["steps_count"] = len(batch_out["results"])
                batch_out["deliverables"] = exp

        return batch_out

    # ------------------------------------------------------------------
    # 9. Layer Tree Fingerprint (for PSStateWatcher & AI Context Diet)
    # ------------------------------------------------------------------
    def get_layer_tree_fingerprint(self) -> Dict[str, Any]:
        """Return a complete, deterministic layer tree + history snapshot of the active document."""
        return self.eval_jsx(
            """
            if (app.documents.length === 0) {
                return { has_document: false, layers: [] };
            }
            var doc = app.activeDocument;
            var docPath = '';
            try { docPath = doc.fullName.fsName; } catch (e) {}

            var activeHistIdx = -1;
            var activeHistName = '';
            try { activeHistName = doc.activeHistoryState.name; } catch (e) {}
            for (var hi = 0; hi < doc.historyStates.length; hi++) {
                if (doc.historyStates[hi] === doc.activeHistoryState) {
                    activeHistIdx = hi;
                    break;
                }
            }

            var flatLayers = [];
            function walk(container, parentId, parentName, depth) {
                for (var i = 0; i < container.layers.length; i++) {
                    var lyr = container.layers[i];
                    var isGroup = (lyr.typename === 'LayerSet');
                    var kindStr = isGroup ? 'GROUP' : String(lyr.kind);
                    var b = [0, 0, 0, 0];
                    try {
                        b = [
                            Math.round(lyr.bounds[0].as('px')),
                            Math.round(lyr.bounds[1].as('px')),
                            Math.round(lyr.bounds[2].as('px')),
                            Math.round(lyr.bounds[3].as('px'))
                        ];
                    } catch (eB) {}

                    var am = __getLayerAMFlags(lyr.id);
                    var textContent = null;
                    var textFont = null;
                    var textSize = null;
                    var textColor = null;
                    if (!isGroup && lyr.kind === LayerKind.TEXT) {
                        try { textContent = lyr.textItem.contents; } catch (e1) {}
                        try { textFont = lyr.textItem.font; } catch (e2) {}
                        try { textSize = Math.round(lyr.textItem.size.as('px') * 10) / 10; } catch (e3) {}
                        try { textColor = '#' + lyr.textItem.color.rgb.hexValue; } catch (e4) {}
                    }

                    flatLayers.push({
                        id: lyr.id,
                        name: lyr.name,
                        kind: kindStr,
                        is_group: isGroup,
                        is_smart_object: am.is_smart_object || (kindStr === 'LayerKind.SMARTOBJECT'),
                        parent_id: parentId,
                        parent_name: parentName,
                        depth: depth,
                        index: i,
                        visible: !!lyr.visible,
                        opacity: Math.round(lyr.opacity * 10) / 10,
                        fill_opacity: isGroup ? 100.0 : (Math.round(lyr.fillOpacity * 10) / 10),
                        blend_mode: String(lyr.blendMode),
                        grouped: isGroup ? false : !!lyr.grouped,
                        has_mask: am.has_mask,
                        has_vector_mask: am.has_vector_mask,
                        bounds: b,
                        effects: am.effects,
                        text_content: textContent,
                        text_font: textFont,
                        text_size: textSize,
                        text_color: textColor
                    });

                    if (isGroup) {
                        walk(lyr, lyr.id, lyr.name, depth + 1);
                    }
                }
            }
            walk(doc, null, null, 0);

            var activeLayerId = null;
            try { activeLayerId = doc.activeLayer.id; } catch (eAct) {}

            return {
                has_document: true,
                doc_name: doc.name,
                doc_path: docPath,
                width: Math.round(doc.width.as('px')),
                height: Math.round(doc.height.as('px')),
                resolution: doc.resolution,
                history_count: doc.historyStates.length,
                active_history_index: activeHistIdx,
                active_history_name: activeHistName,
                active_layer_id: activeLayerId,
                current_tool: __getCurrentToolId(),
                layer_count: flatLayers.length,
                layers: flatLayers
            };
            """
        )
