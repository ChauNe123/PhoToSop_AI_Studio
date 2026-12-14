"""Stage 3 Live Verification Suite — Runs live on Adobe Photoshop 2024 + Win32 Overlay.

Verifies every QC Gatekeeper criterion for Stage 3:
1. BrainProvider picks up existing Gemini API key from Windows Credential Manager
   (dual target fallback) and defaults to `gemini-3.5-flash-lite`.
2. Strict Zero-Clutter UI Audit on `ps_studio/ui/index.html` (0 `type="range"` sliders,
   0 combo/clutter buttons) + Anti-Recursion Audit on `StudioOverlayAPI`.
3. Scenario 1: Create Project + Drag-Drop base64 upload + Multi-Image Compose via API Bridge.
4. Scenario 2: Prompt "Cho xem trước và sau" returns on-demand Before/After data URLs.
5. Scenario 3: Prompt "Chỉ tao tự chỉnh bóng đổ" activates live Win32 Click-Through
   `TutorialHighlightOverlay` verified via `GetWindowLongPtrW` (`WS_EX_LAYERED`,
   `WS_EX_TRANSPARENT`, `WS_EX_TOPMOST`, `WS_EX_NOACTIVATE`) + `✦ AI làm giúp bước này`.
6. Scenario 4: Manager manual edit detected by `scan_live_sync()`, respected on next
   prompt, plus 1-click Snapshot restore & 64-bit Ctrl+` hotkey check.
"""

from __future__ import annotations

import base64
import io
import json
import re
import shutil
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(r"D:\PhoToSop_AI_Studio")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from ps_studio import (
    BrainProvider,
    GlobalHotkeyListener,
    PS2024Bridge,
    STANDARD_GROUPS,
    StudioOverlayAPI,
)


