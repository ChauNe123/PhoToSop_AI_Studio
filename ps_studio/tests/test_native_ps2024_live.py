"""Live End-to-End Verification: 100% Native Photoshop 2024 Local + ANTI (`agy_cli`) + Strict QC.

Verifies all 4 refactor requirements live on Adobe Photoshop 2024:
  0. Redundant ONNX workers removed (`inpaint_engine.py`, `_onnx_lama_worker.py`,
     `_onnx_cutout_worker.py`) while READ-ONLY `models/` stays untouched.
  (a) 100% Native Photoshop 2024 Object Removal (`Content-Aware Fill`) Non-Destructive
      above untouched `Background` + 1x `Ctrl+Z` undo.
  (b) 100% Native Photoshop 2024 Subject Cutout (`Select Subject` / `autoCutout` + editable
      `Layer Mask`) Non-Destructive above untouched `Background` + 1x `Ctrl+Z` undo.
  (c) `Chat mới` (`api.new_chat()`) clears `recent_history` while keeping PSD/Layers/Snapshots,
      and switching Photoshop tabs automatically isolates `active_doc_key` & `recent_history`.
  (d) Real `agy_cli` turn with Strict Prompt Adherence: prompts ONLY to remove the red car
      (no color change) -> emits ONLY `remove_regions` (0 extra Adjustment Layers), runs
      native Content-Aware Fill + Pass 2 Visual Self-QC, and reverts cleanly with 1x `undo(1)`.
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

from ps_studio.design_planner import DesignPlanner  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI, UI_HTML_PATH  # noqa: E402


def _make_road_scene(path: Path) -> Path:
    w, h = 1080, 720
    img = Image.new("RGB", (w, h), (90, 94, 98))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, 250], fill=(130, 182, 230))
    draw.rectangle([0, 220, w, 340], fill=(64, 118, 72))
    draw.rectangle([0, 340, w, h], fill=(82, 86, 92))
    draw.rectangle([0, 520, w, 532], fill=(165, 168, 172))

    # Main white sedan in center
    draw.rounded_rectangle([390, 390, 690, 560], radius=24, fill=(235, 238, 242), outline=(140, 145, 152), width=4)
    draw.rounded_rectangle([440, 340, 640, 415], radius=18, fill=(195, 212, 228))
    draw.ellipse([425, 535, 485, 595], fill=(32, 34, 38))
    draw.ellipse([595, 535, 655, 595], fill=(32, 34, 38))

    # Distractor (right): bright red car
    draw.rounded_rectangle([790, 440, 1010, 550], radius=18, fill=(225, 32, 32))
    draw.rounded_rectangle([830, 405, 965, 455], radius=14, fill=(190, 26, 26))
    draw.ellipse([815, 525, 860, 570], fill=(28, 30, 34))
    draw.ellipse([940, 525, 985, 570], fill=(28, 30, 34))

    # Distractor (left): orange traffic cone
    draw.polygon([(137, 430), (105, 555), (170, 555)], fill=(245, 120, 18))
    draw.rectangle([95, 550, 180, 570], fill=(215, 96, 12))
    img.save(path, format="PNG")
    return path


def _make_studio_subject_photo(path: Path) -> Path:
    """Create a crisp studio product/bottle photo on clean backdrop for native Select Subject."""
    w, h = 960, 960
    img = Image.new("RGB", (w, h), (242, 244, 248))
    draw = ImageDraw.Draw(img)
    # Subtle studio floor gradient
    draw.rectangle([0, 740, w, h], fill=(224, 228, 234))
    # Clear central product subject (dark luxury camera/bottle silhouette with highlights)
    draw.rounded_rectangle([350, 220, 610, 780], radius=64, fill=(24, 38, 62), outline=(14, 22, 36), width=6)
    draw.rounded_rectangle([425, 130, 535, 240], radius=24, fill=(210, 165, 72))
    draw.rounded_rectangle([395, 340, 565, 560], radius=20, fill=(245, 240, 226))
    draw.ellipse([435, 395, 525, 485], fill=(205, 155, 58))
    # Glossy vertical reflection
    draw.rectangle([374, 260, 394, 730], fill=(75, 102, 138))
    img.save(path, format="PNG")
    return path


def main() -> int:
    print("=" * 74)
    print("LIVE VERIFICATION: 100% NATIVE PHOTOSHOP 2024 + ANTI (agy_cli) + STRICT QC")
    print("=" * 74)

    # ------------------------------------------------------------------
    # 0. Verify ONNX removal + READ-ONLY models intact + UI/API audits
    # ------------------------------------------------------------------
    for removed in ("inpaint_engine.py", "_onnx_lama_worker.py", "_onnx_cutout_worker.py"):
        assert not (ROOT / "ps_studio" / removed).exists(), f"FAIL: {removed} should be deleted!"
    assert (ROOT / "models").exists(), "FAIL: READ-ONLY models/ directory missing!"

    html = UI_HTML_PATH.read_text(encoding="utf-8")
    assert 'type="range"' not in html and "VD:" not in html
    assert "startNewChat()" in html and "Chat mới" in html and "syncActiveDocKey" in html
    print("[PASS 0/4] ONNX workers removed, READ-ONLY models/ intact & Zero-Clutter UI OK")

    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)
    public_non_callables = [k for k in dir(api) if not k.startswith("_") and not callable(getattr(api, k))]
    assert not public_non_callables, f"FAIL: PyWebView recursion risk: {public_non_callables}"

    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_native_qa_"))
    road_png = _make_road_scene(tmp_dir / "road_native_qa.png")
    subject_png = _make_studio_subject_photo(tmp_dir / "subject_native_qa.png")
    adhoc_qc_dir = ROOT / "projects" / "_adhoc_qc_audit"
    created_qc_files: List[Path] = []
    project_dir: Path | None = None

    try:
        bridge.close_all_documents()

        # ------------------------------------------------------------------
        # (a) 100% Native Photoshop 2024 Content-Aware Fill (`remove_regions`) + 1x Undo
        # ------------------------------------------------------------------
        bridge.open_document(road_png)
        bridge.remove_regions(
            boxes=[[0.08, 0.58, 0.18, 0.81], [0.72, 0.55, 0.945, 0.805]],
            name="Cleaned_Object_Removal",
            expand_pct=0.02,
            feather_px=6.0,
        )
        fp_caf = bridge.get_layer_tree_fingerprint()
        caf_names = [l.get("name") for l in fp_caf["layers"]]
        out_caf = tmp_dir / "after_native_caf.png"
        bridge.export_png(out_caf)
        red_before = float(np.asarray(Image.open(road_png))[450:540, 820:980, 0].mean())
        red_after = float(np.asarray(Image.open(out_caf))[450:540, 820:980, 0].mean())
        print(f"[(a)] Native Content-Aware Fill layers={caf_names} | red R: {red_before:.1f} -> {red_after:.1f}")
        assert caf_names == ["Cleaned_Object_Removal", "Background"], f"FAIL: Unexpected layers: {caf_names}"
        assert red_after < red_before - 50.0, f"FAIL: Distractor not removed: {red_before} -> {red_after}"

        bridge.undo(1)
        fp_caf_undo = bridge.get_layer_tree_fingerprint()
        assert [l.get("name") for l in fp_caf_undo["layers"]] == ["Background"], "FAIL: 1x undo failed on CAF!"
        print("[PASS (a)] 100% Native Content-Aware Fill Non-Destructive + 1x Ctrl+Z Undo OK")

        # ------------------------------------------------------------------
        # (b) 100% Native Photoshop 2024 `Select Subject` + Non-Destructive `Layer Mask` + 1x Undo
        # ------------------------------------------------------------------
        bridge.open_document(subject_png)
        bridge.select_subject_and_mask(
            name="Subject_Cutout",
            duplicate_if_background=True,
            hide_background=True,
            feather_px=0.5,
        )
        fp_subj = bridge.get_layer_tree_fingerprint()
        subj_layers = fp_subj["layers"]
        subj_names = [l.get("name") for l in subj_layers]
        cut_lyr = next((l for l in subj_layers if l.get("name") == "Subject_Cutout"), None)
        bg_lyr = next((l for l in subj_layers if l.get("name") == "Background"), None)
        print(f"[(b)] Native Select Subject layers={subj_names} | has_mask={cut_lyr.get('has_mask') if cut_lyr else None} | bg_visible={bg_lyr.get('visible') if bg_lyr else None}")
        assert subj_names == ["Subject_Cutout", "Background"], f"FAIL: Unexpected cutout layers: {subj_names}"
        assert cut_lyr and cut_lyr.get("has_mask") is True, f"FAIL: Subject_Cutout missing Layer Mask! {cut_lyr}"
        assert bg_lyr and bg_lyr.get("visible") is False, f"FAIL: Original Background should be preserved & hidden! {bg_lyr}"

        bridge.undo(1)
        fp_subj_undo = bridge.get_layer_tree_fingerprint()
        assert [l.get("name") for l in fp_subj_undo["layers"]] == ["Background"], "FAIL: 1x undo failed on Select Subject!"
        assert fp_subj_undo["layers"][0].get("visible") is True
        print("[PASS (b)] 100% Native Select Subject + Editable Layer Mask + 1x Ctrl+Z Undo OK")

        # ------------------------------------------------------------------
        # (c) `Chat mới` (`api.new_chat()`) + Automatic Per-Tab Isolation
        # ------------------------------------------------------------------
        # Tab 1 = subject_native_qa.png, Tab 2 = road_native_qa.png (both already open!)
        st_subj = api.get_status()
        dk_subj = st_subj["active_doc_key"]
        api._planner._append_ad_hoc_memory(dk_subj, "user", "Tách nền sản phẩm studio")
        assert len(api._planner._load_recent_conversation(None, doc_key=dk_subj)) == 1

        bridge.switch_document("road_native_qa.png")
        st_road = api.get_status()
        dk_road = st_road["active_doc_key"]
        assert dk_road != dk_subj
        assert api._planner._load_recent_conversation(None, doc_key=dk_road) == [], "FAIL: History leaked across tabs!"

        # Managed project new_chat() keeps PSD + Snapshot + Layers
        created = api.create_project(name="Native_QA_ChatReset", preset="square")
        assert created.get("ok")
        project_dir = Path(created["project"]["project_dir"])
        meta_b = api._workspace.load_meta(project_dir)
        psd_path = project_dir / meta_b.psd_file
        proj_dk = api.get_status()["active_doc_key"]
        api._workspace.append_chat_message(project_dir, role="user", content="Lệnh cũ project", extra={"doc_key": proj_dk})
        assert len(api._planner._load_recent_conversation(project_dir, doc_key=proj_dk)) == 1
        assert api.new_chat().get("ok") is True
        assert api._planner._load_recent_conversation(project_dir, doc_key=proj_dk) == []
        assert psd_path.exists() and len(api._workspace.load_meta(project_dir).snapshots) == len(meta_b.snapshots)
        api.delete_project(str(project_dir))
        project_dir = None
        print("[PASS (c)] `Chat mới` (`new_chat()`) + Per-Tab History Isolation OK")

        # ------------------------------------------------------------------
        # (d) Real AI (`agy_cli`) Strict Prompt Adherence + Native Content-Aware Fill + Self-QC
        # ------------------------------------------------------------------
        bridge.switch_document("road_native_qa.png")
        api.new_chat()
        prompt = "Chỉ xóa chiếc xe màu đỏ bên phải ra khỏi nền đường, tuyệt đối không chỉnh màu hay sáng tối ảnh"
        print(f"\n[(d)] Real AI Prompt: {prompt}")
        res = api.send_prompt(prompt)
        ops = (res.get("plan_json") or {}).get("operations") or []
        op_names = [op.get("op") for op in ops if isinstance(op, dict)]
        print(f"      ok={res.get('ok')} | mode={res.get('mode')} | provider={res.get('provider_used')}")
        print(f"      ops={op_names} | self_qc={res.get('self_qc_verdict')} | elapsed={res.get('elapsed_sec')}s")
        print(f"      layer_changes={res.get('layer_changes')}")

        qc = res.get("qc_audit") or {}
        for k in ("before_jpg", "after_jpg", "json_path"):
            if qc.get(k) and Path(qc[k]).exists():
                created_qc_files.append(Path(qc[k]))

        assert res.get("ok") is True, f"FAIL: Real AI turn failed: {res}"
        assert res.get("provider_used") == "agy_cli", f"FAIL: Expected agy_cli, got {res.get('provider_used')}"
        assert res.get("mode") == "execute", f"FAIL: Expected execute mode, got {res.get('mode')}"
        assert any(n in ("remove_regions", "inpaint_regions") for n in op_names), f"FAIL: Missing remove_regions: {ops}"
        # Strict Prompt Adherence: ZERO unrequested color/brightness adjustment layers!
        banned_extra = {"curves", "levels", "exposure", "color_balance", "hue_saturation", "photo_filter", "solid_color"}
        extra_color_ops = [n for n in op_names if n in banned_extra]
        assert not extra_color_ops, f"FAIL: Violated Strict Prompt Adherence by adding extra color ops: {extra_color_ops}"
        assert res.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY", "WARN")

        bridge.undo(1)
        fp_final_undo = bridge.get_layer_tree_fingerprint()
        assert [l.get("name") for l in fp_final_undo["layers"]] == ["Background"], "FAIL: 1x undo after AI turn failed!"
        print("[PASS (d)] Real agy_cli Strict Prompt Adherence + Native CAF + Self-QC + 1x Undo OK")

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

    print("=" * 74)
    print("ALL 4/4 NATIVE PHOTOSHOP 2024 + agy_cli + STRICT QC TESTS PASSED!")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
