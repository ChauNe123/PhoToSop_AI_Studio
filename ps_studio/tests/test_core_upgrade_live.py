"""System-Wide Live Core Verification Suite (100% Native PS 2024 + gemini-4-neon-medium + Strict Self-QC).

Verifies all 3 core architectural upgrades at the system level on LIVE Adobe Photoshop 2024:
  1. Default `agy` model (`gemini-4-neon-medium`) & Universal Photoshop Invariant Laws in System Prompt.
  2. `ps2024_bridge.py`:
     - Multiline `add_text` & `update_text` normalize `\\r\\n` / `\\n` -> `\\r` (ZERO tofu boxes!).
     - Universal `parent_group` placement across ALL layer-creating ops (`add_text`, `place_smart_object`,
       `select_subject_mask`, `remove_regions`, `curves`, `color_balance`, `solid_color`) with smart
       `[01]..[06]` group matching (ZERO empty stray groups!).
  3. Strict Self-QC Engine (`design_planner.py`):
     - Case 3A: Retry -> mandatory 2nd Visual Verification PASS -> `PASS_AFTER_RETRY` (`round2_verified=True`).
     - Case 3B: Retry -> 2nd Visual Verification FAIL -> mandatory automatic `undo(1)` rollback to clean
       original canvas (`ROLLED_BACK_FAIL`) + honest reply + Tutorial Highlight (`tutorial_steps` active).
     - Case 3C: Round 1 FAIL without auto-fix -> immediate automatic `undo(1)` rollback + Tutorial Highlight.
  4. Real `agy_cli` (`gemini-4-neon-medium`, NO MOCK) live multiline text + `parent_group` + Strict
     Prompt Adherence turn on Photoshop 2024, followed by full clean-up.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.brain_provider import BrainProvider, BrainResponse  # noqa: E402
from ps_studio.design_planner import DesignPlanner, V42_SYSTEM_PROMPT  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge, STANDARD_GROUPS  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI  # noqa: E402


def _make_clean_studio_canvas(path: Path) -> Path:
    w, h = 1080, 1080
    img = Image.new("RGB", (w, h), (22, 32, 48))
    draw = ImageDraw.Draw(img)
    # Clean dark-blue studio gradient + clear central object for native Select Subject + small dot for CAF
    for y in range(h):
        t = y / (h - 1)
        draw.line([(0, y), (w, y)], fill=(int(18 + 20 * t), int(28 + 30 * t), int(46 + 40 * t)))
    # Clear bright central bottle/cylinder subject (easy for native Select Subject)
    draw.rounded_rectangle([380, 320, 700, 920], radius=68, fill=(235, 228, 212), outline=(180, 172, 156), width=5)
    draw.rounded_rectangle([460, 230, 620, 340], radius=24, fill=(212, 165, 68))
    # Small red distractor spot on simple background (valid small CAF target)
    draw.ellipse([860, 780, 930, 850], fill=(220, 40, 40))
    img.save(path, format="PNG")
    return path


class _ScriptedSelfQCBrain(BrainProvider):
    """Deterministic brain stub ONLY for testing Self-QC Round 2 verification & auto-rollback mechanics."""

    def __init__(self, pass1_plan: Dict[str, Any], qc_sequence: List[Dict[str, Any]]) -> None:
        super().__init__(preferred_mode="auto")
        self._pass1_plan = pass1_plan
        self._qc_seq = list(qc_sequence)
        self.qc_calls: List[Dict[str, Any]] = []

    def generate(self, packet: Any) -> BrainResponse:
        return BrainResponse(ok=True, provider="scripted_qc_test", raw_text="{}", parsed_json=dict(self._pass1_plan))

    def generate_visual_qc(self, before_image_path: Any, after_image_path: Any, qc_prompt_text: str) -> BrainResponse:
        idx = len(self.qc_calls)
        self.qc_calls.append(
            {
                "call_index": idx + 1,
                "before": str(before_image_path),
                "after": str(after_image_path),
                "prompt_len": len(qc_prompt_text),
            }
        )
        resp_obj = self._qc_seq[idx] if idx < len(self._qc_seq) else {"verdict": "FAIL", "issues_vi": "Fallback fail"}
        return BrainResponse(ok=True, provider="scripted_qc_test", raw_text="{}", parsed_json=dict(resp_obj))


def main() -> int:
    print("=" * 76)
    print("SYSTEM-WIDE CORE UPGRADE LIVE VERIFICATION (NATIVE PS 2024 + STRICT SELF-QC)")
    print("=" * 76)

    # ------------------------------------------------------------------
    # 1. Default model `gemini-4-neon-medium` & Universal Invariant Laws Audit
    # ------------------------------------------------------------------
    probe = BrainProvider(preferred_mode="auto").probe_providers()
    print(f"[Probe] active_provider={probe.get('active_provider')} | agy_model={probe.get('agy_model')} | ver={probe.get('agy_cli_version')}")
    assert probe.get("active_provider") == "agy_cli", f"FAIL: Expected agy_cli active: {probe}"
    assert probe.get("agy_model") == "gemini-4-neon-medium", f"FAIL: Expected gemini-4-neon-medium default: {probe}"
    for phrase in ("Luật Layer sạch", "Luật giới hạn `Content-Aware Fill`", "Luật Group chuẩn (`parent_group`)", "STRICT PROMPT ADHERENCE"):
        assert phrase in V42_SYSTEM_PROMPT, f"FAIL: Missing invariant law '{phrase}' in System Prompt"
    print("[PASS 1/4] Default model `gemini-4-neon-medium` & Universal Invariant Laws OK")

    bridge = PS2024Bridge(auto_launch=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_core_upgrade_"))
    canvas_png = _make_clean_studio_canvas(tmp_dir / "studio_base.png")
    badge_png = tmp_dir / "small_badge.png"
    Image.new("RGBA", (160, 160), (0, 220, 120, 255)).save(badge_png)
    adhoc_qc_dir = ROOT / "projects" / "_adhoc_qc_audit"
    created_qc_files: List[Path] = []

    try:
        bridge.close_all_documents()
        bridge.open_document(canvas_png)

        # ------------------------------------------------------------------
        # 2. `ps2024_bridge.py`: Multiline \r normalization + Universal `parent_group`
        # ------------------------------------------------------------------
        batch_res = bridge.execute_batch(
            "Core_Upgrade_Text_And_ParentGroup_QA",
            [
                {"op": "ensure_standard_groups"},
                {
                    "op": "remove_regions",
                    "name": "Cleaned_Spot_QA",
                    "parent_group": "[01]",
                    "boxes": [[0.79, 0.72, 0.87, 0.79]],
                    "expand_pct": 0.015,
                    "feather_px": 5.0,
                },
                {
                    "op": "select_subject_mask",
                    "name": "Cutout_In_Group03",
                    "parent_group": "[03]",
                    "duplicate_if_background": True,
                    "hide_background": False,
                    "feather_px": 0.5,
                },
                {
                    "op": "place_smart_object",
                    "file_path": str(badge_png),
                    "name": "Badge_In_Group03",
                    "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                    "x": 80,
                    "y": 80,
                    "width": 120,
                },
                {
                    "op": "add_text",
                    "text": "Dòng một\r\nDòng hai\nDòng ba",
                    "name": "Multiline_Title_QA",
                    "parent_group": "[05]",
                    "x": 540,
                    "y": 140,
                    "font_name": "SegoeUI-Bold",
                    "font_size": 44,
                    "hex_color": "#FFFFFF",
                    "save_as": "txt_qa",
                },
                {
                    "op": "curves",
                    "name": "Curves_In_Group06",
                    "parent_group": "[06]",
                    "points": [[0, 0], [128, 134], [255, 255]],
                    "opacity": 50,
                },
                {
                    "op": "color_balance",
                    "name": "CB_In_Group06",
                    "parent_group": "[06]",
                    "midtones": [2, 0, -2],
                    "opacity": 40,
                },
                {
                    "op": "solid_color",
                    "name": "Solid_In_Group06",
                    "parent_group": "[06]",
                    "hex_color": "#112233",
                    "opacity": 10,
                    "blend_mode": "soft_light",
                },
            ],
        )
        assert batch_res.get("steps_count") == 8, f"FAIL: Expected 8 steps, got {batch_res}"

        fp = bridge.get_layer_tree_fingerprint()
        layers_by_name = {l["name"]: l for l in fp["layers"]}
        groups = [l["name"] for l in fp["layers"] if l.get("is_group")]
        print(f"[Groups] Total groups={len(groups)}: {groups}")
        assert len(groups) == 6, f"FAIL: Duplicate/extra groups created! {groups}"

        txt_lyr = layers_by_name["Multiline_Title_QA"]
        print(f"[Text]   contents={txt_lyr.get('text_content')!r} | parent={txt_lyr.get('parent_name')!r}")
        assert "\n" not in (txt_lyr.get("text_content") or ""), f"FAIL: Raw LF found in Photoshop text: {txt_lyr}"
        assert txt_lyr.get("text_content") == "Dòng một\rDòng hai\rDòng ba", f"FAIL: Expected \\r breaks: {txt_lyr}"
        assert txt_lyr.get("parent_name") == STANDARD_GROUPS[4], f"FAIL: Text not inside [05]: {txt_lyr}"

        # Also test update_text \n -> \r normalization
        bridge.update_text_layer(int(txt_lyr["id"]), new_text="Sửa dòng A\nSửa dòng B\r\nSửa dòng C")
        fp_upd = bridge.get_layer_tree_fingerprint()
        txt_upd = next(l for l in fp_upd["layers"] if l["id"] == txt_lyr["id"])
        assert txt_upd.get("text_content") == "Sửa dòng A\rSửa dòng B\rSửa dòng C", f"FAIL: update_text \\n leak: {txt_upd}"

        # Verify every single created layer landed in its exact target standard group
        assert layers_by_name["Cleaned_Spot_QA"]["parent_name"] == STANDARD_GROUPS[0]
        assert layers_by_name["Cutout_In_Group03"]["parent_name"] == STANDARD_GROUPS[2]
        assert layers_by_name["Cutout_In_Group03"]["has_mask"] is True
        assert layers_by_name["Badge_In_Group03"]["parent_name"] == STANDARD_GROUPS[2]
        assert layers_by_name["Curves_In_Group06"]["parent_name"] == STANDARD_GROUPS[5]
        assert layers_by_name["CB_In_Group06"]["parent_name"] == STANDARD_GROUPS[5]
        assert layers_by_name["Solid_In_Group06"]["parent_name"] == STANDARD_GROUPS[5]
        print("[PASS 2/4] Multiline \\r normalization (add_text + update_text) & Universal parent_group OK")

        # Reset document back to clean single Background for Self-QC tests
        bridge.close_all_documents()
        bridge.open_document(canvas_png)

        # ------------------------------------------------------------------
        # 3. Strict Self-QC Engine Tests (Cases 3A, 3B, 3C — NO blind PASS!)
        # ------------------------------------------------------------------
        # Case 3A: Round 1 RETRY -> executes refined ops -> Round 2 Visual Verification PASS -> PASS_AFTER_RETRY
        brain_3a = _ScriptedSelfQCBrain(
            pass1_plan={
                "mode": "execute",
                "thinking_vi": "Thử kéo sáng mạnh",
                "reply_vi": "Đã kéo sáng.",
                "history_name": "QC3A_Pass1",
                "operations": [{"op": "curves", "name": "QC3A_Curves", "points": [[0, 0], [128, 175], [255, 255]], "opacity": 90}],
            },
            qc_sequence=[
                {
                    "verdict": "RETRY",
                    "score": 5,
                    "issues_vi": "Hơi sáng quá tay, cần giảm nhẹ curves.",
                    "fix_operations": [{"op": "curves", "name": "QC3A_Curves_Soft", "points": [[0, 0], [128, 136], [255, 255]], "opacity": 55}],
                    "fix_reply_vi": "Đã tinh chỉnh lại độ sáng dịu hơn.",
                },
                {
                    "verdict": "PASS",
                    "score": 9,
                    "issues_vi": "Ảnh sau tinh chỉnh đạt chuẩn, tự nhiên.",
                },
            ],
        )
        dp_3a = DesignPlanner(workspace_root=ROOT, brain=brain_3a, enable_self_qc=True)
        res_3a = dp_3a.handle_prompt(bridge, None, "Tăng sáng nhẹ")
        if res_3a.qc_audit:
            for k in ("before_jpg", "after_jpg", "json_path"):
                if res_3a.qc_audit.get(k):
                    created_qc_files.append(Path(res_3a.qc_audit[k]))
        assert len(brain_3a.qc_calls) == 2, f"FAIL 3A: Expected 2 visual QC calls, got {len(brain_3a.qc_calls)}"
        assert res_3a.self_qc_verdict == "PASS_AFTER_RETRY", f"FAIL 3A: Expected PASS_AFTER_RETRY, got {res_3a.self_qc_verdict}"
        assert res_3a.self_qc_detail.get("round2_verified") is True
        fp_3a = bridge.get_layer_tree_fingerprint()
        assert any(l["name"] == "QC3A_Curves_Soft" for l in fp_3a["layers"]), "FAIL 3A: Refined layer missing!"
        bridge.undo(1)  # back to 1 Background layer

        # Case 3B: Round 1 RETRY -> executes refined ops -> Round 2 Visual Verification FAILS -> AUTO-ROLLBACK + Tutorial!
        fp_before_3b = bridge.get_layer_tree_fingerprint()
        count_before_3b = len(fp_before_3b["layers"])
        brain_3b = _ScriptedSelfQCBrain(
            pass1_plan={
                "mode": "execute",
                "thinking_vi": "Thử đặt text đè",
                "reply_vi": "Đã thêm chữ.",
                "history_name": "QC3B_Pass1",
                "operations": [{"op": "add_text", "text": "LỖI ĐÈ CHỮ", "name": "Bad_Overlap_Text", "x": 540, "y": 540}],
            },
            qc_sequence=[
                {
                    "verdict": "RETRY",
                    "score": 3,
                    "issues_vi": "Chữ đè lên chủ thể.",
                    "fix_operations": [{"op": "add_text", "text": "VẪN LỖI ĐÈ", "name": "Still_Bad_Text", "x": 540, "y": 500}],
                },
                {
                    "verdict": "FAIL",
                    "score": 2,
                    "issues_vi": "Sau lần thử thứ 2 chữ vẫn đè lên vật thể trung tâm, cần can thiệp tay.",
                    "tutorial_steps": [{"step": 1, "title": "Di chuyển chữ thủ công", "instruction": "Nhấn V chọn công cụ Move để đặt chữ vào khoảng trống an toàn.", "shortcut": "V", "ui_region": "toolbar_left"}],
                },
            ],
        )
        dp_3b = DesignPlanner(workspace_root=ROOT, brain=brain_3b, enable_self_qc=True)
        res_3b = dp_3b.handle_prompt(bridge, None, "Thêm tiêu đề")
        if res_3b.qc_audit:
            for k in ("before_jpg", "after_jpg", "json_path"):
                if res_3b.qc_audit.get(k):
                    created_qc_files.append(Path(res_3b.qc_audit[k]))
        fp_after_3b = bridge.get_layer_tree_fingerprint()
        print(f"[Case 3B] qc_calls={len(brain_3b.qc_calls)} | verdict={res_3b.self_qc_verdict} | mode={res_3b.mode} | layers={count_before_3b}->{len(fp_after_3b['layers'])} | tut_steps={len(res_3b.tutorial_steps)}")
        assert len(brain_3b.qc_calls) == 2, f"FAIL 3B: Expected 2 visual QC calls, got {len(brain_3b.qc_calls)}"
        assert res_3b.self_qc_verdict == "ROLLED_BACK_FAIL", f"FAIL 3B: Expected ROLLED_BACK_FAIL, got {res_3b.self_qc_verdict}"
        assert res_3b.self_qc_detail.get("rolled_back") is True
        assert len(fp_after_3b["layers"]) == count_before_3b, f"FAIL 3B: Canvas was NOT rolled back cleanly! {fp_after_3b['layers']}"
        assert res_3b.mode == "tutorial" and len(res_3b.tutorial_steps) >= 1, "FAIL 3B: Tutorial Highlight not activated on rollback!"

        # Case 3C: Round 1 FAIL without fix_operations -> Immediate Auto-Rollback + Tutorial Highlight
        brain_3c = _ScriptedSelfQCBrain(
            pass1_plan={
                "mode": "execute",
                "thinking_vi": "Thử CAF vùng phức tạp",
                "reply_vi": "Đã xóa.",
                "history_name": "QC3C_Pass1",
                "operations": [{"op": "solid_color", "name": "QC3C_Bad_Patch", "hex_color": "#FF00FF", "opacity": 50}],
            },
            qc_sequence=[
                {
                    "verdict": "FAIL",
                    "score": 2,
                    "issues_vi": "Vùng nền quá phức tạp, không thể tự xử lý sạch.",
                    "fix_operations": [],
                }
            ],
        )
        dp_3c = DesignPlanner(workspace_root=ROOT, brain=brain_3c, enable_self_qc=True)
        res_3c = dp_3c.handle_prompt(bridge, None, "Xóa vùng lớn")
        if res_3c.qc_audit:
            for k in ("before_jpg", "after_jpg", "json_path"):
                if res_3c.qc_audit.get(k):
                    created_qc_files.append(Path(res_3c.qc_audit[k]))
        fp_after_3c = bridge.get_layer_tree_fingerprint()
        assert res_3c.self_qc_verdict == "ROLLED_BACK_FAIL"
        assert len(fp_after_3c["layers"]) == count_before_3b, f"FAIL 3C: Immediate rollback failed! {fp_after_3c['layers']}"
        assert res_3c.mode == "tutorial" and len(res_3c.tutorial_steps) >= 1
        print("[PASS 3/4] Strict Self-QC (Round 2 Visual Verify + Auto-Rollback + Tutorial Highlight) OK")

        # ------------------------------------------------------------------
        # 4. Real `agy_cli` (`gemini-4-neon-medium`, NO MOCK) Live Turn on PS 2024
        # ------------------------------------------------------------------
        bridge.close_all_documents()
        bridge.open_document(canvas_png)
        bridge.execute_batch("Init_Std_Groups", [{"op": "ensure_standard_groups"}])

        api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)
        api.new_chat()
        live_prompt = (
            "Thêm 1 dòng tiêu đề gồm 2 dòng chữ 'KHUYẾN MÃI\nMÙA HÈ' màu trắng ở vùng trên ảnh "
            "và đặt gọn trong group [05] TYPOGRAPHY & BADGES. Chỉ thêm chữ, tuyệt đối không đổi màu nền."
        )
        print(f"\n[Live AI] Model=gemini-4-neon-medium | Prompt: {live_prompt}")
        live_res = api.send_prompt(live_prompt)
        if live_res.get("qc_audit"):
            for k in ("before_jpg", "after_jpg", "json_path"):
                if live_res["qc_audit"].get(k):
                    created_qc_files.append(Path(live_res["qc_audit"][k]))

        ops_live = (live_res.get("plan_json") or {}).get("operations") or []
        op_names_live = [o.get("op") for o in ops_live if isinstance(o, dict)]
        print(f"          ok={live_res.get('ok')} | mode={live_res.get('mode')} | provider={live_res.get('provider_used')}")
        print(f"          ops={op_names_live} | self_qc={live_res.get('self_qc_verdict')} | elapsed={live_res.get('elapsed_sec')}s")

        assert live_res.get("ok") is True, f"FAIL 4: Live turn failed: {live_res}"
        assert live_res.get("provider_used") == "agy_cli", f"FAIL 4: Expected agy_cli, got {live_res.get('provider_used')}"
        assert "add_text" in op_names_live, f"FAIL 4: Missing add_text op: {ops_live}"
        banned_color = {"curves", "levels", "exposure", "color_balance", "hue_saturation", "photo_filter"}
        assert not (set(op_names_live) & banned_color), f"FAIL 4: Violated Strict Prompt Adherence: {op_names_live}"

        fp_live = bridge.get_layer_tree_fingerprint()
        text_layers = [l for l in fp_live["layers"] if l.get("kind") == "LayerKind.TEXT"]
        assert text_layers, f"FAIL 4: No TEXT layer created on canvas! {fp_live['layers']}"
        t_live = text_layers[0]
        print(f"          Live Text Layer: name={t_live['name']!r} | parent={t_live['parent_name']!r} | contents={t_live['text_content']!r}")
        assert t_live.get("parent_name") == STANDARD_GROUPS[4], f"FAIL 4: Text not in [05]: {t_live}"
        assert "\n" not in (t_live.get("text_content") or ""), f"FAIL 4: Raw \\n tofu bug in live text: {t_live}"
        assert "\r" in (t_live.get("text_content") or ""), f"FAIL 4: Expected multiline \\r in live text: {t_live}"
        assert live_res.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY")
        print("[PASS 4/4] Real `agy_cli` (gemini-4-neon-medium) Multiline Text + parent_group + Strict Adherence OK")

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

    print("=" * 76)
    print("ALL 4/4 SYSTEM-WIDE CORE UPGRADE LIVE TESTS PASSED 100%!")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