def _make_b64_jpeg_bg() -> str:
    img = Image.new("RGB", (800, 800), (14, 20, 34))
    draw = ImageDraw.Draw(img)
    draw.ellipse([120, 120, 680, 680], fill=(18, 42, 54))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _make_b64_png_product() -> str:
    img = Image.new("RGBA", (500, 500), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([80, 80, 420, 420], radius=64, fill=(24, 32, 46, 255), outline=(0, 255, 118, 255), width=12)
    draw.ellipse([180, 180, 320, 320], fill=(0, 255, 118, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def run_stage3_live_tests() -> None:
    report = {"tests": [], "passed": 0, "failed": 0}

    def record(name: str, ok: bool, detail: str = "") -> None:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
        report["tests"].append({"name": name, "ok": ok, "detail": detail})
        if ok:
            report["passed"] += 1
        else:
            report["failed"] += 1
            raise AssertionError(f"Test failed: {name} — {detail}")

    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(
        workspace_root=WORKSPACE_ROOT,
        bridge=bridge,
        use_remote_brain=False,  # Deterministic fast test for PS/UI bridge; BrainProvider probed directly in Test 1
        auto_launch_ps=True,
    )

    try:
        # ------------------------------------------------------------------
        # TEST 1: BrainProvider Credential Manager & Model Verification
        # ------------------------------------------------------------------
        probe = BrainProvider(preferred_mode="auto").probe_providers()
        record(
            "1. BrainProvider Credential Manager Key & Model Check",
            (
                probe["gemini_api_available"] is True
                and probe["gemini_model"] == "gemini-3.5-flash-lite"
                and probe["active_provider"] in ("agy_cli", "gemini_api")
            ),
            f"active={probe['active_provider']}, gemini_key_detected={probe['gemini_api_available']}, model={probe['gemini_model']}",
        )

        # ------------------------------------------------------------------
        # TEST 2: Zero-Clutter UI Audit + Anti-Recursion StudioOverlayAPI Audit
        # ------------------------------------------------------------------
        ui_html = (WORKSPACE_ROOT / "ps_studio" / "ui" / "index.html").read_text(encoding="utf-8")
        range_sliders = re.findall(r'type\s*=\s*["\']range["\']', ui_html, flags=re.IGNORECASE)
        clutter_hits = [
            kw for kw in ("combo 1-click", "soi bài leader", "gợi ý nhanh", "thanh kéo sáng")
            if kw in ui_html.lower()
        ]
        # Verify NO public non-callable attributes on StudioOverlayAPI (prevents PyWebView recursion)
        public_non_callable = [
            attr for attr in dir(api)
            if not attr.startswith("_") and not callable(getattr(api, attr))
        ]
        record(
            "2. Zero-Clutter UI Audit & Anti-Recursion API Bridge Audit",
            (
                len(range_sliders) == 0
                and len(clutter_hits) == 0
                and "✦ AI làm giúp bước này" in ui_html
                and "ba-drawer" in ui_html
                and len(public_non_callable) == 0
            ),
            f"range_sliders={len(range_sliders)}, clutter_hits={len(clutter_hits)}, public_non_callable_attrs={len(public_non_callable)}",
        )

        # ------------------------------------------------------------------
        # TEST 3: Scenario 1 — Create Project + Drag-Drop Multi-Image Compose via API
        # ------------------------------------------------------------------
        created = api.create_project(name="Stage3_Live_QA", preset="square")
        json.dumps(created, ensure_ascii=False)  # Must be 100% pure JSON serializable

        up_bg = api.upload_dropped_file("01_bg_dark.jpg", _make_b64_jpeg_bg())
        up_prod = api.upload_dropped_file("02_hero_gadget.png", _make_b64_png_product())
        res_comp = api.send_prompt(
            "Ghép 2 ảnh này thành poster bán hàng cao cấp, tiêu đề 'STAGE 3 OVERLAY LIVE'",
            attachments=[up_bg["path"], up_prod["path"]],
        )
        json.dumps(res_comp, ensure_ascii=False)

        fp_comp = bridge.get_layer_tree_fingerprint()
        names = {l["name"] for l in fp_comp["layers"]}
        record(
            "3. Scenario 1 — Create Project + Drop Upload + Multi-Asset Compose",
            (
                created["ok"]
                and up_bg["ok"]
                and up_prod["ok"]
                and res_comp["ok"]
                and res_comp["intent"] == "compose"
                and all(g in names for g in STANDARD_GROUPS)
                and "Headline_Main" in names
            ),
            f"project={created['project']['project_id']}, layers={fp_comp['layer_count']}, snapshots={len(res_comp['snapshots'])}",
        )

        # ------------------------------------------------------------------
        # TEST 4: Scenario 2 — On-Demand Before / After Comparison Prompt
        # ------------------------------------------------------------------
        res_ba = api.send_prompt("Cho xem trước và sau với bản v00")
        json.dumps(res_ba, ensure_ascii=False)
        ba = res_ba.get("before_after") or {}
        record(
            "4. Scenario 2 — On-Demand Before / After Comparison",
            (
                res_ba["ok"]
                and res_ba["intent"] == "before_after"
                and str(ba.get("before_data_url", "")).startswith("data:image/jpeg;base64,")
                and str(ba.get("after_data_url", "")).startswith("data:image/jpeg;base64,")
            ),
            f"before={ba.get('before_label')}, before_b64_len={len(ba.get('before_data_url', ''))}, after_b64_len={len(ba.get('after_data_url', ''))}",
        )

        # ------------------------------------------------------------------
        # TEST 5: Scenario 3 — Tutorial Highlight Win32 WS_EX_TRANSPARENT + AI Assist
        # ------------------------------------------------------------------
        res_tut = api.send_prompt("Chỉ tao tự chỉnh bóng đổ dưới sản phẩm đi")
        json.dumps(res_tut, ensure_ascii=False)
        time.sleep(0.4)
        w32 = api.get_tutorial_win32_info()

        # Test "✦ AI làm giúp bước này" button executes directly on PS 2024 & advances step
        res_assist = api.tutorial_ai_do_step()
        json.dumps(res_assist, ensure_ascii=False)
        fp_assist = bridge.get_layer_tree_fingerprint()
        has_assist_layer = any(l["name"] == "Shadow_Tutorial_Assist" for l in fp_assist["layers"])

        # Hide highlight cleanly
        api.tutorial_close()
        time.sleep(0.15)
        w32_closed = api.get_tutorial_win32_info()

        record(
            "5. Scenario 3 — Click-Through Tutorial Highlight (WS_EX_TRANSPARENT) & AI Assist",
            (
                res_tut["ok"]
                and res_tut["intent"] == "tutorial"
                and w32["hwnd"] is not None
                and w32["is_layered"] is True
                and w32["is_transparent"] is True
                and w32["is_topmost"] is True
                and w32["is_noactivate"] is True
                and w32["is_visible"] is True
                and res_assist["ok"] is True
                and has_assist_layer is True
                and res_assist["tutorial_state"]["current_index"] == 1
                and w32_closed["is_visible"] is False
            ),
            f"hwnd={w32['hwnd']}, ex_style=0x{w32['ex_style']:X}, transparent={w32['is_transparent']}, ps_rect={w32['ps_rect']}, assist_layer={has_assist_layer}",
        )

        # ------------------------------------------------------------------
        # TEST 6: Scenario 4 — Manager Live Sync Diff + Prompt Follow-up + Snapshot + Ctrl+`
        # ------------------------------------------------------------------
        hl_layer = next(l for l in fp_assist["layers"] if l["name"] == "Headline_Main")
        bridge.update_text_layer(hl_layer["id"], new_text="QUẢN LÝ ĐÃ SỬA TIÊU ĐỀ CHẶNG 3")

        sync_scan = api.scan_live_sync()
        res_follow = api.send_prompt("Chỉnh nền tối hơn chút")
        fp_after_follow = bridge.get_layer_tree_fingerprint()
        hl_after = next(l for l in fp_after_follow["layers"] if l["name"] == "Headline_Main")

        # Verify 1-click Snapshot restore works via API
        res_restore = api.restore_snapshot("v01")

        # Verify 64-bit Win32 Global Hotkey Ctrl+` registers & unregisters cleanly
        hk = GlobalHotkeyListener(on_trigger=lambda: None)
        hk.start()
        time.sleep(0.25)
        hk_ok = hk._registered
        hk.stop()

        record(
            "6. Scenario 4 — Live Sync Manager Diff + Follow-up + Snapshot Restore + Ctrl+`",
            (
                sync_scan["has_changes"] is True
                and "QUẢN LÝ ĐÃ SỬA TIÊU ĐỀ CHẶNG 3" in sync_scan["summary_vi"]
                and res_follow["ok"] is True
                and bool(res_follow.get("human_diff_summary"))
                and hl_after["text_content"] == "QUẢN LÝ ĐÃ SỬA TIÊU ĐỀ CHẶNG 3"
                and res_restore["ok"] is True
                and hk_ok is True
            ),
            f"live_sync_detected=True, manager_text_preserved=True, restore_v01=OK, ctrl_backtick_registered={hk_ok}",
        )

        # Save & close ONLY our Stage 3 test document
        bridge.save_document()
        bridge.close_document(save_changes=False)

        print("\n" + "=" * 76)
        print(f"STAGE 3 LIVE VERIFICATION COMPLETE: {report['passed']}/{report['passed'] + report['failed']} PASSED")
        print(f"Saved Stage 3 QC project: {created['project']['project_dir']}")
        print("=" * 76)

    finally:
        api._shutdown_all()
        try:
            info = bridge.get_app_info()
            if "Stage3_Live_QA" in info.get("active_document", ""):
                bridge.close_document(save_changes=False)
        except Exception:
            pass
        shutil.rmtree(api._staged_dir, ignore_errors=True)


if __name__ == "__main__":
    run_stage3_live_tests()
