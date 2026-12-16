"""BrainProvider (agy CLI Headless + Gemini API Fallback + Windows Credential Manager).

Design rules from MASTER_PLAN_V4_PS2024.md:
1. Primary provider `agy_cli`: Runs `agy -p "..." --output-format stream-json`
   100% HEADLESS (zero Antigravity desktop window, zero sidebar chat spam).
2. Fallback provider `gemini_api`: Calls Gemini REST API using an API key stored
   securely in Windows Credential Manager (never plaintext in code/JSON) or env.
3. Context Diet: Every turn sends ONLY:
   (1) Canvas preview resized to max 1024px
   (2) Compact Layer Tree JSON + Human Edit Diff
   (3) Short 5-line Project summary + Active Brand Profile (~12 lines) + 2–3 targeted skills
   (4) Current prompt + attached asset paths
"""

from __future__ import annotations

import base64
import ctypes
import ctypes.wintypes as wt
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from PIL import Image, ImageDraw, ImageFont


CRED_TYPE_GENERIC = 1
CRED_PERSIST_LOCAL_MACHINE = 2
DEFAULT_GEMINI_CRED_TARGET = "PhoToSop_AI_Studio/gemini_api_key"
GEMINI_CRED_TARGETS = (
    "PhoToSop_AI_Studio/gemini_api_key",
    "PhoToSop_AI_Studio:GEMINI_API_KEY",
)
DEFAULT_IMAGE_CRED_TARGET = "PhoToSop_AI_Studio/image_api_key"
DEFAULT_AGY_MODEL = os.environ.get("PS_STUDIO_AGY_MODEL", "gemini-4-neon-medium")
DEFAULT_AGY_QC_MODEL = os.environ.get("PS_STUDIO_AGY_QC_MODEL", "gemini-4-neon-low")
DEFAULT_GEMINI_MODEL = os.environ.get("PS_STUDIO_GEMINI_MODEL", "gemini-3.5-flash-lite")


# ---------------------------------------------------------------------------
# Native Windows Credential Manager (ctypes advapi32 — Zero Plaintext Keys)
# ---------------------------------------------------------------------------
class _CREDENTIALW(ctypes.Structure):
    _fields_ = [
        ("Flags", wt.DWORD),
        ("Type", wt.DWORD),
        ("TargetName", wt.LPWSTR),
        ("Comment", wt.LPWSTR),
        ("LastWritten", wt.FILETIME),
        ("CredentialBlobSize", wt.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
        ("Persist", wt.DWORD),
        ("AttributeCount", wt.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wt.LPWSTR),
        ("UserName", wt.LPWSTR),
    ]


class WinCredStore:
    """Secure read/write/delete against Windows Credential Manager."""

    @staticmethod
    def _advapi32() -> Any:
        adv = ctypes.windll.advapi32
        adv.CredReadW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.POINTER(ctypes.POINTER(_CREDENTIALW))]
        adv.CredReadW.restype = wt.BOOL
        adv.CredWriteW.argtypes = [ctypes.POINTER(_CREDENTIALW), wt.DWORD]
        adv.CredWriteW.restype = wt.BOOL
        adv.CredDeleteW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD]
        adv.CredDeleteW.restype = wt.BOOL
        adv.CredFree.argtypes = [ctypes.c_void_p]
        adv.CredFree.restype = None
        return adv

    @classmethod
    def get_secret(cls, target_name: str) -> Optional[str]:
        if os.name != "nt":
            return None
        adv = cls._advapi32()
        cred_ptr = ctypes.POINTER(_CREDENTIALW)()
        ok = adv.CredReadW(target_name, CRED_TYPE_GENERIC, 0, ctypes.byref(cred_ptr))
        if not ok:
            return None
        try:
            cred = cred_ptr.contents
            size = int(cred.CredentialBlobSize)
            if size <= 0 or not cred.CredentialBlob:
                return ""
            raw = ctypes.string_at(cred.CredentialBlob, size)
            try:
                return raw.decode("utf-16-le").rstrip("\x00")
            except UnicodeDecodeError:
                return raw.decode("utf-8", errors="ignore").rstrip("\x00")
        finally:
            adv.CredFree(cred_ptr)

    @classmethod
    def set_secret(cls, target_name: str, secret: str, username: str = "PhoToSop_AI_Studio") -> bool:
        if os.name != "nt":
            return False
        adv = cls._advapi32()
        blob = secret.encode("utf-16-le")
        buf = (ctypes.c_byte * len(blob))(*blob)
        cred = _CREDENTIALW()
        cred.Flags = 0
        cred.Type = CRED_TYPE_GENERIC
        cred.TargetName = target_name
        cred.Comment = "PhoToSop AI Studio credential"
        cred.CredentialBlobSize = len(blob)
        cred.CredentialBlob = ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte))
        cred.Persist = CRED_PERSIST_LOCAL_MACHINE
        cred.UserName = username
        return bool(adv.CredWriteW(ctypes.byref(cred), 0))

    @classmethod
    def delete_secret(cls, target_name: str) -> bool:
        if os.name != "nt":
            return False
        adv = cls._advapi32()
        return bool(adv.CredDeleteW(target_name, CRED_TYPE_GENERIC, 0))


