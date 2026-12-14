"""Zero-Clutter Frameless PyWebView Overlay App V4.2 (Adobe Photoshop 2024 Local).

V4.2 Features:
- Default size `460 × 760px` docked right beside Photoshop's Layers panel, with `↔`
  expand toggle (`460px ↔ 660px`) and floating `✦ AI` restore pill.
- 64-bit Win32 Global Hotkey `Ctrl + ~` / `Ctrl + backtick` (`VK_OEM_3 = 0xC0`) to hide/show Overlay.
- Attach-to-Active-Document: if Photoshop 2024 already has a photo/PSD open, attaches
  directly without ever creating a blank 1080x1080 tab on top.
- Active-Layer Lock (`set_layer_lock`): reads active layer selected in Photoshop 2024
  and locks AI edits to that exact Layer ID when enabled, with 1-click toggle back to full canvas.
- Visual Self-QC Loop + QC Evidence Vault (`qc_audit/` + `open_qc_audit_folder`).
- Clipboard Paste (`save_pasted_image(base64_data, mime_type)`) saves `Ctrl+V` images
  into `projects/<Project>/inputs/paste_*.png` with persistent thumbnail support.
- Background thread execution (`send_prompt_async`) pushing real-time Live Progress
  Events (`__onProgress`, `__onPromptResult`) to WebView2 so UI never freezes.
- Anti-PyWebView-Recursion: all internal references use `_` prefix; all public API
  methods return pure JSON-serializable dicts.
"""

from __future__ import annotations

import argparse
import base64
import ctypes
import ctypes.wintypes as wt
import io
import json
import os
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from PIL import Image

from .brain_provider import BrainProvider
from .brand_manager import BrandManager
from .design_planner import DesignPlanner, PlannerTurnResult
from .project_workspace import CANVAS_PRESETS, DEFAULT_WORKSPACE_ROOT, PeriodicAutoSaver, ProjectWorkspace
from .ps2024_bridge import PS2024Bridge, _is_photoshop_running
from .ps_state_watcher import PSStateWatcher
from .tutorial_overlay import TutorialHighlightOverlay, get_photoshop_window_rect


UI_HTML_PATH = Path(__file__).resolve().parent / "ui" / "index.html"

# Win32 Hotkey constants (64-bit safe): Ctrl + ` (VK_OEM_3 = 0xC0)
MOD_CONTROL = 0x0002
MOD_NOREPEAT = 0x4000
VK_OEM_3 = 0xC0
WM_HOTKEY = 0x0312
HOTKEY_ID_TOGGLE = 0x5054

DEFAULT_WIN_WIDTH = 460
EXPANDED_WIN_WIDTH = 660
DEFAULT_WIN_HEIGHT = 760


def _image_file_to_data_url(path: Path | str, max_dim: int = 960) -> str:
    """Convert a local image into a compact JPEG data URL for WebView2 rendering."""
    p = Path(path)
    if not p.exists():
        return ""
    img = Image.open(p).convert("RGB")
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=86)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


class GlobalHotkeyListener:
    """64-bit Win32 Global Hotkey (Ctrl+backtick, VK_OEM_3) listener on a daemon thread."""

    def __init__(self, on_trigger: Callable[[], None], vk_code: int = VK_OEM_3) -> None:
        self._on_trigger = on_trigger
        self._vk_code = vk_code
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._thread_id: Optional[int] = None
        self._registered = False

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name="CtrlBacktickHotkey")
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread_id:
            try:
                ctypes.windll.user32.PostThreadMessageW(self._thread_id, 0x0012, 0, 0)  # WM_QUIT
            except Exception:
                pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)

    def _run(self) -> None:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        self._thread_id = int(kernel32.GetCurrentThreadId())

        ok = bool(user32.RegisterHotKey(None, HOTKEY_ID_TOGGLE, MOD_CONTROL | MOD_NOREPEAT, self._vk_code))
        self._registered = ok
        if not ok:
            return

        msg = wt.MSG()
        try:
            while not self._stop_event.is_set():
                ret = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                if ret <= 0:
                    break
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID_TOGGLE:
                    try:
                        self._on_trigger()
                    except Exception:
                        pass
        finally:
            try:
                user32.UnregisterHotKey(None, HOTKEY_ID_TOGGLE)
            except Exception:
                pass


