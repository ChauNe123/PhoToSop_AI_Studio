"""Stage 2 Live Verification Suite — Runs live on Adobe Photoshop 2024 + Local ONNX RMBG-1.4.

Verifies every QC Gatekeeper criterion for Stage 2:
1. All 5 knowledge/ps2024/ files + KnowledgeRouter Context Diet + BrainProvider/WinCredStore probe.
2. Turn 1: Learn new Brand Guideline image (`brands/<slug>/`) & bind `active_brand` into Project.
3. Turn 2 (Memory Check): Compose 4 dropped images (BG + Hero + 2 Props) using REAL Local ONNX
   `RMBG-1.4` (.venv_onnx) cutout + halo removal -> 6 Modular Layer Groups in Photoshop 2024
   while automatically remembering Active Brand without re-specifying it.
4. Turn 3: AssetGenerator creates & cuts out an `iPad Pro` mockup via ONNX RMBG-1.4 -> places
   Embedded Smart Object into Group `[03]` + Layer Mask + Contact Shadow `[02]` + RimLight
   inside 1 `suspendHistory()` step (verified with 1-stroke Ctrl+Z & Redo!).
5. Turn 4–6: Human Edit Diff respected on incremental edit, Before/After intent, and Tutorial
   Highlight step generation mapped to `ps2024_shortcuts_and_ui_map.json`.
"""

from __future__ import annotations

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
    AssetGenerator,
    BrainProvider,
    BrandManager,
    DesignPlanner,
    KnowledgeRouter,
    PS2024Bridge,
    ProjectWorkspace,
    STANDARD_GROUPS,
    WinCredStore,
)


def _make_guideline_card(path: Path) -> Path:
    img = Image.new("RGB", (600, 300), (10, 16, 32))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 200, 300], fill=(10, 16, 32))      # #0A1020 Dark Navy
    draw.rectangle([200, 0, 400, 300], fill=(0, 255, 118))   # #00FF76 Neon Green
    draw.rectangle([400, 0, 600, 300], fill=(255, 183, 3))   # #FFB703 Gold Accent
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    return path


def _make_studio_bg_jpg(path: Path) -> Path:
    """Create a dark studio gradient JPG backdrop."""
    w, h = 1080, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w * 0.5) / (w * 0.6)) ** 2 + ((yy - h * 0.45) / (h * 0.6)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0)
    r = np.clip(10 + glow * 16, 0, 255).astype(np.uint8)
    g = np.clip(18 + glow * 52, 0, 255).astype(np.uint8)
    b = np.clip(34 + glow * 44, 0, 255).astype(np.uint8)
    rgb = np.dstack([r, g, b])
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb, mode="RGB").save(path, "JPEG", quality=92)
    return path


def _make_opaque_studio_product(path: Path, kind: str) -> Path:
    """Create a realistic opaque-background studio product photo (no alpha) for ONNX RMBG-1.4."""
    w, h = 640, 640
    img = Image.new("RGB", (w, h), (242, 245, 249))
    draw = ImageDraw.Draw(img)
    if kind == "hero":
        # Sleek dark cylindrical smart speaker with glowing top ring
        draw.rounded_rectangle([165, 110, 475, 535], radius=90, fill=(24, 30, 40), outline=(72, 82, 98), width=8)
        draw.ellipse([195, 130, 445, 210], fill=(12, 16, 22), outline=(0, 255, 118), width=10)
        draw.rounded_rectangle([225, 270, 415, 450], radius=24, fill=(36, 44, 58))
        draw.ellipse([285, 325, 355, 395], fill=(0, 255, 118))
    elif kind == "prop_left":
        # Compact wireless earbuds charging case
        draw.rounded_rectangle([160, 190, 480, 460], radius=80, fill=(30, 38, 52), outline=(0, 255, 118), width=7)
        draw.line([(165, 295), (475, 295)], fill=(110, 124, 142), width=6)
        draw.ellipse([306, 330, 334, 358], fill=(0, 255, 118))
    else:
        # Smart watch dial
        draw.rounded_rectangle([250, 95, 390, 545], radius=34, fill=(28, 34, 46))
        draw.rounded_rectangle([195, 185, 445, 455], radius=64, fill=(16, 20, 28), outline=(255, 183, 3), width=8)
        draw.ellipse([240, 230, 400, 390], fill=(10, 16, 24), outline=(0, 255, 118), width=7)
        draw.line([(320, 310), (320, 258)], fill=(255, 255, 255), width=7)
        draw.line([(320, 310), (362, 332)], fill=(0, 255, 118), width=6)

    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "JPEG", quality=94)
    return path


