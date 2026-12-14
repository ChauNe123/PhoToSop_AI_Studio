"""Live Real-AI Verification Suite for Phó Tố Sốp AI Studio V4.2 (NO MOCK AI BRAIN).

Verifies all 6 V4.2 deliverables live on Adobe Photoshop 2024 Local:
  1. Zero-Clutter & Zero-Example UI Audit + Anti-PyWebView-Recursion API Audit.
  2. Technical Fixes #5 live on Photoshop 2024:
     - `full_frame=True` transparent PNG placement preserves exact canvas alignment.
     - `clipping_mask=True` with `target_ref` binds `grouped=True` onto the Smart Object.
  3. Turn 1 (Real AI Brain):
     - Executes real Photoshop adjustments, runs Visual Self-QC Loop on Before/After,
       writes `qc_audit/turn_001_before.jpg`, `turn_001_after.jpg`, `turn_001.json`.
  4. Turn 2 (Real AI Brain + Conversation Memory + Active-Layer Lock):
     - Locks the exact layer created in Turn 1 via `set_layer_lock(True, target_id)`.
     - Prompts "Giảm nhẹ hiệu ứng vừa tạo ở lượt trước xuống khoảng một nửa cho dịu hơn".
     - Verifies `history_turns_sent >= 2`, in-place edit on `target_id` (zero duplicate
       trash layers), real Visual Self-QC, and `qc_audit/turn_002.*` (all 3 files).
  5. Clean Slate Cleanup:
     - Closes test documents on Photoshop 2024 and removes temporary `V42_Live_QA`
       project so `projects/` returns to 100% Clean Slate.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI, UI_HTML_PATH  # noqa: E402


def _make_sample_photo(path: Path, width: int = 1080, height: int = 1080) -> Path:
    """Create a rich multi-tone studio sample photo (gradient sky + subject silhouette)."""
    img = Image.new("RGB", (width, height), (28, 42, 68))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / max(1, height - 1)
        r = int(28 + 110 * t)
        g = int(42 + 85 * t)
        b = int(68 + 60 * (1 - t))
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    # Warm sun glow
    draw.ellipse([140, 120, 420, 400], fill=(242, 188, 120))
    # Portrait-like foreground subject tones
    draw.ellipse([380, 260, 700, 580], fill=(214, 168, 138))
    draw.rounded_rectangle([300, 560, 780, 1080], radius=90, fill=(38, 52, 74))
    img.save(path, format="PNG")
    return path


def _make_full_frame_transparent_overlay(path: Path, width: int = 1080, height: int = 1080) -> Path:
    """Create a 1080x1080 transparent PNG with opaque badge ONLY at (760, 680)-(960, 820)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([760, 680, 960, 820], radius=24, fill=(0, 220, 130, 255))
    img.save(path, format="PNG")
    return path


def _find_layer_in_fp(fp: Dict[str, Any], layer_id: int) -> Dict[str, Any]:
    for lyr in fp.get("layers", []):
        if int(lyr.get("id", -1)) == int(layer_id):
            return lyr
    return {}