class StudioOverlayAPI:
    """PyWebView JS-Bridge API V4.1 (`_`-prefixed internals prevent recursion)."""

    def __init__(
        self,
        workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT,
        bridge: Optional[PS2024Bridge] = None,
        auto_launch_ps: bool = True,
    ) -> None:
        self._workspace_root = Path(workspace_root)
        self._bridge = bridge or PS2024Bridge(auto_launch=auto_launch_ps)
        self._workspace = ProjectWorkspace(self._workspace_root)
        self._brand_mgr = BrandManager(self._workspace_root)
        self._brain = BrainProvider(preferred_mode="auto")
        self._planner = DesignPlanner(
            workspace_root=self._workspace_root,
            brain=self._brain,
        )
        self._tutorial = TutorialHighlightOverlay(
            workspace_root=self._workspace_root,
            bridge=self._bridge,
        )
        self._autosaver: Optional[PeriodicAutoSaver] = None
        self._active_project_dir: Optional[Path] = None
        self._window: Any = None
        self._pill: Any = None
        self._visible: bool = True
        self._expanded: bool = False
        self._layer_lock_enabled: bool = False
        self._pinned_layer_id: Optional[int] = None
        self._last_active_layer: Optional[Dict[str, Any]] = None
        self._staged_dir = Path(tempfile.mkdtemp(prefix="ps_studio_drops_"))
        self._lock = threading.RLock()

    def _attach_window(self, window: Any) -> None:
        self._window = window

    def _attach_pill(self, pill: Any) -> None:
        self._pill = pill

    def _sync_pill(self) -> None:
        """Show the small floating restore pill only while the main overlay is hidden."""
        pill = getattr(self, "_pill", None)
        if pill is None:
            return
        try:
            if self._visible:
                pill.hide()
            else:
                try:
                    _, ps_rect = get_photoshop_window_rect()
                    pill.move(max(16, ps_rect[2] - 310 - 104), max(44, ps_rect[1] + 52))
                except Exception:
                    pass
                pill.show()
        except Exception:
            pass

    def _eval_ui_event(self, fn_name: str, payload: Dict[str, Any]) -> None:
        if self._window is None:
            return
        try:
            js_arg = json.dumps(payload, ensure_ascii=False)
            self._window.evaluate_js(f"window.{fn_name} && window.{fn_name}({js_arg});")
        except Exception:
            pass

    def _restart_autosaver(self) -> None:
        if self._autosaver:
            self._autosaver.stop()
            self._autosaver = None
        if self._active_project_dir and (self._active_project_dir / "project_meta.json").exists():
            self._autosaver = PeriodicAutoSaver(
                self._workspace,
                self._active_project_dir,
                self._bridge,
                interval_sec=300.0,
                max_keep=10,
            )
            self._autosaver.start()

    def _shutdown_all(self) -> None:
        if self._autosaver:
            self._autosaver.stop()
        self._tutorial.shutdown()

    def _sync_attached_project(self, app_info: Dict[str, Any]) -> None:
        """Auto-attach to managed project if PS has its PSD open, or detach when switching to another tab."""
        if self._active_project_dir and not self._active_project_dir.exists():
            self._active_project_dir = None
        docs_count = int(app_info.get("documents_count", 0))
        if docs_count == 0:
            self._active_project_dir = None
            return
        act_path = app_info.get("active_path") or ""
        if act_path:
            found = self._workspace.find_project_for_document_path(act_path)
            if found:
                self._active_project_dir = found
            else:
                # Switched to an external ad-hoc document outside managed projects
                self._active_project_dir = None

    def _package_turn_result(self, res: PlannerTurnResult) -> Dict[str, Any]:
        # Handle project lifecycle updates from chat-driven project_action
        pe = res.project_event or {}
        if pe.get("action") in ("created", "opened") and pe.get("project_dir"):
            self._active_project_dir = Path(pe["project_dir"])
            self._restart_autosaver()
        elif pe.get("action") == "deleted":
            if self._active_project_dir and self._active_project_dir.name == pe.get("project_id"):
                self._active_project_dir = None
                self._restart_autosaver()

        # Trigger click-through Win32 Tutorial Highlight for `tutorial` and `hybrid` modes
        tutorial_state = self._tutorial.get_state()
        tutorial_win32 = None
        if res.mode in ("tutorial", "hybrid") and res.tutorial_steps:
            tutorial_state = self._tutorial.start_tutorial(res.tutorial_steps)
            tutorial_win32 = self._tutorial.get_win32_style_info()

        ba_payload = None
        if res.before_after_pair:
            ba_payload = {
                "before_label": res.before_after_pair.get("before_label", "Trước"),
                "after_label": res.before_after_pair.get("after_label", "Sau"),
                "before_png": res.before_after_pair.get("before_png", ""),
                "after_png": res.before_after_pair.get("after_png", ""),
                "before_data_url": _image_file_to_data_url(res.before_after_pair.get("before_png", "")),
                "after_data_url": _image_file_to_data_url(res.before_after_pair.get("after_png", "")),
            }

        snapshots: List[Dict[str, Any]] = []
        if self._active_project_dir and (self._active_project_dir / "project_meta.json").exists():
            snapshots = list(self._workspace.load_meta(self._active_project_dir).snapshots)

        return {
            "ok": res.ok,
            "mode": res.mode,
            "intent": res.mode,
            "reply_vi": res.reply_vi,
            "message_vi": res.reply_vi,
            "thinking_vi": res.thinking_vi,
            "active_brand": res.active_brand,
            "provider_used": res.provider_used,
            "human_diff_summary": res.human_diff_summary,
            "selected_skills": res.selected_skills,
            "snapshot_id": res.snapshot_id,
            "snapshots": snapshots,
            "layer_changes": res.layer_changes,
            "before_after": ba_payload,
            "tutorial": tutorial_state,
            "tutorial_win32": tutorial_win32,
            "project_event": res.project_event,
            "plan_json": res.plan_json,
            "execution_result": res.execution_result,
            "self_qc_verdict": res.self_qc_verdict,
            "self_qc_detail": res.self_qc_detail,
            "qc_audit": res.qc_audit,
            "history_turns_sent": res.history_turns_sent,
            "locked_layer_id": res.locked_layer_id,
            "locked_layer_name": res.locked_layer_name,
            "stage_results": res.stage_results,
            "deliverables": res.deliverables,
            "elapsed_sec": res.elapsed_sec,
            "error": res.error,
        }

    def _resolve_effective_locked_layer_id(self, explicit_layer_id: Optional[int] = None) -> Optional[int]:
        """Resolve which Layer ID should be locked for this prompt turn (if any)."""
        if explicit_layer_id is not None:
            try:
                return int(explicit_layer_id)
            except Exception:
                return None
        if not self._layer_lock_enabled:
            return None
        if self._pinned_layer_id is not None:
            return int(self._pinned_layer_id)
        try:
            if _is_photoshop_running():
                info = self._bridge.get_app_info()
                al = info.get("active_layer")
                if isinstance(al, dict) and al.get("id") is not None:
                    self._last_active_layer = al
                    return int(al["id"])
        except Exception:
            pass
        if isinstance(self._last_active_layer, dict) and self._last_active_layer.get("id") is not None:
            return int(self._last_active_layer["id"])
        return None

    # ------------------------------------------------------------------
    # Clean Public JS API Methods (Pure JSON-Serializable Dicts)
    # ------------------------------------------------------------------
    def get_status(self) -> Dict[str, Any]:
        ps_connected = False
        ps_version = ""
        active_doc = ""
        active_doc_size: List[int] = []
        active_layer: Optional[Dict[str, Any]] = None
        docs_count = 0
        info: Dict[str, Any] = {}
        try:
            if _is_photoshop_running():
                info = self._bridge.get_app_info()
                ps_connected = True
                ps_version = str(info.get("version", ""))
                active_doc = str(info.get("active_document", ""))
                docs_count = int(info.get("documents_count", 0))
                if isinstance(info.get("active_layer"), dict):
                    active_layer = info.get("active_layer")
                    self._last_active_layer = active_layer
                else:
                    self._last_active_layer = None
                self._sync_attached_project(info)
                for d in info.get("documents", []):
                    if d.get("name") == active_doc:
                        active_doc_size = [int(d.get("width", 0)), int(d.get("height", 0))]
                        break
        except Exception:
            ps_connected = False

        if not active_doc:
            self._layer_lock_enabled = False
            self._pinned_layer_id = None

        active_doc_key = DesignPlanner.resolve_doc_session_key(self._active_project_dir, info)

        proj_info = None
        snapshots: List[Dict[str, Any]] = []
        active_brand = None
        if self._active_project_dir and (self._active_project_dir / "project_meta.json").exists():
            meta = self._workspace.load_meta(self._active_project_dir)
            proj_info = {
                "project_dir": str(self._active_project_dir),
                "project_id": meta.project_id,
                "name": meta.name,
                "width": meta.width,
                "height": meta.height,
                "resolution": meta.resolution,
                "psd_file": meta.psd_file,
                "active_brand": meta.active_brand,
            }
            snapshots = list(meta.snapshots)
            active_brand = meta.active_brand

        probe = self._brain.probe_providers()
        return {
            "ok": True,
            "ps_connected": ps_connected,
            "ps_version": ps_version,
            "documents_count": docs_count,
            "active_document": active_doc,
            "active_doc_key": active_doc_key,
            "active_document_size": active_doc_size,
            "active_layer": active_layer,
            "layer_lock_enabled": self._layer_lock_enabled,
            "pinned_layer_id": self._pinned_layer_id,
            "project": proj_info,
            "active_brand": active_brand,
            "snapshots": snapshots,
            "brain": probe,
            "tutorial": self._tutorial.get_state(),
            "expanded": self._expanded,
            "presets": {k: {"width": v[0], "height": v[1], "dpi": v[2]} for k, v in CANVAS_PRESETS.items()},
        }

    def set_layer_lock(
        self,
        enabled: bool,
        layer_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Enable or disable Active-Layer Lock for targeted AI editing."""
        self._layer_lock_enabled = bool(enabled)
        if self._layer_lock_enabled:
            self._pinned_layer_id = int(layer_id) if layer_id is not None else None
        else:
            self._pinned_layer_id = None

        active_layer = self._last_active_layer
        try:
            if _is_photoshop_running():
                info = self._bridge.get_app_info()
                if isinstance(info.get("active_layer"), dict):
                    active_layer = info.get("active_layer")
                    self._last_active_layer = active_layer
        except Exception:
            pass

        resolved_id = self._resolve_effective_locked_layer_id()
        return {
            "ok": True,
            "layer_lock_enabled": self._layer_lock_enabled,
            "locked_layer_id": resolved_id,
            "active_layer": active_layer,
        }

    def new_chat(self) -> Dict[str, Any]:
        """Start a fresh chat session for the active document (resets AI memory; keeps PSD, Layers & Snapshots)."""
        with self._lock:
            info: Dict[str, Any] = {}
            try:
                if _is_photoshop_running():
                    info = self._bridge.get_app_info()
                    self._sync_attached_project(info)
            except Exception:
                pass
            doc_key = DesignPlanner.resolve_doc_session_key(self._active_project_dir, info)
            res = self._planner.reset_chat_session(self._active_project_dir, doc_key=doc_key)
            return {
                "ok": True,
                "doc_key": doc_key,
                "active_document": str(info.get("active_document", "")),
                "marker_written": bool(res.get("marker_written", False)),
                "message_vi": "Đã bắt đầu phiên chat mới.",
            }

    def open_qc_audit_folder(self, turn_id: Optional[str] = None) -> Dict[str, Any]:
        """Open the project's qc_audit/ (or _adhoc_qc_audit/ for external images) in Windows Explorer."""
        if self._active_project_dir and self._active_project_dir.exists():
            qc_dir = self._active_project_dir / "qc_audit"
        else:
            qc_dir = self._workspace_root / "projects" / "_adhoc_qc_audit"
        qc_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(qc_dir))
            return {"ok": True, "path": str(qc_dir), "turn_id": turn_id}
        except Exception as exc:
            return {"ok": False, "error": str(exc), "path": str(qc_dir)}

    def list_projects(self) -> Dict[str, Any]:
        return {"ok": True, "projects": self._workspace.list_projects()}

    def create_project(
        self,
        name: str,
        preset: Optional[str] = "square",
        width: Optional[int] = None,
        height: Optional[int] = None,
        resolution: Optional[float] = None,
    ) -> Dict[str, Any]:
        with self._lock:
            try:
                pdir, meta = self._workspace.create_project(
                    name=name or "New_Design",
                    preset=preset if (not width or not height) else None,
                    width=int(width) if width else None,
                    height=int(height) if height else None,
                    resolution=float(resolution) if resolution else None,
                    bridge=self._bridge,
                    active_brand=None,
                    init_standard_groups=True,
                )
                self._active_project_dir = pdir
                PSStateWatcher(pdir).record_ai_checkpoint(self._bridge, label="project_created")
                self._restart_autosaver()
                return {
                    "ok": True,
                    "message_vi": f"Đã tạo Project **{meta.name}** (`{meta.width}×{meta.height}px`) và mở `{meta.psd_file}` trên Photoshop 2024.",
                    "project": {
                        "project_dir": str(pdir),
                        "project_id": meta.project_id,
                        "name": meta.name,
                        "width": meta.width,
                        "height": meta.height,
                        "psd_file": meta.psd_file,
                        "active_brand": meta.active_brand,
                    },
                    "snapshots": list(meta.snapshots),
                }
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def open_project(self, project_dir: str) -> Dict[str, Any]:
        with self._lock:
            try:
                pdir, meta = self._workspace.open_project(project_dir, bridge=self._bridge)
                self._active_project_dir = pdir
                watcher = PSStateWatcher(pdir)
                if watcher.get_baseline() is None:
                    watcher.record_ai_checkpoint(self._bridge, label="project_opened")
                self._restart_autosaver()
                history = self._workspace.load_chat_history(pdir, limit=20)
                return {
                    "ok": True,
                    "message_vi": f"Đã mở Project **{meta.name}** (`{meta.psd_file}`) trên Photoshop 2024.",
                    "project": {
                        "project_dir": str(pdir),
                        "project_id": meta.project_id,
                        "name": meta.name,
                        "width": meta.width,
                        "height": meta.height,
                        "psd_file": meta.psd_file,
                        "active_brand": meta.active_brand,
                    },
                    "snapshots": list(meta.snapshots),
                    "chat_history": history,
                }
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def delete_project(self, project_dir: Optional[str] = None) -> Dict[str, Any]:
        with self._lock:
            target = Path(project_dir) if project_dir else self._active_project_dir
            if not target:
                return {"ok": False, "error": "Chưa chọn Project để xóa."}
            try:
                res = self._workspace.delete_project(target, bridge=self._bridge)
                if self._active_project_dir and self._active_project_dir.resolve() == target.resolve():
                    self._active_project_dir = None
                    self._restart_autosaver()
                return {"ok": True, "result": res, "message_vi": f"Đã xóa Project `{res['project_id']}`."}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def pick_image_files(self) -> Dict[str, Any]:
        if self._window is None:
            return {"ok": False, "files": [], "error": "Overlay window not attached"}
        try:
            import webview

            selected = self._window.create_file_dialog(
                webview.OPEN_DIALOG,
                allow_multiple=True,
                file_types=("Image Files (*.png;*.jpg;*.jpeg;*.webp;*.psd)", "All files (*.*)"),
            )
            paths = list(selected) if selected else []
            return {
                "ok": True,
                "files": [
                    {"path": str(p), "name": Path(p).name, "thumb_data_url": _image_file_to_data_url(p, max_dim=220)}
                    for p in paths
                ],
            }
        except Exception as exc:
            return {"ok": False, "files": [], "error": str(exc)}

    def upload_dropped_file(self, filename: str, data_base64: str) -> Dict[str, Any]:
        try:
            raw_b64 = data_base64.split(",", 1)[1] if "," in data_base64 else data_base64
            raw_bytes = base64.b64decode(raw_b64)
            safe_name = Path(filename).name
            dest_dir = (self._active_project_dir / "inputs") if self._active_project_dir else self._staged_dir
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / f"{int(time.time() * 1000)}_{safe_name}"
            dest.write_bytes(raw_bytes)
            return {
                "ok": True,
                "path": str(dest),
                "name": safe_name,
                "thumb_data_url": _image_file_to_data_url(dest, max_dim=220),
            }
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def save_pasted_image(self, base64_data: str, mime_type: str = "image/png") -> Dict[str, Any]:
        """Save clipboard Ctrl+V image into active project's inputs/ (or staging) as PNG."""
        try:
            saved_path = self._workspace.save_pasted_image(
                base64_data=base64_data,
                mime_type=mime_type,
                project_dir=self._active_project_dir,
                staging_dir=self._staged_dir,
            )
            return {
                "ok": True,
                "path": str(saved_path),
                "name": saved_path.name,
                "thumb_data_url": _image_file_to_data_url(saved_path, max_dim=240),
            }
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def send_prompt(
        self,
        prompt: str,
        attachments: Optional[List[str]] = None,
        locked_layer_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Synchronous real-AI prompt execution (Attach-to-Active-Document + Active-Layer Lock)."""
        text = (prompt or "").strip()
        if not text:
            return {"ok": False, "error": "Prompt trống."}

        def _on_progress(stage: str, msg: str, meta: Optional[Dict[str, Any]] = None) -> None:
            ev: Dict[str, Any] = {"stage": stage, "message": msg}
            if isinstance(meta, dict):
                ev.update(meta)
            self._eval_ui_event("__onProgress", ev)

        with self._lock:
            try:
                eff_locked_id = self._resolve_effective_locked_layer_id(locked_layer_id)
                res = self._planner.handle_prompt(
                    bridge=self._bridge,
                    project_dir=self._active_project_dir,
                    prompt=text,
                    attachments=attachments or [],
                    progress_cb=_on_progress,
                    locked_layer_id=eff_locked_id,
                )
                return self._package_turn_result(res)
            except Exception as exc:
                return {"ok": False, "mode": "error", "error": str(exc), "reply_vi": f"Lỗi hệ thống: {exc}"}

    def send_prompt_async(
        self,
        prompt: str,
        attachments: Optional[List[str]] = None,
        locked_layer_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Non-blocking background-thread execution pushing real-time Live Progress to WebView2."""
        text = (prompt or "").strip()
        if not text:
            return {"ok": False, "error": "Prompt trống."}
        job_id = uuid.uuid4().hex[:8]
        atts = list(attachments or [])

        def _worker() -> None:
            def _on_progress(stage: str, msg: str, meta: Optional[Dict[str, Any]] = None) -> None:
                ev: Dict[str, Any] = {"job_id": job_id, "stage": stage, "message": msg}
                if isinstance(meta, dict):
                    ev.update(meta)
                self._eval_ui_event("__onProgress", ev)

            with self._lock:
                try:
                    eff_locked_id = self._resolve_effective_locked_layer_id(locked_layer_id)
                    res = self._planner.handle_prompt(
                        bridge=self._bridge,
                        project_dir=self._active_project_dir,
                        prompt=text,
                        attachments=atts,
                        progress_cb=_on_progress,
                        locked_layer_id=eff_locked_id,
                    )
                    payload = self._package_turn_result(res)
                except Exception as exc:
                    payload = {"ok": False, "mode": "error", "error": str(exc), "reply_vi": f"Lỗi hệ thống: {exc}"}
            payload["job_id"] = job_id
            self._eval_ui_event("__onPromptResult", payload)

        threading.Thread(target=_worker, daemon=True, name=f"PromptJob-{job_id}").start()
        return {"ok": True, "job_id": job_id}

    def undo_last(self) -> Dict[str, Any]:
        with self._lock:
            try:
                res = self._bridge.undo(1)
                if self._active_project_dir and (self._active_project_dir / "project_meta.json").exists():
                    PSStateWatcher(self._active_project_dir).record_ai_checkpoint(self._bridge, label="ui_undo")
                return {
                    "ok": True,
                    "message_vi": f"Đã hoàn tác 1 bước về `{res.get('active_history_name')}`.",
                    "result": res,
                }
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def scan_live_sync(self) -> Dict[str, Any]:
        active_layer: Optional[Dict[str, Any]] = None
        active_document = ""
        info: Dict[str, Any] = {}
        try:
            if _is_photoshop_running():
                info = self._bridge.get_app_info()
                active_document = str(info.get("active_document", ""))
                if isinstance(info.get("active_layer"), dict):
                    active_layer = info.get("active_layer")
                    self._last_active_layer = active_layer
                else:
                    self._last_active_layer = None
                self._sync_attached_project(info)
        except Exception:
            pass

        if not active_document:
            self._layer_lock_enabled = False
            self._pinned_layer_id = None

        active_doc_key = DesignPlanner.resolve_doc_session_key(self._active_project_dir, info)

        if not self._active_project_dir or not (self._active_project_dir / "project_meta.json").exists():
            return {
                "ok": True,
                "has_changes": False,
                "summary_vi": "",
                "active_document": active_document,
                "active_doc_key": active_doc_key,
                "active_layer": active_layer,
                "layer_lock_enabled": self._layer_lock_enabled,
            }
        try:
            watcher = PSStateWatcher(self._active_project_dir)
            diff = watcher.scan_human_edits(self._bridge, update_baseline=False)
            return {
                "ok": True,
                "has_changes": diff.has_changes,
                "ctrl_z_detected": diff.ctrl_z_detected,
                "summary_vi": diff.summary_vi if diff.has_changes else "",
                "active_document": active_document,
                "active_doc_key": active_doc_key,
                "active_layer": active_layer,
                "layer_lock_enabled": self._layer_lock_enabled,
            }
        except Exception as exc:
            return {
                "ok": False,
                "has_changes": False,
                "active_document": active_document,
                "active_doc_key": active_doc_key,
                "active_layer": active_layer,
                "layer_lock_enabled": self._layer_lock_enabled,
                "error": str(exc),
            }

    def restore_snapshot(self, snapshot_id: str) -> Dict[str, Any]:
        if not self._active_project_dir:
            return {"ok": False, "error": "Chưa mở Project nào."}
        with self._lock:
            try:
                restored = self._workspace.restore_snapshot(self._active_project_dir, self._bridge, snapshot_id)
                PSStateWatcher(self._active_project_dir).record_ai_checkpoint(self._bridge, label=f"restore_{snapshot_id}")
                meta = self._workspace.load_meta(self._active_project_dir)
                return {
                    "ok": True,
                    "message_vi": f"Đã khôi phục mốc **{snapshot_id}** về `{restored.name}`.",
                    "snapshots": list(meta.snapshots),
                }
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    def export_final(self, fmt: str = "png") -> Dict[str, Any]:
        if not self._active_project_dir:
            return {"ok": False, "error": "Chưa mở Project nào."}
        with self._lock:
            try:
                out = self._workspace.export_final(self._active_project_dir, self._bridge, fmt=fmt)
                return {"ok": True, "exported_path": str(out), "message_vi": f"Đã xuất thành phẩm: `{out.name}`"}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}

    # ------------------------------------------------------------------
    # Tutorial Highlight Controls
    # ------------------------------------------------------------------
    def tutorial_ai_do_step(self) -> Dict[str, Any]:
        brand = (
            self._brand_mgr.get_project_active_brand(self._active_project_dir)
            if (self._active_project_dir and (self._active_project_dir / "project_meta.json").exists())
            else None
        )
        res = self._tutorial.do_current_step_with_ai(bridge=self._bridge, brand=brand)
        if self._active_project_dir and (self._active_project_dir / "project_meta.json").exists():
            try:
                PSStateWatcher(self._active_project_dir).record_ai_checkpoint(self._bridge, label="tutorial_ai_assist")
            except Exception:
                pass
        return res

    def tutorial_next_step(self) -> Dict[str, Any]:
        return {"ok": True, "tutorial": self._tutorial.next_step()}

    def tutorial_close(self) -> Dict[str, Any]:
        return {"ok": True, "tutorial": self._tutorial.stop_tutorial()}

    def get_tutorial_win32_info(self) -> Dict[str, Any]:
        return self._tutorial.get_win32_style_info()

    # ------------------------------------------------------------------
    # Window Sizing (460 <-> 660) & Visibility
    # ------------------------------------------------------------------
    def toggle_expand_width(self) -> Dict[str, Any]:
        self._expanded = not self._expanded
        new_w = EXPANDED_WIN_WIDTH if self._expanded else DEFAULT_WIN_WIDTH
        if self._window is not None:
            try:
                _, ps_rect = get_photoshop_window_rect()
                new_x = max(16, ps_rect[2] - 310 - new_w - 16)
                self._window.resize(new_w, DEFAULT_WIN_HEIGHT)
                self._window.move(new_x, max(44, ps_rect[1] + 44))
            except Exception:
                pass
        return {"ok": True, "expanded": self._expanded, "width": new_w}

    def toggle_window(self) -> Dict[str, Any]:
        if self._window is None:
            return {"ok": False}
        if self._visible:
            self._window.hide()
            self._visible = False
        else:
            self._window.show()
            self._visible = True
        self._sync_pill()
        return {"ok": True, "visible": self._visible}

    def minimize_window(self) -> Dict[str, Any]:
        if self._window is not None:
            self._window.hide()
            self._visible = False
            self._sync_pill()
        return {"ok": True, "visible": False}

    def close_app(self) -> Dict[str, Any]:
        # The x button only hides the panel (never kills it) so it can always be reopened
        # via the floating AI pill or Ctrl+`. The overlay fully exits only when Photoshop closes.
        return self.minimize_window()

    def _force_exit_app(self) -> None:
        """Internal clean shutdown called only when Photoshop 2024 closes."""
        self._shutdown_all()
        for win in (getattr(self, "_pill", None), self._window):
            if win is not None:
                try:
                    win.destroy()
                except Exception:
                    pass