# ---------------------------------------------------------------------------
# Context Diet Packet
# ---------------------------------------------------------------------------
def resize_image_for_context_diet(
    image_path: Path | str,
    max_dim: int = 1024,
    out_dir: Optional[Path] = None,
) -> Path:
    """Resize canvas preview to max 1024px JPEG to stay lean on multimodal tokens."""
    src = Path(image_path)
    img = Image.open(src).convert("RGB")
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    target_dir = out_dir or Path(tempfile.gettempdir()) / "ps_studio_ctx"
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"{src.stem}_1024.jpg"
    img.save(out_path, "JPEG", quality=85, optimize=True)
    return out_path


def _load_grid_font(size: int = 13) -> Any:
    """Load a crisp sans-serif font for 0.1..0.9 coordinate labels (with safe Pillow fallback)."""
    for font_path in (
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        try:
            if Path(font_path).exists():
                return ImageFont.truetype(font_path, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def overlay_coordinate_grid(
    image_path: Path | str,
    out_dir: Optional[Path] = None,
    divisions: int = 10,
    max_dim: int = 1024,
    tag: Optional[str] = None,
) -> Path:
    """Draw a semi-transparent 10×10 normalized coordinate grid (0.1..0.9) on a TEMP copy only.

    NEVER modifies the original image or any Photoshop document. The gridded scratch JPEG is
    written into `out_dir` (e.g. `autosave/`) so multimodal AI can read exact `[x, y, w, h]`
    ratios directly from reference & canvas previews.
    """
    src = Path(image_path)
    base = Image.open(src).convert("RGBA")
    if max(base.size) > max_dim:
        base.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    divs = max(2, int(divisions))
    font_size = max(11, min(15, int(round(min(w, h) * 0.016))))
    font = _load_grid_font(font_size)

    shadow_rgba = (0, 0, 0, 105)
    line_rgba = (0, 240, 255, 128)
    pill_rgba = (0, 0, 0, 175)
    text_rgba = (0, 245, 255, 240)

    for i in range(1, divs):
        ratio = i / float(divs)
        label = f"{ratio:.1f}"
        gx = int(round(w * ratio))
        gy = int(round(h * ratio))

        # Vertical grid line (shadow + translucent cyan)
        draw.line([(gx + 1, 0), (gx + 1, h)], fill=shadow_rgba, width=1)
        draw.line([(gx, 0), (gx, h)], fill=line_rgba, width=1)
        # Horizontal grid line
        draw.line([(0, gy + 1), (w, gy + 1)], fill=shadow_rgba, width=1)
        draw.line([(0, gy), (w, gy)], fill=line_rgba, width=1)

        # Top edge X label (`0.1` .. `0.9`)
        tb = draw.textbbox((0, 0), label, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        tx = max(2, min(w - tw - 6, gx - tw // 2))
        ty = 3
        draw.rectangle([tx - 2, ty - 1, tx + tw + 3, ty + th + 2], fill=pill_rgba)
        draw.text((tx, ty), label, fill=text_rgba, font=font)

        # Left edge Y label (`0.1` .. `0.9`)
        lx = 3
        ly = max(2, min(h - th - 6, gy - th // 2))
        draw.rectangle([lx - 2, ly - 1, lx + tw + 3, ly + th + 2], fill=pill_rgba)
        draw.text((lx, ly), label, fill=text_rgba, font=font)

    # Tiny origin marker `0.0` in top-left corner
    ob = draw.textbbox((0, 0), "0.0", font=font)
    ow, oh = ob[2] - ob[0], ob[3] - ob[1]
    draw.rectangle([1, 1, ow + 6, oh + 5], fill=pill_rgba)
    draw.text((3, 2), "0.0", fill=(255, 255, 255, 235), font=font)

    merged = Image.alpha_composite(base, overlay).convert("RGB")
    target_dir = Path(out_dir) if out_dir else (Path(tempfile.gettempdir()) / "ps_studio_ctx")
    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"_{tag}" if tag else ""
    out_path = target_dir / f"{src.stem}{suffix}_grid_1024.jpg"
    merged.save(out_path, "JPEG", quality=88, optimize=True)
    return out_path


_overlay_coordinate_grid = overlay_coordinate_grid


def compact_layer_tree(fingerprint: Optional[Dict[str, Any]], max_layers: int = 40) -> Dict[str, Any]:
    """Strip heavy fields from layer tree fingerprint for Context Diet."""
    if not fingerprint or not fingerprint.get("has_document"):
        return {"has_document": False, "layers": []}
    slim_layers = []
    for lyr in fingerprint.get("layers", [])[:max_layers]:
        entry: Dict[str, Any] = {
            "id": lyr.get("id"),
            "name": lyr.get("name"),
            "kind": lyr.get("kind"),
            "parent": lyr.get("parent_name"),
            "vis": lyr.get("visible"),
            "op": lyr.get("opacity"),
        }
        if lyr.get("grouped"):
            entry["clip"] = True
        if lyr.get("has_mask"):
            entry["mask"] = True
        if lyr.get("is_smart_object"):
            entry["so"] = True
        if lyr.get("text_content"):
            entry["text"] = lyr.get("text_content")
        if lyr.get("effects"):
            entry["fx"] = lyr.get("effects")
        entry["bounds"] = lyr.get("bounds")
        slim_layers.append(entry)
    return {
        "doc": fingerprint.get("doc_name"),
        "size": [fingerprint.get("width"), fingerprint.get("height")],
        "tool": fingerprint.get("current_tool"),
        "history_idx": fingerprint.get("active_history_index"),
        "layers": slim_layers,
    }


@dataclass
class ContextDietPacket:
    prompt: str
    canvas_preview_path: Optional[Path] = None
    attachment_paths: List[Path] = field(default_factory=list)
    layer_tree_slim: Dict[str, Any] = field(default_factory=dict)
    human_edit_diff: Optional[Dict[str, Any]] = None
    brand_context: str = ""
    project_summary_lines: List[str] = field(default_factory=list)
    conversation_history: List[Dict[str, Any]] = field(default_factory=list)
    locked_layer_context: Optional[Dict[str, Any]] = None
    reference_assets_context: str = ""
    skills_context: str = ""
    system_instruction: str = ""
    model_override: Optional[str] = None

    def render_prompt_text(self) -> str:
        parts: List[str] = []
        if self.system_instruction:
            parts.append(self.system_instruction.strip())
        if self.brand_context:
            parts.append(self.brand_context.strip())
        if self.project_summary_lines:
            parts.append("[PROJECT MEMORY (MAX 5 LINES)]\n" + "\n".join(self.project_summary_lines[:5]))
        if self.conversation_history:
            hist_lines: List[str] = []
            for item in self.conversation_history[-8:]:
                role = str(item.get("role", "user")).upper()
                content = str(item.get("content", "")).strip().replace("\n", " ")[:220]
                touched = item.get("layers_touched") or []
                if touched:
                    t_str = ", ".join(
                        f"id={t.get('id')} '{t.get('name')}' ({t.get('badge', t.get('status', ''))})"
                        for t in touched[:6]
                    )
                    hist_lines.append(f"- {role}: {content} | Layers: [{t_str}]")
                else:
                    hist_lines.append(f"- {role}: {content}")
            parts.append("[RECENT CONVERSATION HISTORY (LAST 6-8 TURNS)]\n" + "\n".join(hist_lines))
        if self.locked_layer_context:
            parts.append(
                "[LOCKED TARGET LAYER — MODIFY ONLY THIS LAYER ID, DO NOT TOUCH OTHER LAYERS OR CREATE DUPLICATE LAYERS]\n"
                + json.dumps(self.locked_layer_context, ensure_ascii=False)
            )
        if self.skills_context:
            parts.append("[RELEVANT PS 2024 SKILLS]\n" + self.skills_context.strip())
        if self.layer_tree_slim:
            parts.append("[CURRENT PS 2024 LAYER TREE]\n" + json.dumps(self.layer_tree_slim, ensure_ascii=False))
        if self.human_edit_diff and self.human_edit_diff.get("has_changes"):
            parts.append("[HUMAN EDIT DIFF — MUST RESPECT 100%]\n" + json.dumps(self.human_edit_diff, ensure_ascii=False))
        if self.attachment_paths:
            att_lines = [f"- {p}" for p in self.attachment_paths]
            parts.append("[ATTACHED ASSETS]\n" + "\n".join(att_lines))
        if self.reference_assets_context:
            parts.append("[REFERENCE ASSET FOLDERS (READ-ONLY)]\n" + self.reference_assets_context.strip())
        if self.canvas_preview_path:
            parts.append(f"[CURRENT CANVAS PREVIEW (1024px)]\n{self.canvas_preview_path}")
        parts.append("[USER PROMPT]\n" + self.prompt.strip())
        return "\n\n".join(parts)


@dataclass
class BrainResponse:
    ok: bool
    provider: str
    raw_text: str
    parsed_json: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    context_chars: int = 0
    model_used: Optional[str] = None


def _extract_json_object(text: str) -> Optional[Dict[str, Any]]:
    """Robustly extract the first JSON object from plain text or markdown ```json fences."""
    if not text:
        return None
    stripped = text.strip()
    try:
        obj = json.loads(stripped)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", stripped, flags=re.DOTALL)
    if fence_match:
        try:
            obj = json.loads(fence_match.group(1))
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(stripped[start : end + 1])
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    return None


# ---------------------------------------------------------------------------
# BrainProvider (agy_cli headless -> gemini_api fallback)
# ---------------------------------------------------------------------------
class BrainProvider:
    """Two-mode pluggable AI brain: `agy_cli` (headless) + `gemini_api` (fallback)."""

    def __init__(
        self,
        preferred_mode: str = "auto",
        agy_cli_path: Optional[str] = None,
        agy_model: Optional[str] = None,
        agy_qc_model: Optional[str] = None,
        gemini_model: Optional[str] = None,
        gemini_cred_target: str = DEFAULT_GEMINI_CRED_TARGET,
        timeout_sec: float = 120.0,
    ) -> None:
        self.preferred_mode = preferred_mode  # "auto" | "agy_cli" | "gemini_api"
        self.agy_cli_path = agy_cli_path or os.environ.get("AGY_CLI_PATH")
        self.agy_model = (agy_model or os.environ.get("PS_STUDIO_AGY_MODEL") or DEFAULT_AGY_MODEL).strip()
        self.agy_qc_model = (agy_qc_model or os.environ.get("PS_STUDIO_AGY_QC_MODEL") or DEFAULT_AGY_QC_MODEL).strip()
        self.gemini_model = gemini_model or os.environ.get("PS_STUDIO_GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
        self.gemini_cred_target = gemini_cred_target
        self.timeout_sec = timeout_sec
        self._cached_agy_version: Optional[str] = None

    # ------------------------------------------------------------------
    # Discovery & Status Probes
    # ------------------------------------------------------------------
    def resolve_agy_binary(self) -> Optional[str]:
        """Locate `agy` CLI executable on PATH, AGY_CLI_PATH, or official Windows install locations."""
        if self.agy_cli_path and Path(self.agy_cli_path).exists():
            return str(Path(self.agy_cli_path))
        found = shutil.which("agy")
        if found:
            return found
        local_app = Path(os.environ.get("LOCALAPPDATA", "")) if os.environ.get("LOCALAPPDATA") else (Path.home() / "AppData" / "Local")
        candidates = [
            # Official Windows installer path (irm https://antigravity.google/cli/install.ps1 | iex)
            local_app / "agy" / "bin" / "agy.exe",
            local_app / "agy" / "bin" / "agy.cmd",
            Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe",
            Path.home() / ".local" / "bin" / "agy.exe",
            Path.home() / ".gemini" / "antigravity" / "bin" / "agy.exe",
            Path.home() / ".gemini" / "antigravity" / "bin" / "agy.cmd",
            Path.home() / ".antigravity" / "bin" / "agy.exe",
            local_app / "Antigravity" / "bin" / "agy.exe",
            local_app / "Antigravity" / "bin" / "agy.cmd",
            local_app / "Programs" / "Antigravity" / "bin" / "agy.exe",
            local_app / "Programs" / "Antigravity" / "bin" / "agy.cmd",
            local_app / "Programs" / "Antigravity IDE" / "bin" / "agy.exe",
            local_app / "Programs" / "Antigravity IDE" / "bin" / "agy.cmd",
            Path(os.environ.get("APPDATA", "")) / "Antigravity" / "bin" / "agy.exe",
            Path(os.environ.get("APPDATA", "")) / "Antigravity" / "bin" / "agy.cmd",
            Path(os.environ.get("APPDATA", "")) / "npm" / "agy.cmd",
            Path(r"C:\Program Files\Antigravity\bin\agy.exe"),
        ]
        for cand in candidates:
            if cand.exists():
                return str(cand)
        return None

    def get_agy_version(self) -> Optional[str]:
        """Return installed `agy --version` string (cached after first lookup)."""
        if self._cached_agy_version is not None:
            return self._cached_agy_version or None
        agy_bin = self.resolve_agy_binary()
        if not agy_bin:
            return None
        try:
            proc = subprocess.run(
                [agy_bin, "--version"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            ver = (proc.stdout or "").strip().splitlines()[0] if proc.returncode == 0 and (proc.stdout or "").strip() else ""
            self._cached_agy_version = ver
            return ver or None
        except Exception:
            self._cached_agy_version = ""
            return None

    def resolve_gemini_api_key(self) -> Optional[str]:
        """Read Gemini API key securely from Windows Credential Manager (dual targets) or env."""
        targets = [self.gemini_cred_target] + [t for t in GEMINI_CRED_TARGETS if t != self.gemini_cred_target]
        for target in targets:
            secret = WinCredStore.get_secret(target)
            if secret and secret.strip():
                return secret.strip()
        for env_key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            val = os.environ.get(env_key, "").strip()
            if val:
                return val
        return None

    def probe_providers(self) -> Dict[str, Any]:
        agy_bin = self.resolve_agy_binary()
        has_gemini_key = bool(self.resolve_gemini_api_key())
        active = "none"
        if self.preferred_mode == "agy_cli" and agy_bin:
            active = "agy_cli"
        elif self.preferred_mode == "gemini_api" and has_gemini_key:
            active = "gemini_api"
        elif agy_bin:
            active = "agy_cli"
        elif has_gemini_key:
            active = "gemini_api"
        return {
            "preferred_mode": self.preferred_mode,
            "active_provider": active,
            "agy_cli_available": bool(agy_bin),
            "agy_cli_path": agy_bin,
            "agy_cli_version": self.get_agy_version() if agy_bin else None,
            "agy_model": self.agy_model,
            "agy_qc_model": self.agy_qc_model,
            "gemini_api_available": has_gemini_key,
            "gemini_model": self.gemini_model,
            "install_agy_hint": "irm https://antigravity.google/cli/install.ps1 | iex",
        }

    # ------------------------------------------------------------------
    # Provider 1: Antigravity CLI Headless (stream-json over stdin/stdout)
    # ------------------------------------------------------------------
    def _call_agy_cli(self, packet: ContextDietPacket, model_override: Optional[str] = None) -> BrainResponse:
        agy_bin = self.resolve_agy_binary()
        if not agy_bin:
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text="",
                error="agy CLI is not installed on PATH. Install with: irm https://antigravity.google/cli/install.ps1 | iex",
            )

        # Collect & prepare 1024px local images so agy CLI can inspect them via read_file
        media_paths: List[Path] = []
        if packet.canvas_preview_path and packet.canvas_preview_path.exists():
            media_paths.append(packet.canvas_preview_path)
        for att in packet.attachment_paths[:6]:
            if att.exists() and att.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
                media_paths.append(att)

        add_dirs: List[str] = []
        seen_dirs: set[str] = set()
        inspect_paths: List[str] = []
        for mp in media_paths:
            try:
                resized = resize_image_for_context_diet(mp, max_dim=1024)
                inspect_paths.append(str(resized))
                parent_s = str(resized.parent)
                if parent_s.lower() not in seen_dirs:
                    seen_dirs.add(parent_s.lower())
                    add_dirs.append(parent_s)
            except Exception:
                inspect_paths.append(str(mp))
                parent_s = str(mp.parent)
                if parent_s.lower() not in seen_dirs:
                    seen_dirs.add(parent_s.lower())
                    add_dirs.append(parent_s)

        prompt_text = packet.render_prompt_text()
        if inspect_paths:
            img_lines = "\n".join(f"- {p}" for p in inspect_paths)
            prompt_text = (
                prompt_text
                + "\n\n[HEADLESS MULTIMODAL INSPECTION — MANDATORY]\n"
                + "First call `read_file` on EVERY image file listed below to visually inspect the real canvas / before & after / attachments. "
                + "Do NOT modify any files or run shell commands. Then output ONLY the single valid JSON object matching the required schema (no extra commentary outside JSON):\n"
                + img_lines
            )
        else:
            prompt_text = (
                prompt_text
                + "\n\n[HEADLESS OUTPUT RULE]\n"
                + "Do NOT modify files or run shell commands. Return ONLY the single valid JSON object matching the required schema."
            )

        cmd: List[str] = [
            agy_bin,
            "--input-format", "stream-json",
            "--output-format", "stream-json",
            "--disable-slash-commands",
            "--print-timeout", f"{int(max(30, self.timeout_sec))}s",
        ]
        agy_model = (
            model_override
            or packet.model_override
            or self.agy_model
            or os.environ.get("PS_STUDIO_AGY_MODEL", "")
        ).strip()
        if agy_model:
            cmd.extend(["--model", agy_model])
        for d in add_dirs:
            cmd.extend(["--add-dir", d])

        stdin_payload = json.dumps(
            {"event": "user", "message": {"content": prompt_text}},
            ensure_ascii=False,
        ) + "\n"

        try:
            proc = subprocess.run(
                cmd,
                input=stdin_payload,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.timeout_sec + 15.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired:
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text="",
                error=f"agy CLI headless timed out after {self.timeout_sec}s",
                context_chars=len(prompt_text),
            )
        except Exception as exc:
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text="",
                error=f"Failed to launch agy CLI: {exc}",
                context_chars=len(prompt_text),
            )

        if proc.returncode != 0:
            err_msg = (proc.stderr or proc.stdout or f"exit={proc.returncode}").strip()
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text=proc.stdout,
                error=f"agy CLI error ({proc.returncode}): {err_msg[:400]}",
                context_chars=len(prompt_text),
            )

        # Parse official Antigravity CLI stream-json NDJSON events
        final_response: Optional[str] = None
        result_error: Optional[str] = None
        delta_chunks: List[str] = []
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if not isinstance(ev, dict):
                continue
            ev_type = ev.get("event")
            if ev_type == "result" and isinstance(ev.get("result"), dict):
                res_obj = ev["result"]
                if res_obj.get("error"):
                    result_error = str(res_obj["error"])
                if isinstance(res_obj.get("response"), str) and res_obj["response"].strip():
                    final_response = res_obj["response"].strip()
            elif ev_type == "step_update" and isinstance(ev.get("step_update"), dict):
                su = ev["step_update"]
                if su.get("step_type") == "agent_response" and isinstance(su.get("text_delta"), str):
                    delta_chunks.append(su["text_delta"])

        if result_error and not final_response:
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text=proc.stdout[:1000],
                error=f"agy CLI result error: {result_error[:400]}",
                context_chars=len(prompt_text),
            )

        combined = (final_response or "".join(delta_chunks).strip() or proc.stdout.strip())
        parsed = _extract_json_object(combined)
        if parsed is None:
            return BrainResponse(
                ok=False,
                provider="agy_cli",
                raw_text=combined[:1000],
                error="agy CLI did not return a valid JSON object",
                context_chars=len(prompt_text),
            )
        return BrainResponse(
            ok=True,
            provider="agy_cli",
            raw_text=combined,
            parsed_json=parsed,
            context_chars=len(prompt_text),
            model_used=agy_model or None,
        )

    # ------------------------------------------------------------------
    # Provider 2: Gemini REST API Fallback (Windows Credential Manager)
    # ------------------------------------------------------------------
    def _call_gemini_api(self, packet: ContextDietPacket) -> BrainResponse:
        api_key = self.resolve_gemini_api_key()
        if not api_key:
            return BrainResponse(
                ok=False,
                provider="gemini_api",
                raw_text="",
                error=f"No Gemini API key in Windows Credential Manager ({self.gemini_cred_target}) or GEMINI_API_KEY env.",
            )

        prompt_text = packet.render_prompt_text()
        parts: List[Dict[str, Any]] = [{"text": prompt_text}]

        # Attach 1024px canvas preview + up to 6 resized pasted/dropped input images
        media_paths: List[Path] = []
        if packet.canvas_preview_path and packet.canvas_preview_path.exists():
            media_paths.append(packet.canvas_preview_path)
        for att in packet.attachment_paths[:6]:
            if att.exists() and att.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
                media_paths.append(att)

        for mp in media_paths:
            try:
                resized = resize_image_for_context_diet(mp, max_dim=1024)
                b64 = base64.b64encode(resized.read_bytes()).decode("ascii")
                parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64}})
            except Exception:
                continue

        payload = {
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {
                "temperature": 0.25,
                "maxOutputTokens": 4096,
                "responseMimeType": "application/json",
            },
        }
        payload_bytes = json.dumps(payload).encode("utf-8")

        # Try configured Gemini model first (with 1 retry on transient 503/429),
        # then automatically fall back to stable Gemini Flash models on transient outage.
        model_chain: List[str] = []
        for m in (self.gemini_model, "gemini-2.5-flash", "gemini-2.5-flash-lite"):
            if m and m not in model_chain:
                model_chain.append(m)

        last_err = ""
        body: Optional[Dict[str, Any]] = None
        model_used = self.gemini_model

        for m_idx, model_name in enumerate(model_chain):
            attempts = 2 if m_idx == 0 else 1
            for attempt in range(attempts):
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{model_name}:generateContent?key={api_key}"
                )
                req = urllib.request.Request(
                    url,
                    data=payload_bytes,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                        body = json.loads(resp.read().decode("utf-8"))
                        model_used = model_name
                        break
                except urllib.error.HTTPError as exc:
                    err_body = exc.read().decode("utf-8", errors="ignore")[:400]
                    last_err = f"Gemini API ({model_name}) HTTP {exc.code}: {err_body}"
                    if exc.code in (429, 500, 503) and attempt + 1 < attempts:
                        time.sleep(1.5)
                        continue
                    if exc.code in (404, 429, 500, 503):
                        break  # Try next fallback Gemini model
                    return BrainResponse(
                        ok=False,
                        provider="gemini_api",
                        raw_text="",
                        error=last_err,
                        context_chars=len(prompt_text),
                    )
                except Exception as exc:
                    last_err = f"Gemini API ({model_name}) request error: {exc}"
                    if attempt + 1 < attempts:
                        time.sleep(1.0)
                        continue
                    break
            if body is not None:
                break

        if body is None:
            return BrainResponse(
                ok=False,
                provider="gemini_api",
                raw_text="",
                error=last_err or "Gemini API unavailable",
                context_chars=len(prompt_text),
            )

        text_out = ""
        try:
            cand = body["candidates"][0]
            text_out = "".join(p.get("text", "") for p in cand["content"]["parts"])
        except Exception:
            text_out = json.dumps(body, ensure_ascii=False)

        return BrainResponse(
            ok=True,
            provider="gemini_api",
            raw_text=text_out,
            parsed_json=_extract_json_object(text_out),
            context_chars=len(prompt_text),
            model_used=model_used,
        )

    # ------------------------------------------------------------------
    # Pass 2: Multimodal Visual Self-QC (Before vs After 1024px)
    # ------------------------------------------------------------------
    def generate_visual_qc(
        self,
        before_image_path: Optional[Path | str],
        after_image_path: Path | str,
        qc_prompt_text: str,
        reference_image_path: Optional[Path | str] = None,
        model_override: Optional[str] = None,
    ) -> BrainResponse:
        """Run Pass 2 visual Self-QC comparing Before, After, and optional Reference 1024px renders.

        Dual-tier speed routing: defaults to `self.agy_qc_model` (`gemini-4-neon-low`) for fast
        visual verification while planning/fixing continues on `self.agy_model` (`gemini-4-neon-medium`).
        """
        att_list: List[Path] = []
        if before_image_path and Path(before_image_path).exists():
            att_list.append(Path(before_image_path))
        if after_image_path and Path(after_image_path).exists():
            att_list.append(Path(after_image_path))
        if reference_image_path and Path(reference_image_path).exists():
            att_list.append(Path(reference_image_path))

        eff_qc_model = (model_override or self.agy_qc_model or DEFAULT_AGY_QC_MODEL).strip() or None
        qc_packet = ContextDietPacket(
            prompt=qc_prompt_text,
            canvas_preview_path=att_list[0] if len(att_list) >= 1 else None,
            attachment_paths=att_list[1:] if len(att_list) >= 2 else [],
            model_override=eff_qc_model,
        )
        return self.generate(qc_packet, model_override=eff_qc_model)

    # ------------------------------------------------------------------
    # Unified Call with Automatic Fallback
    # ------------------------------------------------------------------
    def generate(
        self,
        packet: ContextDietPacket,
        model_override: Optional[str] = None,
    ) -> BrainResponse:
        """Execute Context-Diet prompt via agy_cli headless first, falling back to gemini_api."""
        eff_override = (model_override or packet.model_override or "").strip() or None
        if self.preferred_mode == "gemini_api":
            return self._call_gemini_api(packet)
        if self.preferred_mode == "agy_cli":
            return self._call_agy_cli(packet, model_override=eff_override)

        # Auto mode: try agy_cli first, then gemini_api
        agy_res = self._call_agy_cli(packet, model_override=eff_override)
        if agy_res.ok:
            return agy_res

        gem_res = self._call_gemini_api(packet)
        if gem_res.ok:
            return gem_res

        return BrainResponse(
            ok=False,
            provider="none",
            raw_text="",
            error=f"agy_cli: {agy_res.error} | gemini_api: {gem_res.error}",
            context_chars=len(packet.render_prompt_text()),
        )
