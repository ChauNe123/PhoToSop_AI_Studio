"""Win32 Click-Through Interactive Tutorial Highlight Overlay for Adobe Photoshop 2024.

Renders a neon `#00FF76` highlight box + floating shortcut badge directly over
the target Photoshop 2024 UI region (Toolbar tool slot / Layers / Properties /
Canvas) using a native Win32 layered window with:
    WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST | WS_EX_NOACTIVATE

100% mouse clicks pass straight through into Photoshop 2024 without stealing focus.
Pressing `Esc` immediately hides the highlight, and an optional background COM
Auto-Check loop automatically ticks off steps (`✓`) when the user selects the
required tool or creates the target layer.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import win32api
import win32con
import win32gui

from .brand_manager import BrandProfile
from .knowledge_router import KnowledgeRouter
from .project_workspace import DEFAULT_WORKSPACE_ROOT
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS


# Transparent chroma-key color (never used in visible neon/dark UI elements)
_CHROMA_KEY_RGB = win32api.RGB(1, 2, 3)
_NEON_GREEN_RGB = win32api.RGB(0, 255, 118)
_NEON_OUTER_RGB = win32api.RGB(0, 180, 90)
_BADGE_BG_RGB = win32api.RGB(14, 18, 26)
_TEXT_WHITE_RGB = win32api.RGB(244, 248, 252)
_TEXT_MUTED_RGB = win32api.RGB(172, 184, 198)

_REQUIRED_EXSTYLE = (
    win32con.WS_EX_LAYERED
    | win32con.WS_EX_TRANSPARENT
    | win32con.WS_EX_TOPMOST
    | win32con.WS_EX_NOACTIVATE
    | win32con.WS_EX_TOOLWINDOW
)

_WND_CLASS_NAME = "PhoToSopAIStudioTutorialOverlay"
_CLASS_REGISTERED = False
_CLASS_LOCK = threading.Lock()


def get_photoshop_window_rect() -> Tuple[Optional[int], Tuple[int, int, int, int]]:
    """Return `(ps_hwnd, (left, top, right, bottom))` for the live Photoshop 2024 window."""
    hwnd = ctypes.windll.user32.FindWindowW("Photoshop", None)
    if hwnd:
        rect = wt.RECT()
        if ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            w = rect.right - rect.left
            h = rect.bottom - rect.top
            if w > 200 and h > 200:
                return int(hwnd), (int(rect.left), int(rect.top), int(rect.right), int(rect.bottom))
    # Clean fallback to primary screen work area if PS is minimized
    sw = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
    sh = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)
    return None, (0, 0, int(sw), int(sh))


def compute_highlight_rect(
    ps_rect: Tuple[int, int, int, int],
    step: Dict[str, Any],
    ui_map: Dict[str, Any],
) -> Tuple[int, int, int, int]:
    """Compute local `(x0, y0, x1, y1)` highlight coordinates inside `ps_rect`."""
    ps_w = max(400, ps_rect[2] - ps_rect[0])
    ps_h = max(300, ps_rect[3] - ps_rect[1])

    region_key = str(step.get("ui_region") or "toolbar_left")
    regions = ui_map.get("ui_regions", {})
    reg = regions.get(region_key) or {
        "x_pct": 0.0,
        "y_pct": 0.08,
        "w_pct": 0.036,
        "h_pct": 0.80,
    }

    rx0 = int(ps_w * float(reg.get("x_pct", 0.0)))
    ry0 = int(ps_h * float(reg.get("y_pct", 0.08)))
    rw = max(40, int(ps_w * float(reg.get("w_pct", 0.04))))
    rh = max(40, int(ps_h * float(reg.get("h_pct", 0.50))))

    # If targeting a specific tool on Photoshop's left toolbar, pinpoint its slot!
    tool_id = str(step.get("tool_id") or "")
    if region_key == "toolbar_left" and tool_id:
        for t in ui_map.get("tools", []):
            if t.get("tool_id") == tool_id and t.get("slot"):
                slot = max(1, min(22, int(t["slot"])))
                slot_h = max(28, min(38, int(rh / 22)))
                sy0 = ry0 + (slot - 1) * slot_h
                return (max(2, rx0 + 2), sy0, max(46, rx0 + rw + 6), sy0 + slot_h + 6)

    return (rx0 + 4, ry0 + 4, min(ps_w - 4, rx0 + rw - 4), min(ps_h - 4, ry0 + rh - 4))


class TutorialHighlightOverlay:
    """Thread-safe Win32 click-through Neon Highlight & COM Auto-Check controller."""

    def __init__(
        self,
        workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT,
        bridge: Optional[PS2024Bridge] = None,
        on_state_change: Optional[Callable[[Dict[str, Any]], None]] = None,
    ) -> None:
        self.workspace_root = Path(workspace_root)
        self._bridge = bridge
        self._knowledge = KnowledgeRouter(self.workspace_root)
        self._ui_map = self._knowledge.load_shortcuts_ui_map()
        self._on_state_change = on_state_change

        self._lock = threading.RLock()
        self._steps: List[Dict[str, Any]] = []
        self._current_index: int = 0
        self._completed_indices: set[int] = set()
        self._active: bool = False
        self._baseline_layer_count: int = 0

        self._hwnd: Optional[int] = None
        self._ps_rect: Tuple[int, int, int, int] = (0, 0, 1280, 800)
        self._highlight_rect: Tuple[int, int, int, int] = (8, 80, 56, 120)

        self._stop_event = threading.Event()
        self._ui_ready = threading.Event()
        self._ui_thread: Optional[threading.Thread] = None
        self._poll_thread: Optional[threading.Thread] = None

    # ------------------------------------------------------------------
    # Public Lifecycle & Step Control
    # ------------------------------------------------------------------
    @staticmethod
    def normalize_steps(steps: Any) -> List[Dict[str, Any]]:
        """Normalize tutorial steps whether AI returns a list of strings or dicts."""
        if not steps:
            return []
        if isinstance(steps, (str, dict)):
            raw_list = [steps]
        else:
            raw_list = list(steps)

        normalized: List[Dict[str, Any]] = []
        for idx, item in enumerate(raw_list, start=1):
            if isinstance(item, dict):
                entry = dict(item)
                entry.setdefault("step", idx)
                entry.setdefault("title", f"Bước {idx}")
                entry.setdefault("instruction", str(entry.get("description") or entry.get("text") or ""))
                entry.setdefault("shortcut", "")
                entry.setdefault("ui_region", "toolbar_left")
                normalized.append(entry)
            elif item is not None:
                text = str(item).strip()
                if not text:
                    continue
                normalized.append(
                    {
                        "step": idx,
                        "title": f"Bước {idx}",
                        "instruction": text,
                        "shortcut": "",
                        "ui_region": "toolbar_left",
                    }
                )
        return normalized

    def start_tutorial(self, steps: List[Any]) -> Dict[str, Any]:
        """Display the click-through highlight overlay for a 3–5 step tutorial."""
        norm_steps = self.normalize_steps(steps)
        if not norm_steps:
            return self.get_state()

        with self._lock:
            self._steps = norm_steps
            self._current_index = 0
            self._completed_indices = set()
            self._active = True
            self._baseline_layer_count = self._safe_read_layer_count()

        self._ensure_window_thread()
        self._refresh_geometry_and_repaint()
        self._start_poll_thread()
        self._notify()
        return self.get_state()

    def stop_tutorial(self) -> Dict[str, Any]:
        """Hide the click-through highlight overlay cleanly."""
        with self._lock:
            self._active = False
        if self._hwnd and win32gui.IsWindow(self._hwnd):
            try:
                win32gui.ShowWindow(self._hwnd, win32con.SW_HIDE)
            except Exception:
                pass
        self._notify()
        return self.get_state()

    def shutdown(self) -> None:
        """Destroy the Win32 overlay window and terminate background threads."""
        self.stop_tutorial()
        self._stop_event.set()
        if self._hwnd and win32gui.IsWindow(self._hwnd):
            try:
                win32gui.PostMessage(self._hwnd, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass
        if self._ui_thread and self._ui_thread.is_alive():
            self._ui_thread.join(timeout=2.0)

    def next_step(self) -> Dict[str, Any]:
        with self._lock:
            if not self._steps:
                return self.get_state()
            self._completed_indices.add(self._current_index)
            if self._current_index + 1 < len(self._steps):
                self._current_index += 1
                self._baseline_layer_count = self._safe_read_layer_count()
            else:
                self._active = False
        if self._active:
            self._refresh_geometry_and_repaint()
        else:
            self.stop_tutorial()
        self._notify()
        return self.get_state()

    def do_current_step_with_ai(
        self,
        bridge: Optional[PS2024Bridge] = None,
        brand: Optional[BrandProfile] = None,
    ) -> Dict[str, Any]:
        """Execute the current tutorial step automatically in PS 2024 via COM (`✦ AI làm giúp`)."""
        br = bridge or self._bridge
        with self._lock:
            if not self._steps or self._current_index >= len(self._steps):
                return {"ok": False, "message_vi": "Không có bước hướng dẫn nào đang mở."}
            step = dict(self._steps[self._current_index])

        accent_hex = "#00FF76"
        if brand and brand.color_palette:
            accent_hex = brand.color_palette.get("accent_primary") or brand.color_palette.get("accent") or accent_hex

        text_blob = f"{step.get('title', '')} {step.get('instruction', '')}".lower()
        executed_msg = f"Đã hoàn thành bước {step.get('step_index', self._current_index + 1)}."

        if br is not None:
            if any(k in text_blob for k in ("bóng", "shadow")):
                br.execute_batch(
                    "AI Tutorial Assist: Shadow Layer",
                    [
                        {"op": "ensure_standard_groups"},
                        {
                            "op": "solid_color",
                            "hex_color": "#000000",
                            "name": "Shadow_Tutorial_Assist",
                            "group_name": STANDARD_GROUPS[1],
                            "opacity": 35.0,
                            "blend_mode": "multiply",
                        },
                    ],
                )
                executed_msg = "AI đã dựng sẵn tầng bóng đổ trong Group [02] SHADOWS (Multiply 35%)."
            elif any(k in text_blob for k in ("curves", "tương phản", "sáng")):
                br.execute_batch(
                    "AI Tutorial Assist: Curves",
                    [
                        {"op": "ensure_standard_groups"},
                        {
                            "op": "curves",
                            "name": "Curves_Tutorial_Assist",
                            "points": [[0, 0], [128, 140], [255, 255]],
                            "group_name": STANDARD_GROUPS[5],
                        },
                    ],
                )
                executed_msg = "AI đã tạo sẵn Curves Adjustment Layer trong Group [06]."
            else:
                br.execute_batch(
                    "AI Tutorial Assist: Rim Light",
                    [
                        {"op": "ensure_standard_groups"},
                        {
                            "op": "solid_color",
                            "hex_color": accent_hex,
                            "name": "RimLight_Tutorial_Assist",
                            "group_name": STANDARD_GROUPS[3],
                            "opacity": 22.0,
                            "blend_mode": "screen",
                        },
                    ],
                )
                executed_msg = f"AI đã thêm lớp Rim Light màu {accent_hex} trong Group [04]."

        state = self.next_step()
        return {"ok": True, "message_vi": executed_msg, "tutorial_state": state}

    def get_state(self) -> Dict[str, Any]:
        with self._lock:
            curr = (
                self._steps[self._current_index]
                if (self._steps and 0 <= self._current_index < len(self._steps))
                else None
            )
            return {
                "active": self._active,
                "current_index": self._current_index,
                "total_steps": len(self._steps),
                "completed_indices": sorted(self._completed_indices),
                "current_step": curr,
                "steps": list(self._steps),
            }

    def get_win32_style_info(self) -> Dict[str, Any]:
        """Inspect live Win32 HWND extended styles for click-through verification."""
        hwnd = self._hwnd
        if not hwnd or not win32gui.IsWindow(hwnd):
            return {
                "hwnd": None,
                "ex_style": 0,
                "is_layered": False,
                "is_transparent": False,
                "is_topmost": False,
                "is_noactivate": False,
                "is_visible": False,
                "ps_rect": list(self._ps_rect),
                "highlight_rect": list(self._highlight_rect),
            }
        # 64-bit safe GetWindowLongPtrW
        get_wlp = getattr(ctypes.windll.user32, "GetWindowLongPtrW", ctypes.windll.user32.GetWindowLongW)
        get_wlp.argtypes = [wt.HWND, ctypes.c_int]
        get_wlp.restype = ctypes.c_ssize_t
        ex_style = int(get_wlp(hwnd, win32con.GWL_EXSTYLE))
        return {
            "hwnd": int(hwnd),
            "ex_style": ex_style,
            "is_layered": bool(ex_style & win32con.WS_EX_LAYERED),
            "is_transparent": bool(ex_style & win32con.WS_EX_TRANSPARENT),
            "is_topmost": bool(ex_style & win32con.WS_EX_TOPMOST),
            "is_noactivate": bool(ex_style & win32con.WS_EX_NOACTIVATE),
            "is_visible": bool(win32gui.IsWindowVisible(hwnd)),
            "ps_rect": list(self._ps_rect),
            "highlight_rect": list(self._highlight_rect),
        }

    # ------------------------------------------------------------------
    # Win32 Layered Window Thread & GDI Painting
    # ------------------------------------------------------------------
    def _ensure_window_thread(self) -> None:
        if self._ui_thread and self._ui_thread.is_alive() and self._hwnd:
            return
        self._stop_event.clear()
        self._ui_ready.clear()
        self._ui_thread = threading.Thread(
            target=self._run_win32_loop, daemon=True, name="TutorialOverlayWin32"
        )
        self._ui_thread.start()
        self._ui_ready.wait(timeout=3.0)

    def _run_win32_loop(self) -> None:
        global _CLASS_REGISTERED
        hinst = win32api.GetModuleHandle(None)

        with _CLASS_LOCK:
            if not _CLASS_REGISTERED:
                wc = win32gui.WNDCLASS()
                wc.lpfnWndProc = self._wnd_proc
                wc.lpszClassName = _WND_CLASS_NAME
                wc.hInstance = hinst
                wc.hCursor = win32gui.LoadCursor(0, win32con.IDC_ARROW)
                try:
                    win32gui.RegisterClass(wc)
                except Exception:
                    pass
                _CLASS_REGISTERED = True

        _, ps_rect = get_photoshop_window_rect()
        self._ps_rect = ps_rect
        w = max(400, ps_rect[2] - ps_rect[0])
        h = max(300, ps_rect[3] - ps_rect[1])

        hwnd = win32gui.CreateWindowEx(
            _REQUIRED_EXSTYLE,
            _WND_CLASS_NAME,
            "PhoToSop AI Studio Tutorial Highlight",
            win32con.WS_POPUP,
            ps_rect[0],
            ps_rect[1],
            w,
            h,
            0,
            0,
            hinst,
            None,
        )
        win32gui.SetLayeredWindowAttributes(hwnd, _CHROMA_KEY_RGB, 0, win32con.LWA_COLORKEY)
        self._hwnd = hwnd
        self._ui_ready.set()

        win32gui.PumpMessages()

    def _wnd_proc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if msg == win32con.WM_PAINT:
            self._paint(hwnd)
            return 0
        if msg == win32con.WM_ERASEBKGND:
            return 1
        if msg == win32con.WM_CLOSE:
            win32gui.DestroyWindow(hwnd)
            return 0
        if msg == win32con.WM_DESTROY:
            self._hwnd = None
            win32gui.PostQuitMessage(0)
            return 0
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def _paint(self, hwnd: int) -> None:
        hdc, paint_struct = win32gui.BeginPaint(hwnd)
        try:
            left, top, right, bottom = win32gui.GetClientRect(hwnd)
            w, h = right - left, bottom - top

            # 1. Fill entire canvas with transparent chroma-key color
            bg_brush = win32gui.CreateSolidBrush(_CHROMA_KEY_RGB)
            win32gui.FillRect(hdc, (0, 0, w, h), bg_brush)
            win32gui.DeleteObject(bg_brush)

            with self._lock:
                if not self._active or not self._steps or self._current_index >= len(self._steps):
                    return
                step = dict(self._steps[self._current_index])
                step_num = self._current_index + 1
                total = len(self._steps)
                hx0, hy0, hx1, hy1 = self._highlight_rect

            # 2. Draw outer soft glow border & inner crisp Neon #00FF76 highlight box
            null_brush = win32gui.GetStockObject(win32con.NULL_BRUSH)
            old_brush = win32gui.SelectObject(hdc, null_brush)

            pen_outer = win32gui.CreatePen(win32con.PS_SOLID, 6, _NEON_OUTER_RGB)
            old_pen = win32gui.SelectObject(hdc, pen_outer)
            win32gui.RoundRect(hdc, max(2, hx0 - 3), max(2, hy0 - 3), min(w - 2, hx1 + 3), min(h - 2, hy1 + 3), 14, 14)

            pen_inner = win32gui.CreatePen(win32con.PS_SOLID, 3, _NEON_GREEN_RGB)
            win32gui.SelectObject(hdc, pen_inner)
            win32gui.RoundRect(hdc, hx0, hy0, hx1, hy1, 10, 10)

            # 3. Floating Shortcut & Step Instruction Badge beside the Highlight Box
            badge_w, badge_h = 340, 118
            if hx1 + 16 + badge_w < w:
                bx0 = hx1 + 16
            else:
                bx0 = max(12, hx0 - badge_w - 16)
            by0 = max(16, min(h - badge_h - 16, hy0))
            bx1, by1 = bx0 + badge_w, by0 + badge_h

            badge_brush = win32gui.CreateSolidBrush(_BADGE_BG_RGB)
            win32gui.SelectObject(hdc, badge_brush)
            pen_badge = win32gui.CreatePen(win32con.PS_SOLID, 2, _NEON_GREEN_RGB)
            win32gui.SelectObject(hdc, pen_badge)
            win32gui.RoundRect(hdc, bx0, by0, bx1, by1, 14, 14)

            win32gui.SetBkMode(hdc, win32con.TRANSPARENT)

            # Fonts
            lf_title = win32gui.LOGFONT()
            lf_title.lfFaceName = "Segoe UI"
            lf_title.lfHeight = -16
            lf_title.lfWeight = win32con.FW_BOLD
            font_title = win32gui.CreateFontIndirect(lf_title)

            lf_body = win32gui.LOGFONT()
            lf_body.lfFaceName = "Segoe UI"
            lf_body.lfHeight = -14
            lf_body.lfWeight = win32con.FW_NORMAL
            font_body = win32gui.CreateFontIndirect(lf_body)

            shortcut = str(step.get("shortcut") or "").strip()
            header = f"BƯỚC {step_num}/{total}" + (f"   [Phím tắt: {shortcut}]" if shortcut else "")
            old_font = win32gui.SelectObject(hdc, font_title)
            win32gui.SetTextColor(hdc, _NEON_GREEN_RGB)
            win32gui.DrawText(hdc, header, -1, (bx0 + 14, by0 + 10, bx1 - 14, by0 + 34), win32con.DT_LEFT | win32con.DT_SINGLELINE)

            win32gui.SelectObject(hdc, font_body)
            win32gui.SetTextColor(hdc, _TEXT_WHITE_RGB)
            instr = str(step.get("instruction") or step.get("title") or "")
            win32gui.DrawText(hdc, instr, -1, (bx0 + 14, by0 + 36, bx1 - 14, by0 + 88), win32con.DT_LEFT | win32con.DT_WORDBREAK)

            win32gui.SetTextColor(hdc, _TEXT_MUTED_RGB)
            footer = "Chuột bấm xuyên thẳng vào PS 2024  •  Nhấn Esc để ẩn"
            win32gui.DrawText(hdc, footer, -1, (bx0 + 14, by1 - 24, bx1 - 14, by1 - 6), win32con.DT_LEFT | win32con.DT_SINGLELINE)

            # Cleanup GDI objects
            win32gui.SelectObject(hdc, old_font)
            win32gui.SelectObject(hdc, old_pen)
            win32gui.SelectObject(hdc, old_brush)
            for obj in (pen_outer, pen_inner, pen_badge, badge_brush, font_title, font_body):
                win32gui.DeleteObject(obj)
        finally:
            win32gui.EndPaint(hwnd, paint_struct)

    def _refresh_geometry_and_repaint(self) -> None:
        _, ps_rect = get_photoshop_window_rect()
        with self._lock:
            self._ps_rect = ps_rect
            if self._steps and 0 <= self._current_index < len(self._steps):
                self._highlight_rect = compute_highlight_rect(
                    ps_rect, self._steps[self._current_index], self._ui_map
                )
            active = self._active

        hwnd = self._hwnd
        if hwnd and win32gui.IsWindow(hwnd):
            w = max(400, ps_rect[2] - ps_rect[0])
            h = max(300, ps_rect[3] - ps_rect[1])
            try:
                win32gui.SetWindowPos(
                    hwnd,
                    win32con.HWND_TOPMOST,
                    ps_rect[0],
                    ps_rect[1],
                    w,
                    h,
                    win32con.SWP_NOACTIVATE | (win32con.SWP_SHOWWINDOW if active else win32con.SWP_HIDEWINDOW),
                )
                win32gui.InvalidateRect(hwnd, None, True)
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Background Polling: PS Window Track + Esc Key + COM Auto-Check
    # ------------------------------------------------------------------
    def _start_poll_thread(self) -> None:
        if self._poll_thread and self._poll_thread.is_alive():
            return
        self._poll_thread = threading.Thread(
            target=self._poll_loop, daemon=True, name="TutorialAutoCheck"
        )
        self._poll_thread.start()

    def _safe_read_layer_count(self) -> int:
        if not self._bridge:
            return 0
        try:
            fp = self._bridge.get_layer_tree_fingerprint()
            return int(fp.get("layer_count", 0))
        except Exception:
            return 0

    def _poll_loop(self) -> None:
        last_rect: Optional[Tuple[int, int, int, int]] = None
        last_com_check = 0.0
        while not self._stop_event.is_set():
            if not self._active:
                time.sleep(0.25)
                continue

            # 1. Check Escape key to dismiss Highlight Overlay immediately
            if ctypes.windll.user32.GetAsyncKeyState(win32con.VK_ESCAPE) & 0x8000:
                self.stop_tutorial()
                time.sleep(0.3)
                continue

            # 2. Keep Highlight anchored to Photoshop 2024 window rect
            _, rect = get_photoshop_window_rect()
            if rect != last_rect:
                last_rect = rect
                self._refresh_geometry_and_repaint()

            # 3. COM Auto-Check every ~1.0s
            now = time.time()
            if self._bridge and (now - last_com_check) >= 1.0:
                last_com_check = now
                self._run_auto_check()

            time.sleep(0.15)

    def _run_auto_check(self) -> None:
        with self._lock:
            if not self._active or self._current_index >= len(self._steps):
                return
            step = dict(self._steps[self._current_index])
            base_layers = self._baseline_layer_count

        chk = step.get("auto_check") or {}
        chk_type = chk.get("type")
        passed = False
        try:
            if chk_type == "tool_selected" and chk.get("expected_tool_id") and self._bridge:
                cur_tool = self._bridge.get_current_tool()
                if cur_tool == chk["expected_tool_id"]:
                    passed = True
            elif chk_type == "layer_added" and self._bridge:
                cur_layers = self._safe_read_layer_count()
                if cur_layers > base_layers:
                    passed = True
        except Exception:
            passed = False

        if passed:
            self.next_step()

    def _notify(self) -> None:
        if self._on_state_change:
            try:
                self._on_state_change(self.get_state())
            except Exception:
                pass