def launch_studio_overlay(
    show_on_start: bool = True,
    exit_with_ps: bool = False,
    auto_launch_ps: bool = True,
) -> None:
    """Launch Adobe Photoshop 2024 (if requested) + V4.1 Overlay (460×760) + Ctrl+`."""
    import webview

    api = StudioOverlayAPI(
        workspace_root=DEFAULT_WORKSPACE_ROOT,
        auto_launch_ps=auto_launch_ps,
    )

    if auto_launch_ps:
        try:
            api._bridge.connect()
        except Exception:
            pass

    _, ps_rect = get_photoshop_window_rect()
    win_w, win_h = DEFAULT_WIN_WIDTH, DEFAULT_WIN_HEIGHT
    # Dock neatly next to Photoshop's right Layers panel (~310px wide), never covering center canvas
    pos_x = max(16, ps_rect[2] - 310 - win_w - 16)
    pos_y = max(44, ps_rect[1] + 44)

    window = webview.create_window(
        title="Phó Tố Sốp AI Studio",
        url=UI_HTML_PATH.as_uri(),
        js_api=api,
        width=win_w,
        height=win_h,
        x=pos_x,
        y=pos_y,
        frameless=True,
        on_top=True,
        easy_drag=False,
        hidden=not show_on_start,
        background_color="#0F141D",
    )
    api._attach_window(window)
    api._visible = bool(show_on_start)

    pill_html = (
        "<html><body style='margin:0;background:#0f141d;overflow:hidden;font-family:Segoe UI,sans-serif'>"
        "<div onclick='pywebview.api.toggle_window()' style='height:100vh;display:flex;align-items:center;"
        "justify-content:center;cursor:pointer;color:#00ff76;font-weight:800;font-size:14px;"
        "border:1.5px solid #00ff76;border-radius:14px;box-sizing:border-box;user-select:none'>"
        "\u2726 AI</div></body></html>"
    )
    pill = webview.create_window(
        title="AI Pill",
        html=pill_html,
        js_api=api,
        width=88,
        height=40,
        x=max(16, ps_rect[2] - 310 - 104),
        y=max(44, ps_rect[1] + 52),
        frameless=True,
        on_top=True,
        easy_drag=False,
        hidden=bool(show_on_start),
        background_color="#0F141D",
    )
    api._attach_pill(pill)

    hotkey = GlobalHotkeyListener(on_trigger=api.toggle_window, vk_code=VK_OEM_3)
    hotkey.start()

    ps_watcher_stop = threading.Event()
    if exit_with_ps:
        def _watch_ps_exit() -> None:
            time.sleep(5.0)
            while not ps_watcher_stop.is_set():
                if not _is_photoshop_running():
                    api._force_exit_app()
                    break
                time.sleep(1.5)

        threading.Thread(target=_watch_ps_exit, daemon=True, name="PSExitWatcher").start()

    try:
        webview.start(debug=False)
    finally:
        ps_watcher_stop.set()
        hotkey.stop()
        api._shutdown_all()


def main() -> None:
    parser = argparse.ArgumentParser(description="Phó Tố Sốp AI Studio V4.1 Overlay (PS 2024)")
    parser.add_argument("--hidden", action="store_true", help="Start hidden until Ctrl+` is pressed")
    parser.add_argument("--exit-with-ps", action="store_true", help="Exit cleanly when Photoshop 2024 closes")
    parser.add_argument("--no-launch-ps", action="store_true", help="Do not auto-launch Photoshop 2024")
    args = parser.parse_args()

    launch_studio_overlay(
        show_on_start=not args.hidden,
        exit_with_ps=args.exit_with_ps,
        auto_launch_ps=not args.no_launch_ps,
    )


if __name__ == "__main__":
    main()