def _verify_png_has_transparency(png_path: Path) -> bool:
    img = Image.open(png_path)
    if img.mode != "RGBA":
        return False
    alpha = np.asarray(img.getchannel("A"))
    return float((alpha < 20).mean()) > 0.05 and float((alpha > 200).mean()) > 0.10


def run_stage2_live_tests() -> None:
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
    workspace = ProjectWorkspace(WORKSPACE_ROOT)
    brand_mgr = BrandManager(WORKSPACE_ROOT)
    knowledge = KnowledgeRouter(WORKSPACE_ROOT)
    brain = BrainProvider(preferred_mode="auto")
    planner = DesignPlanner(WORKSPACE_ROOT, brain=brain, use_remote_brain=False)

    temp_dir = Path(tempfile.mkdtemp(prefix="ps_stage2_test_"))
    project_dir: Path | None = None
    qa_brand_slug = "novatech_stage2_qa"
    test_cred_target = "PhoToSop_AI_Studio/stage2_qa_temp_secret"

    try:
        # ------------------------------------------------------------------
        # TEST 1: All 5 PS2024 Knowledge Files + KnowledgeRouter + BrainProvider/WinCred
        # ------------------------------------------------------------------
        expected_kfiles = [
            "ps2024_action_manager_cookbook.md",
            "ps2024_multi_image_compositing.md",
            "ps2024_shortcuts_and_ui_map.json",
            "ps2024_human_diff_protocol.md",
            "ps2024_tutorial_coach_rules.md",
        ]
        missing_k = [f for f in expected_kfiles if not (WORKSPACE_ROOT / "knowledge" / "ps2024" / f).exists()]
        ui_map = knowledge.load_shortcuts_ui_map()
        routed = knowledge.select_skills(
            prompt="Ghép 4 ảnh thành poster và tôn trọng chỉnh sửa của quản lý",
            intent="compose",
            has_human_diff=True,
            attachment_count=4,
            max_skills=3,
        )
        # Verify Windows Credential Manager round-trip (zero plaintext files)
        cred_set = WinCredStore.set_secret(test_cred_target, "stage2_dummy_secret_value")
        cred_read = WinCredStore.get_secret(test_cred_target)
        cred_del = WinCredStore.delete_secret(test_cred_target)
        probe = brain.probe_providers()
        record(
            "1. 5 Knowledge Files + Context Diet Router + WinCredStore + BrainProbe",
            (
                len(missing_k) == 0
                and len(ui_map.get("tools", [])) >= 45
                and 2 <= len(routed["selected_skill_ids"]) <= 3
                and routed["char_count"] <= 2900
                and cred_set
                and cred_read == "stage2_dummy_secret_value"
                and cred_del
            ),
            f"tools={len(ui_map['tools'])}, routed={routed['selected_skill_ids']} ({routed['char_count']} chars), active_brain={probe['active_provider']}, agy={probe['agy_cli_available']}",
        )

        # ------------------------------------------------------------------
        # TEST 2: Create Project & Turn 1 — Learn Brand Guideline from Image
        # ------------------------------------------------------------------
        project_dir, meta = workspace.create_project(
            name="Stage2_Live_QA",
            preset="square",
            bridge=bridge,
            init_standard_groups=True,
        )
        guideline_img = _make_guideline_card(temp_dir / "novatech_guideline.png")
        turn1 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Lưu đây là brand guideline của hãng NovaTech Stage2 QA và áp dụng cho dự án này",
            attachments=[guideline_img],
            extra_params={
                "brand_name": "NovaTech Stage2 QA",
                "color_palette": {"primary_dark": "#0A1020", "accent_primary": "#00FF76", "neutral_light": "#FFFFFF"},
                "font_family": "FZ Poppins",
                "lighting_style": "Dark tech studio with #00FF76 neon rim light",
            },
        )
        bound_profile = brand_mgr.get_project_active_brand(project_dir)
        record(
            "2. Turn 1 — Learn Brand Guideline Image & Bind to Project",
            (
                turn1.ok
                and turn1.intent == "brand_register"
                and bound_profile is not None
                and bound_profile.brand_slug == qa_brand_slug
                and (WORKSPACE_ROOT / "brands" / qa_brand_slug / "brand_profile.json").exists()
                and (WORKSPACE_ROOT / "brands" / qa_brand_slug / "reference_guideline.png").exists()
            ),
            f"brand_slug={bound_profile.brand_slug if bound_profile else None}, extracted={bound_profile.extracted_colors if bound_profile else []}",
        )

        # ------------------------------------------------------------------
        # TEST 3: Turn 2 — Multi-Image Compositing (4 Images) + Real ONNX RMBG-1.4
        #         + Automatic Brand Memory Persistence (Brand NOT mentioned in prompt!)
        # ------------------------------------------------------------------
        bg_img = _make_studio_bg_jpg(temp_dir / "01_bg_studio.jpg")
        hero_img = _make_opaque_studio_product(temp_dir / "02_hero_speaker.jpg", "hero")
        prop_l = _make_opaque_studio_product(temp_dir / "03_earbuds_prop.jpg", "prop_left")
        prop_r = _make_opaque_studio_product(temp_dir / "04_watch_prop.jpg", "prop_right")

        turn2 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Ghép 4 ảnh này thành poster bán hàng cao cấp, nền tối sang, tiêu đề 'ÂM THANH ĐỈNH CAO 2026'",
            attachments=[bg_img, hero_img, prop_l, prop_r],
            extra_params={
                "subheadline": "CÔNG NGHỆ STUDIO KHÔNG DÂY — TÁCH NỀN ONNX 0Đ",
                "cta_text": "ĐẶT TRƯỚC NGAY • ƯU ĐÃI 30%",
            },
        )
        fp_after_comp = bridge.get_layer_tree_fingerprint()
        layers = fp_after_comp["layers"]
        by_name = {l["name"]: l for l in layers}
        group3_sos = [l for l in layers if l["parent_name"] == STANDARD_GROUPS[2] and l["is_smart_object"]]
        group2_shadows = [l for l in layers if l["parent_name"] == STANDARD_GROUPS[1] and l["is_smart_object"]]
        cutout_files = [Path(p) for p in turn2.execution_result.get("cutout_files", [])]
        all_cutouts_transparent = len(cutout_files) == 3 and all(_verify_png_has_transparency(p) for p in cutout_files)

        record(
            "3. Turn 2 — 4-Image Composite + Real ONNX RMBG-1.4 + Brand Memory",
            (
                turn2.ok
                and turn2.intent == "compose"
                and turn2.active_brand == qa_brand_slug
                and all_cutouts_transparent
                and all(g in by_name for g in STANDARD_GROUPS)
                and len(group3_sos) == 3
                and all(l["has_mask"] for l in group3_sos)
                and len(group2_shadows) == 3
                and "Headline_Main" in by_name
                and by_name["Headline_Main"]["text_content"] == "ÂM THANH ĐỈNH CAO 2026"
            ),
            f"remembered_brand={turn2.active_brand}, onnx_cutouts={len(cutout_files)}, group3_SOs={len(group3_sos)}, total_layers={fp_after_comp['layer_count']}",
        )

        # ------------------------------------------------------------------
        # TEST 4: Turn 3 — AssetGenerator (New iPad Pro Mockup -> Real ONNX Cutout
        #         -> Smart Object in Group [03] + Shadow + RimLight + 1-Step Ctrl+Z)
        # ------------------------------------------------------------------
        hist_pre_ipad = bridge.get_history_info()
        turn3 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Tạo thêm chiếc iPad Pro mockup hiện app và chèn vào bố cục",
            extra_params={"x": 650, "y": 540, "width": 360},
        )
        hist_post_ipad = bridge.get_history_info()
        fp_after_ipad = bridge.get_layer_tree_fingerprint()
        ipad_cutout = Path(turn3.execution_result["cutout_path"])
        ipad_raw = Path(turn3.execution_result["raw_path"])
        ipad_layer = next((l for l in fp_after_ipad["layers"] if l["name"] == "Subject_iPad_Pro_Mockup"), None)
        ipad_shadow = next((l for l in fp_after_ipad["layers"] if l["name"] == "Shadow_iPad_Pro_Mockup"), None)

        # Verify 1-stroke Ctrl+Z removes iPad cleanly & Redo restores it
        bridge.undo(1)
        fp_undo_ipad = bridge.get_layer_tree_fingerprint()
        ipad_gone_after_undo = not any(l["name"] == "Subject_iPad_Pro_Mockup" for l in fp_undo_ipad["layers"])
        bridge.redo(1)
        fp_redo_ipad = bridge.get_layer_tree_fingerprint()
        ipad_back_after_redo = any(l["name"] == "Subject_iPad_Pro_Mockup" for l in fp_redo_ipad["layers"])

        record(
            "4. Turn 3 — AssetGenerator (iPad Pro -> ONNX -> Smart Object [03] + 1-Step Ctrl+Z)",
            (
                turn3.ok
                and turn3.intent == "add_asset"
                and turn3.active_brand == qa_brand_slug
                and ipad_raw.exists()
                and ipad_cutout.exists()
                and _verify_png_has_transparency(ipad_cutout)
                and ipad_layer is not None
                and ipad_layer["is_smart_object"]
                and ipad_layer["has_mask"]
                and ipad_layer["parent_name"] == STANDARD_GROUPS[2]
                and ipad_shadow is not None
                and ipad_shadow["parent_name"] == STANDARD_GROUPS[1]
                and (hist_post_ipad["active_history_index"] - hist_pre_ipad["active_history_index"]) == 1
                and ipad_gone_after_undo
                and ipad_back_after_redo
            ),
            f"provider={turn3.provider_used}, cutout={ipad_cutout.name}, group={ipad_layer['parent_name'] if ipad_layer else None}, undo_ok={ipad_gone_after_undo}",
        )

        # ------------------------------------------------------------------
        # TEST 5: Turn 4 — Manager Manual Edit Respected + Incremental Prompt Edit
        # ------------------------------------------------------------------
        global_curves = next((l for l in fp_redo_ipad["layers"] if l["name"] == "Global_Contrast_Curves"), None)
        assert global_curves is not None
        bridge.set_layer_properties(global_curves["id"], visible=False)

        turn4 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Chỉnh nền tối hơn chút và thêm ánh sáng viền nổi bật",
        )
        fp_after_edit = bridge.get_layer_tree_fingerprint()
        global_curves_after = next((l for l in fp_after_edit["layers"] if l["name"] == "Global_Contrast_Curves"), None)
        has_bg_darken = any(l["name"] == "Curves_Darken_BG" for l in fp_after_edit["layers"])

        record(
            "5. Turn 4 — Incremental Edit Respecting Manager Manual Edit Diff",
            (
                turn4.ok
                and turn4.intent == "edit"
                and turn4.human_diff_summary is not None
                and "Global_Contrast_Curves" in turn4.human_diff_summary
                and global_curves_after is not None
                and global_curves_after["visible"] is False  # Respected 100%, never re-enabled!
                and has_bg_darken
            ),
            f"diff='{turn4.human_diff_summary}', Global_Contrast_Curves_still_hidden={not global_curves_after['visible'] if global_curves_after else False}",
        )

        # ------------------------------------------------------------------
        # TEST 6: Turn 5 & 6 — Natural Intent Routing (Before/After + Tutorial Highlight)
        # ------------------------------------------------------------------
        turn5 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Cho xem trước và sau với bản v00",
        )
        turn6 = planner.handle_prompt(
            bridge=bridge,
            project_dir=project_dir,
            prompt="Chỉ tao tự chỉnh bóng đổ dưới sản phẩm đi",
        )
        ba = turn5.before_after_pair or {}
        record(
            "6. Turn 5 & 6 — Natural Routing (Before/After + Tutorial Highlight Steps)",
            (
                turn5.ok
                and turn5.intent == "before_after"
                and Path(ba.get("before_png", "")).exists()
                and Path(ba.get("after_png", "")).exists()
                and turn6.ok
                and turn6.intent == "tutorial"
                and len(turn6.tutorial_steps) >= 3
                and all("shortcut" in s and "tool_id" in s and "ui_region" in s for s in turn6.tutorial_steps)
            ),
            f"before={ba.get('before_label')}, tutorial_steps={len(turn6.tutorial_steps)}, step1_shortcut={turn6.tutorial_steps[0]['shortcut']}",
        )

        # Export final PNG & save Main.psd for QC visual inspection
        final_png = workspace.export_final(project_dir, bridge, filename="Stage2_Final_Composite.png", fmt="png")
        bridge.save_document()
        bridge.close_document(save_changes=False)

        print("\n" + "=" * 76)
        print(f"STAGE 2 LIVE VERIFICATION COMPLETE: {report['passed']}/{report['passed'] + report['failed']} PASSED")
        print(f"Saved Stage 2 QC project: {project_dir}")
        print(f"Exported final composite: {final_png}")
        print("=" * 76)

    finally:
        try:
            app_info = bridge.get_app_info()
            if "Stage2_Live_QA" in app_info.get("active_document", ""):
                bridge.close_document(save_changes=False)
        except Exception:
            pass
        shutil.rmtree(temp_dir, ignore_errors=True)
        qa_brand_dir = WORKSPACE_ROOT / "brands" / qa_brand_slug
        if qa_brand_dir.exists():
            shutil.rmtree(qa_brand_dir, ignore_errors=True)


if __name__ == "__main__":
    run_stage2_live_tests()