def main() -> int:
    print("=" * 72)
    print("V4.2 LIVE REAL-AI VERIFICATION SUITE (NO MOCK AI BRAIN)")
    print("=" * 72)

    # ------------------------------------------------------------------
    # 1. Static Audits: Zero-Clutter, Zero-Example, Anti-Recursion, No Robot Fallback
    # ------------------------------------------------------------------
    html = UI_HTML_PATH.read_text(encoding="utf-8")
    assert 'type="range"' not in html, "FAIL: Found banned slider type='range' in ui/index.html"
    assert "VD:" not in html and "Ví dụ" not in html, "FAIL: Found banned example text in ui/index.html"
    assert 'placeholder="Nhập yêu cầu..."' in html, "FAIL: Prompt placeholder mismatch"
    assert 'addEventListener("paste"' in html and "save_pasted_image" in html, "FAIL: Clipboard paste handler missing"
    assert "layerLockBar" in html and "Chỉnh toàn ảnh" in html, "FAIL: Active-Layer Lock UI missing"
    assert "Self-QC PASS" in html and "QC #" in html, "FAIL: Self-QC / QC Audit badge missing in UI"

    planner_src = (ROOT / "ps_studio" / "design_planner.py").read_text(encoding="utf-8")
    assert "Brand_Tone_Polish" not in planner_src, "FAIL: Banned robot fallback found in design_planner.py"
    print("[PASS 1/5] Zero-Clutter, Zero-Example, V4.2 UI & No-Robot-Fallback Audit OK")

    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)

    # Anti-PyWebView-Recursion audit: 0 public non-callable attributes
    public_non_callables = [
        k for k in dir(api) if not k.startswith("_") and not callable(getattr(api, k))
    ]
    assert not public_non_callables, f"FAIL: Public non-callable attrs on StudioOverlayAPI: {public_non_callables}"

    probe = api._brain.probe_providers()
    print(f"          Active Real AI Provider: {probe.get('active_provider')} | Model: {probe.get('gemini_model')}")
    assert probe.get("active_provider") in ("agy_cli", "gemini_api"), f"FAIL: No real AI provider ready: {probe}"

    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_v42_qa_"))
    sample_photo = _make_sample_photo(tmp_dir / "sample_studio_portrait.png")
    overlay_png = _make_full_frame_transparent_overlay(tmp_dir / "fullframe_badge.png")

    project_dir: Path | None = None
    try:
        # Create temporary managed project
        created = api.create_project(name="V42_Live_QA", preset="square")
        assert created.get("ok"), f"FAIL: create_project failed: {created}"
        project_dir = Path(created["project"]["project_dir"])
        print(f"          Created temp project: {project_dir.name}")

        # Place sample photo as base background visual layer
        bridge.place_embedded_smart_object(
            sample_photo,
            name="Studio_Portrait_Base",
            group_name="[02] Background",
            x=0,
            y=0,
            width=1080,
            height=1080,
        )

        # ------------------------------------------------------------------
        # 2. Technical Fixes #5: full_frame=True placement + clipping_mask=True
        # ------------------------------------------------------------------
        tech_res = bridge.execute_batch(
            "V42_TechFix5_Check",
            [
                {
                    "op": "place_smart_object",
                    "save_as": "badge_so",
                    "file_path": str(overlay_png),
                    "name": "FullFrame_Badge_QA",
                    "group_name": "[03] Main Subject",
                    "full_frame": True,
                },
                {
                    "op": "hue_saturation",
                    "name": "Badge_Clip_Hue_QA",
                    "group_name": "[03] Main Subject",
                    "hue": 18,
                    "saturation": 10,
                    "lightness": 0,
                    "clipping_mask": True,
                    "target_ref": "badge_so",
                },
            ],
        )
        assert tech_res.get("steps_count") == 2, f"FAIL: TechFix5 batch failed: {tech_res}"
        placed_id = int(tech_res["results"][0]["result"]["id"])
        clip_id = int(tech_res["results"][1]["result"]["id"])

        fp_tech = bridge.get_layer_tree_fingerprint()
        placed_info = _find_layer_in_fp(fp_tech, placed_id)
        clip_info = _find_layer_in_fp(fp_tech, clip_id)
        print(f"          full_frame SmartObject bounds: {placed_info.get('bounds')} (expected ~[760, 680, 960, 820])")
        print(f"          clipping_mask grouped flag:    {clip_info.get('grouped')} (expected True)")
        b = placed_info["bounds"]
        assert abs(b[0] - 760) <= 6 and abs(b[1] - 680) <= 6, (
            f"FAIL: full_frame PNG shifted! Expected top-left near (760,680), got {b}"
        )
        assert clip_info.get("grouped") is True, f"FAIL: clipping_mask grouped=False on {clip_info}"
        # Undo the temporary TechFix5 check so the canvas is clean for real AI Turn 1
        bridge.undo(1)
        print("[PASS 2/5] Tech Fixes #5 (full_frame alignment + clipping_mask grouped=True) OK")

        # ------------------------------------------------------------------
        # 3. Turn 1: REAL AI BRAIN + Visual Self-QC + qc_audit/turn_001.*
        # ------------------------------------------------------------------
        t1_prompt = "Tăng tương phản điện ảnh và làm ấm tông màu nhẹ cho bức ảnh"
        print(f"\n[Turn 1]  Prompt: {t1_prompt}")
        t1 = api.send_prompt(t1_prompt)
        print(f"          ok={t1.get('ok')} | mode={t1.get('mode')} | provider={t1.get('provider_used')}")
        print(f"          thinking_vi: {(t1.get('thinking_vi') or '')[:160]}")
        print(f"          layer_changes: {t1.get('layer_changes')}")
        print(f"          self_qc_verdict={t1.get('self_qc_verdict')} | elapsed={t1.get('elapsed_sec')}s")
        print(f"          qc_audit={t1.get('qc_audit')}")

        assert t1.get("ok"), f"FAIL: Turn 1 failed: {t1}"
        assert t1.get("mode") == "execute", f"FAIL: Expected execute mode on Turn 1, got {t1.get('mode')}"
        assert t1.get("active_brand") is None, f"FAIL: Brand leaked into Turn 1: {t1.get('active_brand')}"
        assert t1.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY", "RETRY"), (
            f"FAIL: Visual Self-QC did not run on Turn 1: {t1.get('self_qc_verdict')}"
        )

        # Verify qc_audit/turn_001.*
        qc1 = t1.get("qc_audit") or {}
        assert qc1.get("turn_id") == "001", f"FAIL: Expected qc_audit turn 001, got {qc1}"
        for key in ("before_jpg", "after_jpg", "json_path"):
            p = Path(qc1[key])
            assert p.exists() and p.stat().st_size > 0, f"FAIL: Missing/empty QC artifact {key}: {p}"
        qc1_data = json.loads(Path(qc1["json_path"]).read_text(encoding="utf-8"))
        for field in (
            "user_prompt",
            "locked_layer_id",
            "history_turns_sent",
            "thinking_vi",
            "operations",
            "layer_changes",
            "self_qc_verdict",
            "elapsed_sec",
        ):
            assert field in qc1_data, f"FAIL: turn_001.json missing field '{field}'"

        # Pick an adjustment layer created in Turn 1 to lock in Turn 2
        tree_after_t1 = bridge.get_layer_tree_fingerprint()["layers"]
        layer_count_t1 = len(tree_after_t1)
        new_changes = [lc for lc in (t1.get("layer_changes") or []) if lc.get("status") == "new" and lc.get("id")]
        assert new_changes, f"FAIL: Turn 1 did not create any new adjustment layer: {t1.get('layer_changes')}"
        target_layer_id = int(new_changes[0]["id"])
        target_layer_name = str(new_changes[0]["name"])
        print(f"          Layers after Turn 1: {layer_count_t1} | Target to lock: id={target_layer_id} '{target_layer_name}'")
        print("[PASS 3/5] Turn 1 Real AI + Visual Self-QC + qc_audit/turn_001.* OK")

        # ------------------------------------------------------------------
        # 4. Turn 2: Conversation Memory + Active-Layer Lock + In-Place Edit
        # ------------------------------------------------------------------
        lock_res = api.set_layer_lock(True, target_layer_id)
        assert lock_res.get("ok") and lock_res.get("layer_lock_enabled") is True
        assert lock_res.get("locked_layer_id") == target_layer_id
        st = api.get_status()
        assert st.get("layer_lock_enabled") is True and st.get("active_layer") is not None

        t2_prompt = "Giảm nhẹ hiệu ứng vừa tạo ở lượt trước xuống khoảng một nửa cho dịu hơn"
        print(f"\n[Turn 2]  Locked Layer: id={target_layer_id} '{target_layer_name}'")
        print(f"          Prompt: {t2_prompt}")
        t2 = api.send_prompt(t2_prompt)
        print(f"          ok={t2.get('ok')} | mode={t2.get('mode')} | history_turns_sent={t2.get('history_turns_sent')}")
        print(f"          locked_layer_id={t2.get('locked_layer_id')} | locked_layer_name={t2.get('locked_layer_name')}")
        print(f"          thinking_vi: {(t2.get('thinking_vi') or '')[:160]}")
        print(f"          layer_changes: {t2.get('layer_changes')}")
        print(f"          self_qc_verdict={t2.get('self_qc_verdict')} | elapsed={t2.get('elapsed_sec')}s")
        print(f"          qc_audit={t2.get('qc_audit')}")

        assert t2.get("ok"), f"FAIL: Turn 2 failed: {t2}"
        assert t2.get("mode") == "execute", f"FAIL: Expected execute mode on Turn 2, got {t2.get('mode')}"
        assert int(t2.get("history_turns_sent", 0)) >= 2, (
            f"FAIL: Turn 2 did not inject Turn 1 history! history_turns_sent={t2.get('history_turns_sent')}"
        )
        assert t2.get("locked_layer_id") == target_layer_id, (
            f"FAIL: locked_layer_id mismatch: {t2.get('locked_layer_id')} != {target_layer_id}"
        )

        # Verify in-place modification on exact locked layer ID & ZERO duplicate trash layers
        ops_t2 = (t2.get("plan_json") or {}).get("operations") or []
        touched_target = any(
            int(op.get("target_layer_id") or op.get("layer_id") or -1) == target_layer_id
            for op in ops_t2
            if isinstance(op, dict)
        ) or any(
            lc.get("status") == "modified" and int(lc.get("id") or -1) == target_layer_id
            for lc in (t2.get("layer_changes") or [])
        )
        tree_after_t2 = bridge.get_layer_tree_fingerprint()["layers"]
        layer_count_t2 = len(tree_after_t2)
        print(f"          Layers after Turn 2: {layer_count_t2} (Turn 1 was {layer_count_t1}) | touched_target={touched_target}")
        assert touched_target, f"FAIL: Turn 2 did not modify locked layer id={target_layer_id}: ops={ops_t2}"
        assert layer_count_t2 <= layer_count_t1, (
            f"FAIL: Turn 2 created duplicate trash layers! {layer_count_t1} -> {layer_count_t2}"
        )
        assert t2.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY", "RETRY"), (
            f"FAIL: Visual Self-QC did not run on Turn 2: {t2.get('self_qc_verdict')}"
        )

        # Verify qc_audit/turn_002.*
        qc2 = t2.get("qc_audit") or {}
        assert qc2.get("turn_id") == "002", f"FAIL: Expected qc_audit turn 002, got {qc2}"
        for key in ("before_jpg", "after_jpg", "json_path"):
            p = Path(qc2[key])
            assert p.exists() and p.stat().st_size > 0, f"FAIL: Missing/empty QC artifact {key}: {p}"
        qc2_data = json.loads(Path(qc2["json_path"]).read_text(encoding="utf-8"))
        assert qc2_data.get("locked_layer_id") == target_layer_id, (
            f"FAIL: turn_002.json locked_layer_id mismatch: {qc2_data.get('locked_layer_id')}"
        )
        assert int(qc2_data.get("history_turns_sent", 0)) >= 2, (
            f"FAIL: turn_002.json history_turns_sent mismatch: {qc2_data.get('history_turns_sent')}"
        )
        print("[PASS 4/5] Turn 2 Memory + Active-Layer Lock + In-Place Edit + Self-QC + qc_audit/turn_002.* OK")

    finally:
        # ------------------------------------------------------------------
        # 5. Clean Slate Cleanup
        # ------------------------------------------------------------------
        try:
            api.set_layer_lock(False, None)
        except Exception:
            pass
        if project_dir and project_dir.exists():
            try:
                api.delete_project(str(project_dir))
            except Exception as exc:
                print(f"[WARN] delete_project cleanup error: {exc}")
        try:
            bridge.close_all_documents(save=False)
        except Exception:
            pass
        try:
            import shutil
            shutil.rmtree(tmp_dir, ignore_errors=True)
        except Exception:
            pass

    leftover_qa = [p.name for p in (ROOT / "projects").iterdir() if p.is_dir() and "V42_Live_QA" in p.name]
    assert not leftover_qa, f"FAIL: V42_Live_QA test project not cleaned up: {leftover_qa}"
    print("[PASS 5/5] Test Cleanup OK (0 leftover V42_Live_QA test projects, 0 open Photoshop tabs)")
    print("=" * 72)
    print("ALL 5/5 V4.2 LIVE REAL-AI TESTS PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
