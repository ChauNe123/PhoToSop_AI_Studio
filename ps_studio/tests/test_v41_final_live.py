"""V4.1 Final Live Verification Suite — Runs with REAL Multimodal AI Brain on PS 2024.

ZERO MOCKS (`BrainProvider` calls real `agy_cli` / `gemini-3.5-flash-lite` Multimodal API).
Verifies every V4.1 Final Spec requirement:
(a) Zero-Clutter & Zero-Example UI Audit (`ui/index.html`) + Zero-Robot-Code Audit (`design_planner.py`).
(b) Attach-to-Active-Document + Clipboard Paste (`save_pasted_image`) + REAL AI Brain
    multimodal execution on a live photo in Photoshop 2024 (prints real `thinking_vi`,
    `operations[]`, `layer_changes`, confirms 0 `Brand_Tone_Polish` & 0 SafeDrive leakage).
(c) 100% Chat-Driven Project Management via REAL AI (`"tạo project mới..."` & `"xóa project này"`).
(d) Clean Slate verification: 0 project directories in `projects/`, 0 open tabs on Photoshop 2024,
    and all 5 READ-ONLY roots intact.
"""

from __future__ import annotations

import base64
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(r"D:\PhoToSop_AI_Studio")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from ps_studio import (
    BrainProvider,
    GlobalHotkeyListener,
    PS2024Bridge,
    StudioOverlayAPI,
)


def _make_sample_portrait_jpg(path: Path) -> Path:
    """Create a realistic warm-lit studio portrait silhouette/backdrop photo (no alpha)."""
    w, h = 900, 1200
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.42) / (h * 0.5)) ** 2)
    vig = np.clip(1.0 - dist * 0.72, 0.2, 1.0)
    r = np.clip(58 * vig + 26, 0, 255).astype(np.uint8)
    g = np.clip(64 * vig + 28, 0, 255).astype(np.uint8)
    b = np.clip(82 * vig + 32, 0, 255).astype(np.uint8)
    img = Image.fromarray(np.dstack([r, g, b]), mode="RGB")
    draw = ImageDraw.Draw(img)
    # Stylized warm-skin subject portrait silhouette so multimodal vision sees a clear photo
    draw.ellipse([290, 210, 610, 560], fill=(214, 174, 148))      # Face / warm skin tone
    draw.pieslice([275, 190, 625, 470], 180, 360, fill=(42, 32, 28))  # Hair crown
    draw.rounded_rectangle([210, 565, 690, 1140], radius=120, fill=(56, 70, 96))  # Shoulders / jacket
    draw.rectangle([405, 510, 495, 620], fill=(204, 162, 136))    # Neck
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "JPEG", quality=92)
    return path


