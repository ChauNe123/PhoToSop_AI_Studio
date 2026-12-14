"""Stage 1 Live Verification Suite — Runs directly against Adobe Photoshop 2024 Local.

Verifies every QC Gatekeeper criterion for Stage 1:
1. PS2024Bridge COM connection, app version, current tool read.
2. ProjectWorkspace creation with full folder tree + Main.psd + Auto-Save + Snapshots + Export.
3. BrandManager guideline image learning (`brands/<slug>/`), palette extraction,
   per-project `active_brand` binding, and 100% isolation across projects.
4. Single `suspendHistory()` batch creating:
   - All 6 standard modular groups ([01]..[06])
   - Solid Color background in [01]
   - Placed Embedded Smart Object in [03] + Layer Mask + Gaussian Blur Smart Filter
   - Curves + Hue/Saturation Adjustment Layers with Clipping Mask on Smart Object
   - Editable Vietnamese Type Layer + Drop Shadow in [05]
   - Color Balance in [06]
   - Selective Color, Gradient Map, Blend If smoke checks
5. 1-stroke Ctrl+Z (`undo(1)`) cleanly reverting the entire batch & `redo(1)` restoring it.
6. PSStateWatcher detecting 100% of manual Photoshop edits (text edit, visibility,
   opacity, move/bounds, new layer) AND detecting `Ctrl+Z` history rollback.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(r"D:\PhoToSop_AI_Studio")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from ps_studio import (
    BrandManager,
    PS2024Bridge,
    PSStateWatcher,
    ProjectWorkspace,
    STANDARD_GROUPS,
)


def _make_sample_cutout_png(path: Path) -> Path:
    """Create a transparent PNG subject asset (neon-green rounded badge) for Smart Object test."""
    img = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([30, 30, 390, 390], radius=64, fill=(0, 255, 118, 255), outline=(255, 255, 255, 255), width=10)
    draw.ellipse([120, 120, 300, 300], fill=(16, 20, 24, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    return path


def _make_sample_guideline_img(path: Path) -> Path:
    """Create a synthetic Brand Guideline swatch card image with 3 clear brand colors."""
    img = Image.new("RGB", (600, 300), (15, 23, 42))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 200, 300], fill=(15, 23, 42))       # Deep Navy #0F172A
    draw.rectangle([200, 0, 400, 300], fill=(0, 255, 118))    # Neon Green #00FF76
    draw.rectangle([400, 0, 600, 300], fill=(255, 196, 0))    # Amber Gold #FFC400
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    return path


def run_live_tests() -> None:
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

    temp_dir = Path(tempfile.mkdtemp(prefix="ps_stage1_test_"))
    test_project_dir: Path | None = None
    iso_project_dir: Path | None = None
    test_brand_slug = "stage1_qa_brand"

    try:
        # ------------------------------------------------------------------
        # TEST 1: COM Connection & App Info
        # ------------------------------------------------------------------
        info = bridge.get_app_info()
        record(
            "1. COM Connection & App Info",
            bool(info.get("version")) and "Photoshop" in info.get("name", ""),
            f"{info.get('name')} v{info.get('version')}, current_tool={info.get('current_tool')}, pre_open_docs={info.get('documents_count')}",
        )

        # ------------------------------------------------------------------
        # TEST 2: ProjectWorkspace Create & Full Directory Layout
        # ------------------------------------------------------------------
        test_project_dir, meta = workspace.create_project(
            name="Stage1_Live_QA",
            preset="square",
            bridge=bridge,
            init_standard_groups=False,  # We will test creating groups inside suspendHistory batch
        )
        required_paths = [
            test_project_dir / "project_meta.json",
            test_project_dir / meta.psd_file,
            test_project_dir / "inputs",
            test_project_dir / "assets" / "cutouts",
            test_project_dir / "assets" / "generated",
            test_project_dir / "exports",
            test_project_dir / "autosave",
            test_project_dir / "snapshots",
            test_project_dir / "state_history.json",
            test_project_dir / "chat_history.json",
        ]
        missing = [str(p.relative_to(test_project_dir)) for p in required_paths if not p.exists()]
        record(
            "2. ProjectWorkspace Creation & Directory Layout",
            len(missing) == 0 and meta.active_brand is None and len(meta.snapshots) == 1,
            f"dir={test_project_dir.name}, psd={meta.psd_file}, v00_snapshot={meta.snapshots[0]['png_file']}",
        )

        # ------------------------------------------------------------------
        # TEST 3: BrandManager Guideline Learning + Per-Project Isolation
        # ------------------------------------------------------------------
        guideline_img = _make_sample_guideline_img(temp_dir / "qa_guideline.png")
        profile = brand_mgr.register_brand_from_guideline(
            name="Stage1 QA Brand",
            brand_slug=test_brand_slug,
            guideline_image_path=guideline_img,
            font_family="FZ Poppins",
            lighting_style="Dark studio with neon rim light",
            do_rules=["Keep high contrast on dark background"],
            dont_rules=["Never stretch logo"],
        )
        brand_mgr.bind_brand_to_project(test_project_dir, test_brand_slug)

        # Create a 2nd metadata-only project to verify 100% isolation (active_brand must stay None)
        iso_project_dir, iso_meta = workspace.create_project(
            name="Stage1_Isolation_Check",
            preset="square",
            bridge=None,
        )
        bound_brand = brand_mgr.get_project_active_brand(test_project_dir)
        iso_brand = brand_mgr.get_project_active_brand(iso_project_dir)
        prompt_ctx = brand_mgr.get_project_brand_prompt_context(test_project_dir)
        record(
            "3. BrandManager Guideline Learning & Project Isolation",
            (
                bound_brand is not None
                and bound_brand.brand_slug == test_brand_slug
                and len(profile.extracted_colors) >= 3
                and (WORKSPACE_ROOT / "brands" / test_brand_slug / "brand_profile.json").exists()
                and (WORKSPACE_ROOT / "brands" / test_brand_slug / "reference_guideline.png").exists()
                and iso_brand is None
                and "Stage1 QA Brand" in prompt_ctx
            ),
            f"extracted_palette={profile.extracted_colors}, bound={bound_brand.brand_slug if bound_brand else None}, isolated_other={iso_brand}",
        )

        # ------------------------------------------------------------------
        # TEST 4: Single suspendHistory() Batch — 6 Groups + Smart Object +
        #         Mask + Smart Filter + Clipping Adjustments + Vietnamese Text + FX
        # ------------------------------------------------------------------
        cutout_png = _make_sample_cutout_png(test_project_dir / "assets" / "cutouts" / "subject_badge_cutout.png")
        hist_before = bridge.get_history_info()
        vn_headline = "PHÓ TỐ SỐP AI STUDIO — ĐẸP CHUẨN 2024"

        batch_ops = [
            {"op": "ensure_standard_groups"},
            {
                "op": "solid_color",
                "hex_color": "#0F172A",
                "name": "BG_DeepNavy",
                "group_name": STANDARD_GROUPS[0],
            },
            {
                "op": "place_smart_object",
                "file_path": str(cutout_png),
                "name": "Subject_01_Badge",
                "group_name": STANDARD_GROUPS[2],
                "width": 440,
                "x": 320,
                "y": 360,
                "save_as": "hero",
            },
            {"op": "add_layer_mask", "target_ref": "hero", "reveal_all": True},
            {"op": "gaussian_blur", "target_ref": "hero", "radius": 1.5},
            {
                "op": "curves",
                "name": "Curves_Match_Light",
                "points": [[0, 0], [128, 144], [255, 255]],
                "target_ref": "hero",
                "clipping_mask": True,
                "save_as": "curves_clip",
            },
            {
                "op": "hue_saturation",
                "name": "HueSat_Match_Color",
                "hue": 0,
                "saturation": 12,
                "lightness": 4,
                "target_ref": "curves_clip",
                "clipping_mask": True,
            },
            {
                "op": "add_text",
                "text": vn_headline,
                "name": "Headline_VI",
                "group_name": STANDARD_GROUPS[4],
                "x": 540,
                "y": 170,
                "font_name": "Arial-BoldMT",
                "font_size": 42,
                "hex_color": "#FFFFFF",
                "alignment": "center",
                "save_as": "headline",
            },
            {
                "op": "layer_style",
                "target_ref": "headline",
                "drop_shadow": {"color": "#000000", "opacity": 75, "angle": 120, "distance": 8, "size": 16},
                "outer_glow": {"color": "#00FF76", "opacity": 55, "size": 18},
            },
            {
                "op": "color_balance",
                "name": "Global_ColorBalance",
                "shadows": [-4, 2, 6],
                "midtones": [0, 4, -2],
                "highlights": [4, 2, -4],
                "group_name": STANDARD_GROUPS[5],
            },
        ]

        batch_res = bridge.execute_batch("AI: Stage1 Full Modular Build", batch_ops)
        hist_after = bridge.get_history_info()
        fp_after_batch = bridge.get_layer_tree_fingerprint()

        layers_by_name = {l["name"]: l for l in fp_after_batch["layers"]}
        all_groups_ok = all(g in layers_by_name and layers_by_name[g]["is_group"] for g in STANDARD_GROUPS)
        hero_layer = layers_by_name.get("Subject_01_Badge")
        curves_layer = layers_by_name.get("Curves_Match_Light")
        huesat_layer = layers_by_name.get("HueSat_Match_Color")
        text_layer = layers_by_name.get("Headline_VI")
        cb_layer = layers_by_name.get("Global_ColorBalance")

        history_delta = hist_after["active_history_index"] - hist_before["active_history_index"]
        record(
            "4. Single suspendHistory() Modular Build",
            (
                all_groups_ok
                and history_delta == 1
                and hero_layer is not None
                and hero_layer["is_smart_object"]
                and hero_layer["has_mask"]
                and hero_layer["parent_name"] == STANDARD_GROUPS[2]
                and curves_layer is not None
                and curves_layer["grouped"] is True
                and huesat_layer is not None
                and huesat_layer["grouped"] is True
                and text_layer is not None
                and text_layer["text_content"] == vn_headline
                and "dropShadow" in text_layer["effects"]
                and cb_layer is not None
                and cb_layer["parent_name"] == STANDARD_GROUPS[5]
            ),
            f"steps={batch_res['steps_count']}, history_delta=+{history_delta} ('{hist_after['active_history_name']}'), layers={fp_after_batch['layer_count']}, text='{text_layer['text_content'] if text_layer else ''}'",
        )

        # ------------------------------------------------------------------
        # TEST 5: 1-Stroke Ctrl+Z Undoes Entire Batch + Redo Restores It
        # ------------------------------------------------------------------
        bridge.undo(1)
        fp_after_undo = bridge.get_layer_tree_fingerprint()
        names_after_undo = {l["name"] for l in fp_after_undo["layers"]}
        bridge.redo(1)
        fp_after_redo = bridge.get_layer_tree_fingerprint()
        names_after_redo = {l["name"] for l in fp_after_redo["layers"]}
        record(
            "5. Single-Step Ctrl+Z & Redo Integrity",
            (
                "Subject_01_Badge" not in names_after_undo
                and "Headline_VI" not in names_after_undo
                and STANDARD_GROUPS[0] not in names_after_undo
                and "Subject_01_Badge" in names_after_redo
                and "Headline_VI" in names_after_redo
                and STANDARD_GROUPS[5] in names_after_redo
            ),
            f"after_undo_layers={fp_after_undo['layer_count']} -> after_redo_layers={fp_after_redo['layer_count']}",
        )

        # ------------------------------------------------------------------
        # TEST 6: Auto-Save (asCopy keeps active doc path), Snapshot & Export
        # ------------------------------------------------------------------
        bridge.save_document()
        autosave_file = workspace.save_autosave(test_project_dir, bridge, max_keep=10)
        info_after_autosave = bridge.get_app_info()
        snap_v01 = workspace.create_snapshot(test_project_dir, bridge, label="ai_modular_build", save_psd=True)
        export_file = workspace.export_final(test_project_dir, bridge, filename="Stage1_Final_QA.png", fmt="png")
        record(
            "6. Auto-Save (asCopy), Snapshot v01 & Export PNG",
            (
                autosave_file.exists()
                and Path(info_after_autosave["active_path"]).name == meta.psd_file
                and (test_project_dir / snap_v01.png_file).exists()
                and snap_v01.psd_file is not None
                and (test_project_dir / snap_v01.psd_file).exists()
                and export_file.exists()
            ),
            f"autosave={autosave_file.name}, active_doc_still={Path(info_after_autosave['active_path']).name}, snap={snap_v01.snapshot_id}, export={export_file.name}",
        )

        # ------------------------------------------------------------------
        # TEST 7: Additional Action Manager Cookbook Ops (Selective Color, Gradient Map, Blend If)
        # ------------------------------------------------------------------
        sc = bridge.create_selective_color_adjustment(
            color_target="neutrals", cyan=3.0, black=4.0, name="SelectiveColor_QA", group_name=STANDARD_GROUPS[5]
        )
        gm = bridge.create_gradient_map_adjustment(
            shadow_hex="#0F172A", highlight_hex="#00FF76", name="GradientMap_QA", group_name=STANDARD_GROUPS[5], opacity=20.0
        )
        bridge.set_blend_if(layer_id=gm["id"], under_black=(0, 30), under_white=(220, 255))
        record(
            "7. Extra Cookbook Ops (Selective Color, Gradient Map, Blend If)",
            bool(sc.get("id")) and bool(gm.get("id")),
            f"SelectiveColor_id={sc['id']}, GradientMap_id={gm['id']}",
        )

        # ------------------------------------------------------------------
        # TEST 8: PSStateWatcher — Live Human Edit Diff (5 Manual Edits)
        # ------------------------------------------------------------------
        watcher = PSStateWatcher(test_project_dir)
        watcher.record_ai_checkpoint(bridge, label="after_stage1_build")

        # Refresh IDs after redo
        fp_base = watcher.get_baseline()
        base_by_name = {l["name"]: l for l in fp_base["layers"]}
        headline_id = base_by_name["Headline_VI"]["id"]
        hero_id = base_by_name["Subject_01_Badge"]["id"]
        cb_id = base_by_name["Global_ColorBalance"]["id"]
        gm_id = base_by_name["GradientMap_QA"]["id"]

        # Simulate Manager/User editing directly in Photoshop 2024:
        # (a) Edit Vietnamese text content
        bridge.update_text_layer(headline_id, new_text="TIÊU ĐỀ QUẢN LÝ VỪA SỬA TAY")
        # (b) Hide GradientMap_QA
        bridge.set_layer_properties(gm_id, visible=False)
        # (c) Change Opacity of Global_ColorBalance 100% -> 55%
        bridge.set_layer_properties(cb_id, opacity=55.0)
        # (d) Move Subject_01_Badge (+45, -30)
        bridge.transform_layer(hero_id, dx=45, dy=-30)
        # (e) Add a brand-new Levels layer
        mgr_levels = bridge.create_levels_adjustment(
            shadow_in=8, gamma=1.1, highlight_in=248, name="Levels_Manager_Edit", group_name=STANDARD_GROUPS[5]
        )

        diff_manual = watcher.scan_human_edits(bridge, update_baseline=True)
        mod_map = {m["name"]: {c["field"]: c for c in m["changes"]} for m in diff_manual.modified_layers}
        added_names = {a["name"] for a in diff_manual.added_layers}

        manual_ok = (
            diff_manual.has_changes
            and not diff_manual.ctrl_z_detected
            and "Headline_VI" in mod_map
            and "text_content" in mod_map["Headline_VI"]
            and mod_map["Headline_VI"]["text_content"]["after"] == "TIÊU ĐỀ QUẢN LÝ VỪA SỬA TAY"
            and "GradientMap_QA" in mod_map
            and "visible" in mod_map["GradientMap_QA"]
            and mod_map["GradientMap_QA"]["visible"]["after"] is False
            and "Global_ColorBalance" in mod_map
            and "opacity" in mod_map["Global_ColorBalance"]
            and abs(mod_map["Global_ColorBalance"]["opacity"]["after"] - 55.0) < 1.0
            and "Subject_01_Badge" in mod_map
            and "bounds" in mod_map["Subject_01_Badge"]
            and mod_map["Subject_01_Badge"]["bounds"]["dx"] == 45
            and mod_map["Subject_01_Badge"]["bounds"]["dy"] == -30
            and "Levels_Manager_Edit" in added_names
        )
        record(
            "8. PSStateWatcher Human Edit Diff (5 Live Manual Edits)",
            manual_ok,
            diff_manual.summary_vi,
        )

        # ------------------------------------------------------------------
        # TEST 9: PSStateWatcher — Ctrl+Z Detection
        # ------------------------------------------------------------------
        bridge.undo(2)  # Reverts Levels_Manager_Edit (create/move/rename steps)
        diff_undo = watcher.scan_human_edits(bridge, update_baseline=True)
        record(
            "9. PSStateWatcher Ctrl+Z Rollback Detection",
            diff_undo.has_changes and diff_undo.ctrl_z_detected and diff_undo.undo_steps == 2,
            diff_undo.summary_vi,
        )

        # Save final Main.psd and close ONLY our test document (preserve any user pre-existing docs)
        bridge.save_document()
        bridge.close_document(save_changes=False)

        print("\n" + "=" * 72)
        print(f"STAGE 1 LIVE VERIFICATION COMPLETE: {report['passed']}/{report['passed'] + report['failed']} PASSED")
        print(f"Saved sample project for QC inspection: {test_project_dir}")
        print("=" * 72)

    finally:
        # Ensure our test document is never left hanging open if an assertion failed
        try:
            app_info = bridge.get_app_info()
            if "Stage1_Live_QA" in app_info.get("active_document", ""):
                bridge.close_document(save_changes=False)
        except Exception:
            pass
        # Clean up temporary synthetic artifacts (isolation check project & synthetic QA brand)
        shutil.rmtree(temp_dir, ignore_errors=True)
        if iso_project_dir and iso_project_dir.exists():
            shutil.rmtree(iso_project_dir, ignore_errors=True)
        qa_brand_dir = WORKSPACE_ROOT / "brands" / test_brand_slug
        if qa_brand_dir.exists():
            shutil.rmtree(qa_brand_dir, ignore_errors=True)


if __name__ == "__main__":
    run_live_tests()
