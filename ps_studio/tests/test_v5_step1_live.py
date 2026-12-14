"""Live Verification Suite for V5.0 Step 1 on Adobe Photoshop 2024 Local.

100% general-purpose verification (zero hardcoded project/brand/layer names):
  1. `AssetFolderScanner` (READ-ONLY): extracts Windows folder paths from prompts,
     recursively scans up to 3 levels (`.png`, `.jpg`, `.svg`, `.txt`), reads `W×H`,
     skips depth > 3, and leaves the external directory 100% untouched.
  2. Native Photoshop 2024 ops in ONE `suspendHistory()` batch + `1x Ctrl+Z` undo:
     - `create_gradient_fill` (`linear` & `radial`, stops + `parent_group`)
     - `add_shape_layer` (`rectangle`, `rounded_rect`, `ellipse`, `line` + `parent_group`)
     - `transform_layer` (`angle`, `skew_x`, `skew_y`, `scale_x/y`, `dx/dy`, and `perspective_corners`)
     - Verifies `1x bridge.undo(1)` cleanly reverts the entire batch.
  3. `export_deliverables`:
     - Saves Master `.psd` + exports `.png`, `.jpg` + `_report.json` strictly inside
       `D:\\PhoToSop_AI_Studio\\projects\\<TenProject>\\` (NEVER writing to external folders!).
     - Automatically hides `00_REFERENCE` during PNG/JPG export while preserving original
       visibility in the live Photoshop document.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.asset_folder_scanner import AssetFolderScanner  # noqa: E402
from ps_studio.design_planner import SUPPORTED_BATCH_OPS  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge, STANDARD_GROUPS  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI  # noqa: E402


def main() -> int:
    print("=" * 76)
    print("V5.0 STEP 1 LIVE VERIFICATION — READ-ONLY SCANNER + 4 NATIVE PS 2024 TOOLS")
    print("=" * 76)

    # Confirm all 4 new/upgraded ops registered in SUPPORTED_BATCH_OPS
    for op_name in ("transform_layer", "create_gradient_fill", "add_shape_layer", "export_deliverables"):
        assert op_name in SUPPORTED_BATCH_OPS, f"FAIL: {op_name} missing from SUPPORTED_BATCH_OPS"

    tmp_root = Path(tempfile.mkdtemp(prefix="ps_v5_step1_"))
    ref_dir = tmp_root / "Ref Assets 2026"
    (ref_dir / "icons" / "sub2" / "sub3").mkdir(parents=True, exist_ok=True)
    (ref_dir / "icons" / "sub2" / "sub3" / "too_deep_level4").mkdir(parents=True, exist_ok=True)

    # Populate sample assets at depths 0..4
    Image.new("RGBA", (320, 240), (0, 200, 120, 255)).save(ref_dir / "hero_alpha.png")
    Image.new("RGB", (640, 480), (40, 60, 90)).save(ref_dir / "icons" / "backdrop.jpg")
    (ref_dir / "icons" / "sub2" / "badge.svg").write_text("<svg width='64' height='64'></svg>", encoding="utf-8")
    (ref_dir / "brief.txt").write_text("Tiêu đề chính: Chiến dịch Mùa Hè 2026", encoding="utf-8")
    Image.new("RGB", (100, 100), (255, 0, 0)).save(ref_dir / "icons" / "sub2" / "sub3" / "depth3_ok.png")
    Image.new("RGB", (100, 100), (0, 0, 255)).save(
        ref_dir / "icons" / "sub2" / "sub3" / "too_deep_level4" / "depth4_skip.png"
    )

    before_snapshot = sorted((str(p), p.stat().st_mtime_ns) for p in ref_dir.rglob("*") if p.is_file())

    # ------------------------------------------------------------------
    # 1. AssetFolderScanner (READ-ONLY)
    # ------------------------------------------------------------------
    scanner = AssetFolderScanner(max_depth=3)
    prompt = f'Dùng ảnh và brief trong thư mục "{ref_dir}" để dựng layout mới.'
    scan_res = scanner.scan_prompt(prompt)
    assert scan_res["folder_count"] == 1, f"FAIL: Expected 1 folder detected: {scan_res}"
    scanned_files = {f["name"]: f for f in scan_res["folders"][0]["files"]}
    print(f"[Scanner] Detected {len(scanned_files)} files (max_depth=3): {sorted(scanned_files.keys())}")
    assert "hero_alpha.png" in scanned_files
    assert scanned_files["hero_alpha.png"]["width"] == 320 and scanned_files["hero_alpha.png"]["height"] == 240
    assert scanned_files["hero_alpha.png"].get("has_alpha") is True
    assert "backdrop.jpg" in scanned_files and scanned_files["backdrop.jpg"]["width"] == 640
    assert "badge.svg" in scanned_files and scanned_files["badge.svg"]["kind"] == "vector"
    assert "brief.txt" in scanned_files and "Mùa Hè 2026" in scanned_files["brief.txt"]["preview"]
    assert "depth3_ok.png" in scanned_files, "FAIL: Depth-3 file should be included!"
    assert "depth4_skip.png" not in scanned_files, "FAIL: Depth-4 file should be excluded!"

    ctx_txt = AssetFolderScanner.format_prompt_context(scan_res)
    assert "READ-ONLY" in ctx_txt and "hero_alpha.png" in ctx_txt
    after_snapshot = sorted((str(p), p.stat().st_mtime_ns) for p in ref_dir.rglob("*") if p.is_file())
    assert before_snapshot == after_snapshot, "FAIL: Scanner modified external folder!"
    print("[PASS 1/4] AssetFolderScanner (auto-detect + depth<=3 + WxH + 100% READ-ONLY) OK")

    # ------------------------------------------------------------------
    # 2. Live Photoshop 2024: Gradient Fill + Shape Layers + Transform (Rotate/Skew/Perspective) + 1x Undo
    # ------------------------------------------------------------------
    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)
    project_dir: Path | None = None

    try:
        bridge.close_all_documents()
        bridge.create_document("V5_Step1_Batch_QA", 1080, 1080, 72)
        fp_init = bridge.get_layer_tree_fingerprint()
        init_count = len(fp_init["layers"])

        batch_res = bridge.execute_batch(
            "V5_Step1_All_Native_Tools",
            [
                {"op": "ensure_standard_groups"},
                {
                    "op": "create_gradient_fill",
                    "name": "BG_Linear_Grad_QA",
                    "gradient_type": "linear",
                    "angle": 135,
                    "stops": [
                        {"pos": 0, "hex": "#0F172A", "opacity": 100},
                        {"pos": 50, "hex": "#1E3A5F", "opacity": 100},
                        {"pos": 100, "hex": "#0B111A", "opacity": 100},
                    ],
                    "parent_group": "[01]",
                    "opacity": 100,
                },
                {
                    "op": "create_gradient_fill",
                    "name": "Glow_Radial_Grad_QA",
                    "gradient_type": "radial",
                    "angle": 0,
                    "stops": [
                        {"pos": 0, "hex": "#38BDF8", "opacity": 70},
                        {"pos": 100, "hex": "#0F172A", "opacity": 0},
                    ],
                    "parent_group": "[04]",
                    "blend_mode": "screen",
                    "opacity": 65,
                },
                {
                    "op": "add_shape_layer",
                    "shape": "rectangle",
                    "name": "Shape_Rect_QA",
                    "x": 80,
                    "y": 100,
                    "width": 320,
                    "height": 120,
                    "hex_color": "#F59E0B",
                    "parent_group": "[05]",
                    "save_as": "rect_sh",
                },
                {
                    "op": "add_shape_layer",
                    "shape": "rounded_rect",
                    "name": "Shape_Rounded_QA",
                    "x": 120,
                    "y": 280,
                    "width": 360,
                    "height": 96,
                    "corner_radius": 24,
                    "hex_color": "#10B981",
                    "parent_group": "[05]",
                    "save_as": "rounded_sh",
                },
                {
                    "op": "add_shape_layer",
                    "shape": "ellipse",
                    "name": "Shape_Ellipse_QA",
                    "x": 620,
                    "y": 120,
                    "width": 180,
                    "height": 180,
                    "hex_color": "#38BDF8",
                    "parent_group": "[05]",
                },
                {
                    "op": "add_shape_layer",
                    "shape": "line",
                    "name": "Shape_Accent_Line_QA",
                    "x": 120,
                    "y": 430,
                    "width": 420,
                    "thickness": 10,
                    "angle": -4,
                    "hex_color": "#FFFFFF",
                    "parent_group": "[05]",
                },
                # Transform #1: Rotate + Skew + Scale + Offset on Shape_Rounded_QA
                {
                    "op": "transform_layer",
                    "target_ref": "rounded_sh",
                    "dx": 30,
                    "dy": -15,
                    "scale_x": 108,
                    "scale_y": 96,
                    "angle": 8,
                    "skew_x": 10,
                    "skew_y": -3,
                },
                # Transform #2: 4-corner perspective warp on Shape_Rect_QA
                {
                    "op": "transform_layer",
                    "target_ref": "rect_sh",
                    "perspective_corners": [[140, 560], [580, 600], [640, 880], [100, 840]],
                },
            ],
        )
        assert batch_res["steps_count"] == 9, f"FAIL: Expected 9 steps, got {batch_res}"

        fp_after = bridge.get_layer_tree_fingerprint()
        by_name = {l["name"]: l for l in fp_after["layers"]}
        print(f"[Batch]   Created layers: {[n for n in by_name if n.endswith('_QA')]}")

        assert by_name["BG_Linear_Grad_QA"]["kind"] == "LayerKind.GRADIENTFILL"
        assert by_name["BG_Linear_Grad_QA"]["parent_name"] == STANDARD_GROUPS[0]
        assert by_name["Glow_Radial_Grad_QA"]["kind"] == "LayerKind.GRADIENTFILL"
        assert by_name["Glow_Radial_Grad_QA"]["parent_name"] == STANDARD_GROUPS[3]

        for sh_name in ("Shape_Rect_QA", "Shape_Rounded_QA", "Shape_Ellipse_QA", "Shape_Accent_Line_QA"):
            assert sh_name in by_name, f"FAIL: Missing shape layer {sh_name}"
            assert by_name[sh_name]["parent_name"] == STANDARD_GROUPS[4], f"FAIL: {sh_name} not in [05]!"

        # Verify skew + rotate changed Shape_Rounded_QA bounds away from [120, 280, 480, 376]
        rb = by_name["Shape_Rounded_QA"]["bounds"]
        print(f"[Trnf 1]  Shape_Rounded_QA bounds after rotate+skew: {rb}")
        assert rb != [120, 280, 480, 376], f"FAIL: rotate+skew did not transform layer: {rb}"

        # Verify 4-corner perspective warp hit exact quad bounding box [100, 560, 640, 880]
        pb = by_name["Shape_Rect_QA"]["bounds"]
        print(f"[Trnf 2]  Shape_Rect_QA bounds after 4-corner perspective: {pb} (expected ~[100, 560, 640, 880])")
        assert abs(pb[0] - 100) <= 4 and abs(pb[1] - 560) <= 4 and abs(pb[2] - 640) <= 4 and abs(pb[3] - 880) <= 4, (
            f"FAIL: perspective_corners mismatch: {pb}"
        )
        print("[PASS 2/4] create_gradient_fill + add_shape_layer (4 shapes) + transform_layer (rotate/skew/perspective) OK")

        # Verify 1x Ctrl+Z cleanly undoes ALL 9 operations in one shot!
        bridge.undo(1)
        fp_undo = bridge.get_layer_tree_fingerprint()
        print(f"[Undo 1x] Layers after 1x undo(1): {len(fp_undo['layers'])} (initial was {init_count})")
        assert len(fp_undo["layers"]) == init_count, f"FAIL: 1x undo did not revert cleanly: {fp_undo['layers']}"
        print("[PASS 3/4] 1x Ctrl+Z cleanly reverted entire V5 Step 1 batch OK")

        # ------------------------------------------------------------------
        # 3. `export_deliverables` Centralized Inside `projects/<TenProject>/` + Auto-Hide `00_REFERENCE`
        # ------------------------------------------------------------------
        bridge.close_all_documents()
        created = api.create_project(name="V5_Step1_Deliverables_QA", preset="square")
        assert created.get("ok"), f"FAIL: create_project failed: {created}"
        project_dir = Path(created["project"]["project_dir"]).resolve()

        # Build clean dark-blue canvas + a bright magenta 00_REFERENCE layer on top!
        bridge.execute_batch(
            "Build_Deliverable_Scene",
            [
                {
                    "op": "create_gradient_fill",
                    "name": "Clean_BG_Grad",
                    "gradient_type": "linear",
                    "angle": 90,
                    "stops": [{"pos": 0, "hex": "#0F172A", "opacity": 100}, {"pos": 100, "hex": "#1E293B", "opacity": 100}],
                    "parent_group": "[01]",
                },
                {
                    "op": "solid_color",
                    "name": "Ref_Magenta_Overlay",
                    "hex_color": "#FF00FF",
                    "parent_group": "00_REFERENCE",
                    "opacity": 100,
                },
            ],
        )

        # Call export_deliverables via execute_batch (also verifies batch export integration!)
        exp_batch = bridge.execute_batch(
            "Export_All_Deliverables",
            [
                {
                    "op": "export_deliverables",
                    "project_dir": str(project_dir),
                    "stem": "Final_Campaign_QA",
                    "hide_reference_layers": True,
                    "save_psd": True,
                    "export_png": True,
                    "export_jpg": True,
                    "write_report": True,
                }
            ],
        )
        deliv = exp_batch["deliverables"]
        print(f"[Export]  deliverables={deliv}")
        assert deliv["ok"] is True

        # Verify ALL files live strictly inside `projects/<TenProject>/`
        psd_p = Path(deliv["psd_path"]).resolve()
        png_p = Path(deliv["png_path"]).resolve()
        jpg_p = Path(deliv["jpg_path"]).resolve()
        rep_p = Path(deliv["report_path"]).resolve()
        for fpath in (psd_p, png_p, jpg_p, rep_p):
            assert fpath.exists() and fpath.stat().st_size > 0, f"FAIL: Missing deliverable: {fpath}"
            assert str(fpath).lower().startswith(str(project_dir).lower()), (
                f"FAIL: Deliverable escaped project_dir! {fpath} not in {project_dir}"
            )
        assert "00_REFERENCE" in deliv["hidden_reference_layers"], (
            f"FAIL: 00_REFERENCE was not auto-hidden: {deliv['hidden_reference_layers']}"
        )

        # Verify exported PNG does NOT contain the hidden magenta 00_REFERENCE layer!
        png_rgb = np.asarray(Image.open(png_p).convert("RGB"))
        mean_rgb = png_rgb.mean(axis=(0, 1))
        print(f"[Export]  Exported PNG mean RGB (00_REFERENCE hidden): {mean_rgb.round(1)}")
        assert mean_rgb[0] < 60 and mean_rgb[2] < 90, f"FAIL: Magenta 00_REFERENCE leaked into PNG! mean={mean_rgb}"

        # Verify live Photoshop document STILL has 00_REFERENCE visible (not destructively altered!)
        fp_post_exp = bridge.get_layer_tree_fingerprint()
        ref_grp = next((l for l in fp_post_exp["layers"] if l["name"] == "00_REFERENCE"), None)
        assert ref_grp and ref_grp.get("visible") is True, f"FAIL: 00_REFERENCE visibility altered on live doc: {ref_grp}"

        # Verify report JSON parses cleanly
        rep_data = json.loads(rep_p.read_text(encoding="utf-8"))
        assert rep_data["ok"] is True and rep_data["psd_path"] == str(psd_p)

        # Verify external ref_dir STILL 100% untouched (0 files written there!)
        final_ref_snap = sorted((str(p), p.stat().st_mtime_ns) for p in ref_dir.rglob("*") if p.is_file())
        assert final_ref_snap == before_snapshot, "FAIL: External ref_dir was modified!"
        print("[PASS 4/4] export_deliverables (.psd/.png/.jpg/report inside projects/ + auto-hide 00_REFERENCE) OK")

    finally:
        if project_dir and project_dir.exists():
            try:
                api.delete_project(str(project_dir))
            except Exception:
                pass
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        shutil.rmtree(tmp_root, ignore_errors=True)

    leftover = [p.name for p in (ROOT / "projects").iterdir() if p.is_dir() and "V5_Step1" in p.name]
    assert not leftover, f"FAIL: Leftover QA project: {leftover}"
    print("=" * 76)
    print("ALL 4/4 V5.0 STEP 1 LIVE VERIFICATION TESTS PASSED 100%!")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