def _make_pasted_png_b64() -> str:
    img = Image.new("RGB", (240, 240), (220, 180, 150))
    draw = ImageDraw.Draw(img)
    draw.ellipse([40, 40, 200, 200], fill=(245, 215, 185))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def run_v41_final_live_tests() -> None:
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

    temp_dir = Path(tempfile.mkdtemp(prefix="ps_v41_live_"))
    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=WORKSPACE_ROOT, bridge=bridge, auto_launch_ps=True)

    try:
        # ------------------------------------------------------------------
        # TEST A: Zero-Clutter & Zero-Example UI Audit + Zero-Robot-Code Audit
        # ------------------------------------------------------------------
        ui_html = (WORKSPACE_ROOT / "ps_studio" / "ui" / "index.html").read_text(encoding="utf-8")
        planner_py = (WORKSPACE_ROOT / "ps_studio" / "design_planner.py").read_text(encoding="utf-8")

        range_hits = re.findall(r'type\s*=\s*["\']range["\']', ui_html, flags=re.IGNORECASE)
        example_hits = re.findall(r'\bVD\s*:|ví dụ|safedrive|combo 1-click|soi bài leader', ui_html, flags=re.IGNORECASE)
        has_neutral_ph = 'placeholder="Nhập yêu cầu..."' in ui_html
        has_paste_handler = 'addEventListener("paste"' in ui_html and "save_pasted_image" in ui_html
        has_expand_btn = "toggleExpandWidth()" in ui_html
        has_thinking_box = "Phân tích của AI" in ui_html and "progressCard" in ui_html
        no_robot_polish = "Brand_Tone_Polish" not in planner_py
        no_hardcoded_sd = "safedrive" not in planner_py.lower()
        public_non_callable = [a for a in dir(api) if not a.startswith("_") and not callable(getattr(api, a))]

        probe = BrainProvider().probe_providers()
        record(
            "A. Zero-Clutter / Zero-Example UI & Zero-Robot Code Audit",
            (
                len(range_hits) == 0
                and len(example_hits) == 0
                and has_neutral_ph
                and has_paste_handler
                and has_expand_btn
                and has_thinking_box
                and no_robot_polish
                and no_hardcoded_sd
                and len(public_non_callable) == 0
                and probe["active_provider"] in ("agy_cli", "gemini_api")
            ),
            f"sliders=0, examples=0, paste_handler=True, robot_fallback=False, brain={probe['active_provider']} ({probe['gemini_model']})",
        )

        # ------------------------------------------------------------------
        # TEST B: Attach-to-Active-Document + Clipboard Paste + REAL AI Brain Execution
        # ------------------------------------------------------------------
        # Ensure clean slate on Photoshop before opening temp photo
        bridge.close_all_documents(save_changes=False)
        sample_photo = _make_sample_portrait_jpg(temp_dir / "portrait_raw_test.jpg")
        bridge.open_document(sample_photo)

        st_attached = api.get_status()
        paste_res = api.save_pasted_image(_make_pasted_png_b64(), "image/png")

        # Call REAL Multimodal AI Brain (NO MOCK!)
        ai_res = api.send_prompt(
            "Chỉnh bức ảnh này sáng nhẹ lên một chút, tăng tương phản điện ảnh vừa phải và làm ấm tông màu tự nhiên"
        )
        app_after_ai = bridge.get_app_info()
        fp_after_ai = bridge.get_layer_tree_fingerprint()
        layer_names = [l["name"] for l in fp_after_ai.get("layers", [])]
        ops_executed = (ai_res.get("plan_json") or {}).get("operations") or []

        print("\n--- REAL AI BRAIN OUTPUT (TEST B) ---")
        print("provider_used :", ai_res.get("provider_used"))
        print("mode          :", ai_res.get("mode"))
        print("thinking_vi   :", ai_res.get("thinking_vi"))
        print("operations    :", json.dumps(ops_executed, ensure_ascii=False))
        print("layer_changes :", json.dumps(ai_res.get("layer_changes"), ensure_ascii=False))
        print("reply_vi      :", ai_res.get("reply_vi"))
        print("-------------------------------------\n")

        all_text_blob = json.dumps(ai_res, ensure_ascii=False).lower()
        no_brand_leak = ("safedrive" not in all_text_blob) and ("brand_tone_polish" not in all_text_blob)
        real_ops_ok = len(ops_executed) >= 1 and len(ai_res.get("layer_changes") or []) >= 1

        record(
            "B. Attach-to-Active-Document + Paste + REAL Multimodal AI Brain Execution",
            (
                st_attached["active_document"] == "portrait_raw_test.jpg"
                and st_attached["documents_count"] == 1
                and paste_res["ok"] is True
                and Path(paste_res["path"]).exists()
                and ai_res["ok"] is True
                and ai_res["provider_used"] in ("agy_cli", "gemini_api")
                and ai_res["mode"] in ("execute", "hybrid")
                and bool(ai_res.get("thinking_vi"))
                and real_ops_ok
                and no_brand_leak
                and ai_res.get("active_brand") is None
                and app_after_ai["documents_count"] == 1  # Never created blank 1080x1080 tab on top!
            ),
            f"mode={ai_res.get('mode')}, provider={ai_res.get('provider_used')}, ops={len(ops_executed)}, ps_layers={layer_names}, docs_count={app_after_ai['documents_count']}",
        )

        # Close temporary photo (never save) -> Photoshop returns to clean Home Screen
        bridge.close_all_documents(save_changes=False)

        # ------------------------------------------------------------------
        # TEST C: Chat-Driven Project Management via REAL AI Brain
        #         ("tạo project mới..." -> verify PSD/folder -> "xóa project này" -> verify deleted)
        # ------------------------------------------------------------------
        res_create = api.send_prompt(
            "Tạo một project mới tên V41_Chat_Verify kích thước vuông 1080x1080"
        )
        print("--- REAL AI PROJECT CREATE ---")
        print("mode:", res_create.get("mode"), "| event:", res_create.get("project_event"), "| reply:", res_create.get("reply_vi"))
        created_dir = Path((res_create.get("project_event") or {}).get("project_dir", ""))
        created_ok = (
            res_create["ok"] is True
            and res_create["mode"] == "project_action"
            and created_dir.exists()
            and (created_dir / "project_meta.json").exists()
            and res_create.get("active_brand") is None
        )

        res_delete = api.send_prompt("Xóa project V41_Chat_Verify hiện tại này đi giúp mình")
        print("--- REAL AI PROJECT DELETE ---")
        print("mode:", res_delete.get("mode"), "| event:", res_delete.get("project_event"), "| reply:", res_delete.get("reply_vi"))
        deleted_ok = (
            res_delete["ok"] is True
            and res_delete["mode"] == "project_action"
            and not created_dir.exists()
        )

        record(
            "C. 100% Chat-Driven Project Create & Delete via REAL AI Brain",
            created_ok and deleted_ok,
            f"created_and_deleted={created_dir.name if created_dir else 'N/A'}, active_brand=None",
        )

        # ------------------------------------------------------------------
        # TEST D: Clean Slate Verification (0 projects, 0 open PS tabs, Ctrl+` hotkey, READ-ONLY intact)
        # ------------------------------------------------------------------
        bridge.close_all_documents(save_changes=False)
        app_final = bridge.get_app_info()

        projects_root = WORKSPACE_ROOT / "projects"
        remaining_proj_dirs = [p.name for p in projects_root.iterdir() if p.is_dir()]
        readonly_ok = all(
            (WORKSPACE_ROOT / rel).exists()
            for rel in ("knowledge/courses", "knowledge/skills", "knowledge/brands", "models", ".venv_onnx")
        )

        hk = GlobalHotkeyListener(on_trigger=lambda: None)
        hk.start()
        import time as _t
        _t.sleep(0.25)
        hk_ok = hk._registered
        hk.stop()

        record(
            "D. Clean Slate (0 Projects, PS Home Screen, Ctrl+` Hotkey, READ-ONLY Intact)",
            (
                len(remaining_proj_dirs) == 0
                and app_final["documents_count"] == 0
                and readonly_ok
                and hk_ok
            ),
            f"project_dirs={len(remaining_proj_dirs)}, open_ps_tabs={app_final['documents_count']}, ctrl_backtick_ok={hk_ok}, readonly_ok={readonly_ok}",
        )

        print("\n" + "=" * 78)
        print(f"V4.1 FINAL LIVE VERIFICATION COMPLETE: {report['passed']}/{report['passed'] + report['failed']} PASSED")
        print("=" * 78)

    finally:
        api._shutdown_all()
        try:
            bridge.close_all_documents(save_changes=False)
        except Exception:
            pass
        shutil.rmtree(temp_dir, ignore_errors=True)
        shutil.rmtree(api._staged_dir, ignore_errors=True)


if __name__ == "__main__":
    run_v41_final_live_tests()
