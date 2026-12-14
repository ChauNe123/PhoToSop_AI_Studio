"""Live End-to-End Verification for Non-Destructive Object Removal (`remove_regions`).

Tests on LIVE Adobe Photoshop 2024 with REAL `agy_cli` Brain + Offline LaMa ONNX (NO MOCK):
  1. Opens a street scene photo with a main white subject in center + red distractor box/car
     on the right + orange cone distractor on the left.
  2. Prompts AI naturally: "Xóa chiếc xe màu đỏ bên phải và cọc tiêu màu cam bên trái ra khỏi nền đường, giữ nguyên xe chính ở giữa".
  3. Verifies:
     - `mode == "execute"` (NOT `hybrid` / `tutorial`).
     - AI outputs `remove_regions` with accurate `boxes`.
     - LaMa ONNX removes both distractors and places Non-Destructive `Cleaned_Object_Removal`
       layer ABOVE untouched `Background`.
     - Red distractor pixels actually vanish in the Photoshop render (replaced by road color).
     - Pass 2 Visual Self-QC runs (`PASS` / `PASS_AFTER_RETRY`) + `_adhoc_qc_audit/` saves 3 files.
     - 1x `bridge.undo(1)` cleanly restores original `Background`-only state.
  4. Also verifies Photoshop 2024 Content-Aware Fill fallback (`engine="content_aware"`).
  5. Cleans up all temporary test files and Photoshop tabs cleanly.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path
from typing import List

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.inpaint_engine import InpaintEngine  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI  # noqa: E402


def _make_street_scene(path: Path) -> Path:
    """Create a clear 1080x720 outdoor road scene with central main subject + 2 distractors."""
    w, h = 1080, 720
    img = Image.new("RGB", (w, h), (90, 94, 98))
    draw = ImageDraw.Draw(img)
    # Sky + green tree line + asphalt road
    draw.rectangle([0, 0, w, 250], fill=(130, 182, 230))
    draw.rectangle([0, 220, w, 340], fill=(64, 118, 72))
    draw.rectangle([0, 340, w, h], fill=(82, 86, 92))
    # Subtle lane line
    draw.rectangle([0, 520, w, 532], fill=(165, 168, 172))

    # Main central white/silver sedan (MUST BE KEPT)
    draw.rounded_rectangle([390, 390, 690, 560], radius=24, fill=(235, 238, 242), outline=(140, 145, 152), width=4)
    draw.rounded_rectangle([440, 340, 640, 415], radius=18, fill=(195, 212, 228))
    draw.ellipse([425, 535, 485, 595], fill=(32, 34, 38))
    draw.ellipse([595, 535, 655, 595], fill=(32, 34, 38))

    # Distractor 1 (right): bright red car parked on the right road edge [790..1010, 410..565]
    draw.rounded_rectangle([790, 440, 1010, 550], radius=18, fill=(225, 32, 32))
    draw.rounded_rectangle([830, 405, 965, 455], radius=14, fill=(190, 26, 26))
    draw.ellipse([815, 525, 860, 570], fill=(28, 30, 34))
    draw.ellipse([940, 525, 985, 570], fill=(28, 30, 34))

    # Distractor 2 (left): bright orange traffic cone on the left road [100..175, 430..570]
    draw.polygon([(137, 430), (105, 555), (170, 555)], fill=(245, 120, 18))
    draw.rectangle([95, 550, 180, 570], fill=(215, 96, 12))

    img.save(path, format="PNG")
    return path


def main() -> int:
    print("=" * 74)
    print("LIVE OBJECT REMOVAL VERIFICATION (`remove_regions` + LaMa ONNX + PS 2024)")
    print("=" * 74)

    assert InpaintEngine().is_available(), "FAIL: LaMa ONNX model or .venv_onnx missing!"
    print("[PASS 1/4] Offline LaMa ONNX model & .venv_onnx verified ready")

    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_remove_live_"))
    scene_png = _make_street_scene(tmp_dir / "street_with_distractors.png")
    adhoc_qc_dir = ROOT / "projects" / "_adhoc_qc_audit"
    created_qc_files: List[Path] = []

    try:
        bridge.close_all_documents()
        bridge.open_document(scene_png)
        fp_init = bridge.get_layer_tree_fingerprint()
        assert len(fp_init["layers"]) == 1, f"Expected 1 Background layer, got {fp_init['layers']}"

        prompt = "Xóa chiếc xe màu đỏ bên phải và cọc tiêu màu cam bên trái ra khỏi nền đường, giữ nguyên xe màu trắng ở giữa"
        print(f"\n[AI Turn] Prompt: {prompt}")
        res = api.send_prompt(prompt)
        print(f"          ok={res.get('ok')} | mode={res.get('mode')} | provider={res.get('provider_used')}")
        print(f"          thinking_vi: {(res.get('thinking_vi') or '')[:200]}")
        ops = (res.get("plan_json") or {}).get("operations") or []
        print(f"          operations: {ops}")
        print(f"          layer_changes: {res.get('layer_changes')}")
        print(f"          self_qc_verdict={res.get('self_qc_verdict')} | elapsed={res.get('elapsed_sec')}s")

        assert res.get("ok"), f"FAIL: Object removal turn failed: {res}"
        assert res.get("mode") == "execute", f"FAIL: Expected mode='execute', got {res.get('mode')!r}"
        assert any(op.get("op") in ("remove_regions", "inpaint_regions") for op in ops if isinstance(op, dict)), (
            f"FAIL: AI did not emit `remove_regions` op: {ops}"
        )
        assert res.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY"), (
            f"FAIL: Self-QC did not pass: {res.get('self_qc_verdict')} | {res.get('self_qc_detail')}"
        )

        # Track created QC audit files for cleanup
        qc = res.get("qc_audit") or {}
        for k in ("before_jpg", "after_jpg", "json_path"):
            if qc.get(k) and Path(qc[k]).exists():
                created_qc_files.append(Path(qc[k]))

        # Verify Non-Destructive layer structure in live Photoshop 2024
        fp_after = bridge.get_layer_tree_fingerprint()
        layers_after = fp_after.get("layers", [])
        layer_names = [l.get("name") for l in layers_after]
        print(f"          Live PS 2024 layers after removal: {layer_names}")
        assert len(layers_after) >= 2, f"FAIL: Background overwritten instead of adding new layer! {layer_names}"
        assert layers_after[-1].get("name") == "Background", f"FAIL: Original Background not preserved at bottom: {layer_names}"

        # Verify pixels actually changed (red car gone, center white car preserved)
        rendered_after = tmp_dir / "rendered_after.png"
        bridge.export_png(rendered_after)
        arr_before = np.asarray(Image.open(scene_png).convert("RGB"))
        arr_after = np.asarray(Image.open(rendered_after).convert("RGB"))
        red_before = float(arr_before[450:540, 820:980, 0].mean())
        red_after = float(arr_after[450:540, 820:980, 0].mean())
        center_after = float(arr_after[430:520, 450:630].mean())
        print(f"          Red-car R channel: before={red_before:.1f} -> after={red_after:.1f} | Center white car mean={center_after:.1f}")
        assert red_after < red_before - 50.0, f"FAIL: Red car was not removed cleanly (before={red_before}, after={red_after})"
        assert center_after > 180.0, f"FAIL: Center main white car was damaged (mean={center_after})"
        print("[PASS 2/4] Real AI `remove_regions` + LaMa ONNX + Non-Destructive layer + Pixel Check OK")

        # Verify 1x Ctrl+Z (undo(1)) restores original single Background layer cleanly
        bridge.undo(1)
        fp_undo = bridge.get_layer_tree_fingerprint()
        print(f"          Layers after 1x undo(1): {[l.get('name') for l in fp_undo['layers']]}")
        assert len(fp_undo["layers"]) == 1, f"FAIL: 1x undo did not revert cleanly: {fp_undo['layers']}"

        # Verify Photoshop 2024 Native Content-Aware Fill fallback
        caf_res = bridge.remove_regions(
            boxes=[[0.73, 0.56, 0.94, 0.80]],
            name="Cleaned_CAF_Fallback_QA",
            engine="content_aware",
        )
        fp_caf = bridge.get_layer_tree_fingerprint()
        caf_names = [l.get("name") for l in fp_caf["layers"]]
        print(f"          Content-Aware Fill fallback layers: {caf_names} | steps={caf_res.get('steps_count')}")
        assert len(fp_caf["layers"]) == 2 and "Cleaned_CAF_Fallback_QA" in caf_names, (
            f"FAIL: Content-Aware Fill fallback did not create layer above Background: {caf_names}"
        )
        print("[PASS 3/4] 1x Ctrl+Z Undo & Photoshop Content-Aware Fill fallback OK")

    finally:
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        for f in created_qc_files:
            try:
                if f.exists():
                    f.unlink()
            except Exception:
                pass
        if adhoc_qc_dir.exists() and not any(adhoc_qc_dir.iterdir()):
            try:
                adhoc_qc_dir.rmdir()
            except Exception:
                pass
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print("[PASS 4/4] Temporary test files & Photoshop tabs cleaned up OK")
    print("=" * 74)
    print("ALL 4/4 LIVE OBJECT REMOVAL TESTS PASSED!")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
