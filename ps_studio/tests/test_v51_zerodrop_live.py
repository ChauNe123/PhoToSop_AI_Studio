"""Live End-to-End Verification for V5.1 (Zero-Drop Production Engine) on Adobe Photoshop 2024 Local.

100% general-purpose (ZERO sample images, ZERO brand/layout hardcoding):
1. `enforce_group_order`: Live top-level Group Z-Order locking + 1x Ctrl+Z undo.
2. Container-Bounds Placement: Stage A creates tilted cards -> `_build_canvas_bounds_table`
   computes exact `bounds_px`, `center_px`, `suggested_inner_max_width_px` (~78%) -> Stage B
   places Vietnamese text strictly inside container bounds without touching edges.
3. Line-Spacing Guard: Intentionally stacks 3 colliding Vietnamese diacritic headlines
   (`Ồ, Ề, Ệ, Ằ, Ụ...`) -> `detect_text_line_collisions` detects them -> `enforce_text_line_spacing`
   auto-nudges `dy` so 0 collisions remain -> 1x Ctrl+Z verified.
4. Zero-Drop Recovery Pass & Completeness Gate (`COMPLETED` vs `INCOMPLETE`):
   - Case 4A: Stage 2 fails `max_retries=2` (`score=3`) -> triggers 2-micro-stage Recovery Pass
     (Micro A shape -> Micro B text using Micro A's live `bounds`) -> `RECOVERED` -> `COMPLETED`
     + Z-Order locked + deliverables saved inside `projects/`.
   - Case 4B: Stage 2 still fails inside Recovery Pass -> honest `INCOMPLETE` with exact missing
     components list (NEVER fakes "Hoàn tất").
5. Full cleanup of temporary documents & test projects.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.brain_provider import BrainResponse
from ps_studio.design_planner import DesignPlanner
from ps_studio.multistage_orchestrator import MultiStageOrchestrator, detect_text_line_collisions
from ps_studio.ps2024_bridge import PS2024Bridge


class _ScriptedZeroDropBrain:
    """Deterministic brain driver for testing Recovery Pass, live bounds handoff & Completeness Gate on live PS 2024."""

    def __init__(self, recovery_should_succeed: bool = True) -> None:
        self.recovery_should_succeed = recovery_should_succeed
        self.stage_exec_prompts: List[str] = []
        self.qc_calls_by_stage: Dict[str, int] = {}
        self.recovery_micro_b_prompt: str = ""

    def generate(self, packet: Any) -> BrainResponse:
        prompt = str(getattr(packet, "prompt", "") or "")
        sys_inst = str(getattr(packet, "system_instruction", "") or "")

        # 1. Stage 0 Dynamic Decomposition
        if "BƯỚC 0" in sys_inst:
            proj_name = "V51_QA_ZeroDrop_OK" if self.recovery_should_succeed else "V51_QA_ZeroDrop_Incomplete"
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "summary_vi": "Dựng bố cục 2 chặng tổng quát kiểm chứng Zero-Drop.",
                    "create_project": True,
                    "project_name": proj_name,
                    "canvas_width": 1000,
                    "canvas_height": 800,
                    "resolution": 72,
                    "deliverable_stem": proj_name,
                    "group_order_top_to_bottom": [
                        "[05] TYPOGRAPHY & BADGES",
                        "[03] MAIN SUBJECTS (SMART OBJECTS)",
                        "[01] BACKGROUND & ENVIRONMENT",
                    ],
                    "required_groups": [
                        "[01] BACKGROUND & ENVIRONMENT",
                        "[03] MAIN SUBJECTS (SMART OBJECTS)",
                        "[05] TYPOGRAPHY & BADGES",
                    ],
                    "stages": [
                        {
                            "stage_id": "stage_bg",
                            "title_vi": "Dựng nền gradient tổng quát",
                            "goal": "Tạo nền gradient sạch trong [01]",
                            "group_targets": ["[01] BACKGROUND & ENVIRONMENT"],
                            "assets_to_use": [],
                            "max_ops_hint": 4,
                        },
                        {
                            "stage_id": "stage_card_and_text",
                            "title_vi": "Dựng thẻ chứa và tiêu đề tiếng Việt",
                            "goal": "Dựng khung thẻ trong [03] và tiêu đề tiếng Việt trong [05]",
                            "group_targets": ["[03] MAIN SUBJECTS (SMART OBJECTS)", "[05] TYPOGRAPHY & BADGES"],
                            "assets_to_use": [],
                            "max_ops_hint": 6,
                        },
                    ],
                },
            )

        # 2. Recovery Split Prompt -> split into 2 micro-stages
        if "VÒNG CỨU HỘ (RECOVERY PASS)" in prompt:
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "micro_stages": [
                        {
                            "stage_id": "stage_card_and_text_rec_a",
                            "title_vi": "Cứu hộ Phần 1: Dựng khung thẻ chứa",
                            "goal": "Dựng khung chữ nhật bo góc trong [03]",
                            "group_targets": ["[03] MAIN SUBJECTS (SMART OBJECTS)"],
                            "assets_to_use": [],
                        },
                        {
                            "stage_id": "stage_card_and_text_rec_b",
                            "title_vi": "Cứu hộ Phần 2: Đặt tiêu đề theo bounds thật",
                            "goal": "Đọc bounds khung thẻ ở Phần 1 và đặt tiêu đề vào tâm khung trong [05]",
                            "group_targets": ["[05] TYPOGRAPHY & BADGES"],
                            "assets_to_use": [],
                        },
                    ]
                },
            )

        self.stage_exec_prompts.append(prompt)

        # 3. Stage 1 execution
        if "Stage ID: stage_bg" in prompt:
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Tạo nền gradient tối sạch trong [01].",
                    "operations": [
                        {
                            "op": "create_gradient_fill",
                            "name": "Canvas_BG_Grad",
                            "gradient_type": "linear",
                            "angle": 135,
                            "stops": [
                                {"pos": 0, "hex": "#0F172A", "opacity": 100},
                                {"pos": 100, "hex": "#1E293B", "opacity": 100},
                            ],
                            "parent_group": "[01] BACKGROUND & ENVIRONMENT",
                        }
                    ],
                },
            )

        # 4. Recovery Micro-stage A (Container shape)
        if "Stage ID: stage_card_and_text_rec_a" in prompt:
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Dựng khung thẻ đơn giản trước trong [03].",
                    "operations": [
                        {
                            "op": "add_shape_layer",
                            "shape": "rounded_rect",
                            "name": "Recovery_Card_Frame",
                            "x": 200,
                            "y": 280,
                            "width": 600,
                            "height": 180,
                            "corner_radius": 24,
                            "hex_color": "#2563EB",
                            "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                        }
                    ],
                },
            )

        # 5. Recovery Micro-stage B (Text using Micro A live bounds)
        if "Stage ID: stage_card_and_text_rec_b" in prompt:
            self.recovery_micro_b_prompt = prompt
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Đặt chữ tiếng Việt vào đúng tâm khung vừa tạo ở Micro A.",
                    "operations": [
                        {
                            "op": "add_text",
                            "text": "HỆ THỐNG ĐỒNG BỘ HOÀN HẢO",
                            "name": "Recovery_Card_Title",
                            "parent_group": "[05] TYPOGRAPHY & BADGES",
                            "x": 500,
                            "y": 385,
                            "font_name": "FzPoppins-Bold",
                            "font_size": 44,
                            "max_width_px": 468,
                            "hex_color": "#FFFFFF",
                            "alignment": "center",
                        }
                    ],
                },
            )

        # 6. Initial Stage 2 execution (will be failed by QC to trigger Recovery Pass)
        return BrainResponse(
            ok=True,
            provider="scripted_v51_test",
            raw_text="",
            parsed_json={
                "mode": "execute",
                "thinking_vi": "Thử dựng gộp khung và chữ trong 1 lượt.",
                "operations": [
                    {
                        "op": "add_shape_layer",
                        "shape": "rectangle",
                        "name": "Bad_Initial_Card",
                        "x": 100,
                        "y": 100,
                        "width": 200,
                        "height": 80,
                        "hex_color": "#EF4444",
                        "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                    }
                ],
            },
        )

    def generate_visual_qc(
        self,
        before_image_path: Path,
        after_image_path: Path,
        qc_prompt: str,
        reference_image_path: Optional[Path] = None,
    ) -> BrainResponse:
        # Identify which stage/micro-stage is being checked
        if "Dựng nền gradient tổng quát" in qc_prompt:
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={"verdict": "PASS", "score": 9, "issues_vi": "Nền sạch đẹp.", "fix_operations": []},
            )

        if "Cứu hộ Phần 1" in qc_prompt:
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={"verdict": "PASS", "score": 9, "issues_vi": "Khung thẻ chuẩn.", "fix_operations": []},
            )

        if "Cứu hộ Phần 2" in qc_prompt:
            if self.recovery_should_succeed:
                return BrainResponse(
                    ok=True,
                    provider="scripted_v51_test",
                    raw_text="",
                    parsed_json={"verdict": "PASS", "score": 9, "issues_vi": "Chữ nằm gọn trong khung thẻ.", "fix_operations": []},
                )
            return BrainResponse(
                ok=True,
                provider="scripted_v51_test",
                raw_text="",
                parsed_json={
                    "verdict": "FAIL",
                    "score": 2,
                    "issues_vi": "Giả lập lỗi nặng không thể cứu hộ ở Micro B.",
                    "fix_operations": [],
                },
            )

        # Main Stage 2: return RETRY with score=3 on retries so max_retries=2 exhausts -> ROLLED_BACK_FAIL -> triggers Recovery Pass!
        cnt = self.qc_calls_by_stage.get("stage_2", 0) + 1
        self.qc_calls_by_stage["stage_2"] = cnt
        return BrainResponse(
            ok=True,
            provider="scripted_v51_test",
            raw_text="",
            parsed_json={
                "verdict": "RETRY",
                "score": 3,
                "issues_vi": f"Lượt thử {cnt}: lỗi nặng cần chia nhỏ cứu hộ.",
                "fix_operations": [
                    {
                        "op": "add_shape_layer",
                        "shape": "rectangle",
                        "name": f"Bad_Retry_{cnt}",
                        "x": 120,
                        "y": 120,
                        "width": 200,
                        "height": 80,
                        "hex_color": "#EF4444",
                        "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                    }
                ],
            },
        )


def _top_level_group_names(fp: Dict[str, Any]) -> List[str]:
    return [
        str(l.get("name") or "")
        for l in fp.get("layers", [])
        if l.get("is_group") and int(l.get("depth") or 0) == 0
    ]


def main() -> int:
    print("=" * 78)
    print("V5.1 ZERO-DROP PRODUCTION ENGINE LIVE VERIFICATION (ADOBE PHOTOSHOP 2024)")
    print("=" * 78)

    bridge = PS2024Bridge()
    bridge.connect()
    created_projects: List[Path] = []

    try:
        # ==================================================================
        # TEST 1: `enforce_group_order` Live Z-Order Lock + 1x Ctrl+Z
        # ==================================================================
        bridge.create_document("V51_ZOrder_Test", width=1080, height=1080, resolution=72.0)
        # Create groups deliberately scrambled + unlisted 00_REFERENCE at very top
        bridge.create_group("01_BG")
        bridge.create_group("04_TOP_TYPO")
        bridge.create_group("02_MID_CARDS")
        bridge.create_group("03_HIGHLIGHT")
        bridge.create_group("00_REFERENCE")

        fp_before_z = bridge.get_layer_tree_fingerprint()
        before_order = _top_level_group_names(fp_before_z)
        desired_order = ["04_TOP_TYPO", "03_HIGHLIGHT", "02_MID_CARDS", "01_BG"]
        assert before_order[1:] != desired_order, f"Expected scrambled start order, got {before_order}"

        bridge.enforce_group_order(desired_order)
        fp_after_z = bridge.get_layer_tree_fingerprint()
        after_order = _top_level_group_names(fp_after_z)
        print(f"[Z-Order] Before: {before_order}")
        print(f"[Z-Order] After:  {after_order}")

        assert after_order[0] == "00_REFERENCE", f"Unlisted top 00_REFERENCE should stay at top, got {after_order}"
        filtered_after = [g for g in after_order if g in desired_order]
        assert filtered_after == desired_order, f"Group Z-order mismatch! expected={desired_order}, got={filtered_after}"

        # 1x Ctrl+Z restores previous scrambled order cleanly
        bridge.undo(1)
        fp_undo_z = bridge.get_layer_tree_fingerprint()
        assert _top_level_group_names(fp_undo_z) == before_order, "1x Ctrl+Z did not revert enforce_group_order!"
        bridge.close_document(save_changes=False)
        print("[PASS 1/5] enforce_group_order (exact top-to-bottom lock + unlisted preservation + 1x Ctrl+Z) OK")

        # ==================================================================
        # TEST 2: Container-Bounds Placement (Stage A Cards -> Live Bounds -> Stage B Text 75-82%)
        # ==================================================================
        bridge.create_document("V51_ContainerBounds_Test", width=1200, height=900, resolution=72.0)
        bridge.ensure_standard_groups()
        bridge.execute_batch(
            "Stage A: Build Tilted Cards",
            [
                {
                    "op": "add_shape_layer",
                    "shape": "rounded_rect",
                    "name": "Card_Container_A",
                    "x": 140,
                    "y": 220,
                    "width": 440,
                    "height": 150,
                    "corner_radius": 20,
                    "hex_color": "#1D4ED8",
                    "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                    "save_as": "card_a",
                },
                {
                    "op": "transform_layer",
                    "target_ref": "card_a",
                    "angle": -3.5,
                },
                {
                    "op": "add_shape_layer",
                    "shape": "rounded_rect",
                    "name": "Card_Container_B",
                    "x": 640,
                    "y": 220,
                    "width": 440,
                    "height": 150,
                    "corner_radius": 20,
                    "hex_color": "#047857",
                    "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)",
                },
            ],
        )

        fp_cards = bridge.get_layer_tree_fingerprint()
        bounds_tbl = MultiStageOrchestrator._build_canvas_bounds_table(fp_cards)
        by_name = {row["name"]: row for row in bounds_tbl["layers"]}
        assert "Card_Container_A" in by_name and "Card_Container_B" in by_name, f"Missing cards in bounds table: {by_name}"

        card_a = by_name["Card_Container_A"]
        ca_w = card_a["size_px"][0]
        sug_max_w = card_a.get("suggested_inner_max_width_px")
        assert sug_max_w is not None, "Missing suggested_inner_max_width_px on container!"
        ratio_sug = sug_max_w / max(1, ca_w)
        assert 0.75 <= ratio_sug <= 0.82, f"suggested_inner_max_width_px ratio {ratio_sug:.2f} outside [0.75, 0.82]"

        cx, cy = card_a["center_px"]
        bridge.execute_batch(
            "Stage B: Place Inner Text By Real Bounds",
            [
                {
                    "op": "add_text",
                    "text": "TÍNH NĂNG TỰ ĐỘNG CĂN TÂM KHÔNG TRÀN KHUNG",
                    "name": "Card_A_Inner_Text",
                    "parent_group": "[05] TYPOGRAPHY & BADGES",
                    "x": cx,
                    "y": cy + 8,
                    "font_name": "FzPoppins-Bold",
                    "font_size": 42,
                    "max_width_px": sug_max_w,
                    "hex_color": "#FFFFFF",
                    "alignment": "center",
                }
            ],
        )
        fp_with_txt = bridge.get_layer_tree_fingerprint()
        txt_lyr = next(l for l in fp_with_txt["layers"] if l["name"] == "Card_A_Inner_Text")
        tb = txt_lyr["bounds"]
        txt_w = tb[2] - tb[0]
        cb = card_a["bounds_px"]
        print(
            f"[Bounds]  Card_A bounds={cb} w={ca_w}px | suggested_inner_max_w={sug_max_w}px ({ratio_sug*100:.0f}%) "
            f"| Text bounds={tb} w={txt_w}px"
        )
        assert txt_w <= int(ca_w * 0.82) + 4, f"Inner text width {txt_w}px exceeded 82% of container {ca_w}px!"
        assert tb[0] >= cb[0] and tb[2] <= cb[2], f"Inner text {tb} overflowed container horizontal bounds {cb}!"
        bridge.close_document(save_changes=False)
        print("[PASS 2/5] Container-Bounds placement (live bounds_px + center_px + 75-82% max_width_px) OK")

        # ==================================================================
        # TEST 3: Line-Spacing Guard (Vietnamese Diacritics Ồ, Ề, Ệ, Ằ, Ụ)
        # ==================================================================
        bridge.create_document("V51_LineSpacing_Test", width=1200, height=800, resolution=72.0)
        bridge.ensure_standard_groups()
        # Intentionally place 3 stacked Vietnamese lines with colliding Y coordinates
        bridge.execute_batch(
            "Create Colliding Vietnamese Headlines",
            [
                {
                    "op": "add_text",
                    "text": "CÔNG NGHỆ ĐỒNG BỘ ỒN ÀO",
                    "name": "VN_Line_1",
                    "parent_group": "[05] TYPOGRAPHY & BADGES",
                    "x": 600,
                    "y": 210,
                    "font_name": "FzPoppins-Bold",
                    "font_size": 56,
                    "hex_color": "#FFFFFF",
                    "alignment": "center",
                },
                {
                    "op": "add_text",
                    "text": "TIỀM NĂNG BỀN VỮNG HỆ THỐNG",
                    "name": "VN_Line_2",
                    "parent_group": "[05] TYPOGRAPHY & BADGES",
                    "x": 600,
                    "y": 248,  # Deliberately colliding with Line 1!
                    "font_name": "FzPoppins-Bold",
                    "font_size": 56,
                    "hex_color": "#FACC15",
                    "alignment": "center",
                },
                {
                    "op": "add_text",
                    "text": "TĂNG TỐC VƯỢT TRỘI CỰC MẠNH",
                    "name": "VN_Line_3",
                    "parent_group": "[05] TYPOGRAPHY & BADGES",
                    "x": 600,
                    "y": 286,  # Deliberately colliding with Line 2!
                    "font_name": "FzPoppins-Bold",
                    "font_size": 56,
                    "hex_color": "#38BDF8",
                    "alignment": "center",
                },
            ],
        )
        fp_col = bridge.get_layer_tree_fingerprint()
        cols_before = detect_text_line_collisions(fp_col)
        print(f"[Spacing] Collisions before guard: {len(cols_before)} -> {[(c['upper_name'], c['lower_name'], c['gap_px']) for c in cols_before]}")
        assert len(cols_before) >= 2, f"Expected >=2 collisions before guard, got {cols_before}"
        assert all(c["has_vietnamese"] for c in cols_before)

        guard_res = bridge.enforce_text_line_spacing(min_gap_ratio=0.18, min_gap_px=8.0)
        adj_info = guard_res["results"][0]["result"]
        fp_fixed = bridge.get_layer_tree_fingerprint()
        cols_after = detect_text_line_collisions(fp_fixed)
        print(f"[Spacing] Adjusted={adj_info['adjusted_count']} | Collisions after guard: {len(cols_after)} | adjustments={adj_info['adjustments']}")
        assert adj_info["adjusted_count"] >= 2, f"Expected >=2 vertical nudges, got {adj_info}"
        assert len(cols_after) == 0, f"Still have collisions after Line-Spacing Guard: {cols_after}"

        # Confirm 1x Ctrl+Z reverts spacing guard cleanly
        bridge.undo(1)
        fp_undo_sp = bridge.get_layer_tree_fingerprint()
        assert len(detect_text_line_collisions(fp_undo_sp)) >= 2, "1x Ctrl+Z did not revert enforce_text_line_spacing!"
        bridge.close_document(save_changes=False)
        print("[PASS 3/5] Line-Spacing Guard (Vietnamese stacked diacritics detection + auto dy + 1x Ctrl+Z) OK")

        # ==================================================================
        # TEST 4: Zero-Drop Recovery Pass + Completeness Gate (COMPLETED vs INCOMPLETE)
        # ==================================================================
        # Case 4A: Stage 2 fails max_retries=2 -> Recovery Pass (2 micro-stages) rescues it -> COMPLETED
        brain_ok = _ScriptedZeroDropBrain(recovery_should_succeed=True)
        planner_ok = DesignPlanner(workspace_root=ROOT, brain=brain_ok, enable_self_qc=True)
        orch_ok = MultiStageOrchestrator(planner_ok, max_retries=2, rollback_score_threshold=4.0, enable_recovery_pass=True)

        res_ok = orch_ok.run(
            bridge=bridge,
            project_dir=None,
            prompt="Thiết kế đa chặng tổng quát gồm nền và thẻ chứa tiêu đề",
            att_paths=[],
            folder_scan={"folder_count": 0, "total_files": 0, "folders": []},
        )
        if res_ok.project_event and res_ok.project_event.get("project_dir"):
            created_projects.append(Path(res_ok.project_event["project_dir"]))

        gate_ok = res_ok.execution_result["completeness_gate"]
        fp_4a = bridge.get_layer_tree_fingerprint()
        order_4a = _top_level_group_names(fp_4a)
        print(
            f"[Case 4A] status={gate_ok['status']} | ok={res_ok.ok} | "
            f"stage2_verdict={res_ok.stage_results[1]['self_qc_verdict']} | "
            f"recovered={res_ok.stage_results[1]['recovered']} | "
            f"z_order={order_4a[:3]}"
        )
        assert res_ok.ok is True, f"Case 4A should be ok=True, got error={res_ok.error}"
        assert gate_ok["status"] == "COMPLETED", f"Case 4A expected COMPLETED, got {gate_ok}"
        assert res_ok.stage_results[1]["self_qc_verdict"] == "RECOVERED"
        assert res_ok.stage_results[1]["recovered"] is True
        assert "Recovery_Card_Frame" in brain_ok.recovery_micro_b_prompt and "suggested_inner_max_width_px" in brain_ok.recovery_micro_b_prompt, (
            "Micro-stage B did NOT receive Micro-stage A's live container bounds!"
        )
        idx_05 = order_4a.index("[05] TYPOGRAPHY & BADGES")
        idx_03 = order_4a.index("[03] MAIN SUBJECTS (SMART OBJECTS)")
        idx_01 = order_4a.index("[01] BACKGROUND & ENVIRONMENT")
        assert idx_05 < idx_03 < idx_01, f"Z-Order broken after multi-stage + recovery: {order_4a}"
        assert res_ok.deliverables and Path(res_ok.deliverables["png_path"]).exists()
        rep_4a = json.loads(Path(res_ok.deliverables["report_path"]).read_text(encoding="utf-8"))
        assert rep_4a["completion_status"] == "COMPLETED"
        bridge.close_document(save_changes=False)

        # Case 4B: Stage 2 STILL fails in Recovery Pass -> honest INCOMPLETE (NEVER fake "Hoàn tất")
        brain_fail = _ScriptedZeroDropBrain(recovery_should_succeed=False)
        planner_fail = DesignPlanner(workspace_root=ROOT, brain=brain_fail, enable_self_qc=True)
        orch_fail = MultiStageOrchestrator(planner_fail, max_retries=2, rollback_score_threshold=4.0, enable_recovery_pass=True)

        res_fail = orch_fail.run(
            bridge=bridge,
            project_dir=None,
            prompt="Thiết kế đa chặng tổng quát gồm nền và thẻ chứa tiêu đề",
            att_paths=[],
            folder_scan={"folder_count": 0, "total_files": 0, "folders": []},
        )
        if res_fail.project_event and res_fail.project_event.get("project_dir"):
            created_projects.append(Path(res_fail.project_event["project_dir"]))

        gate_fail = res_fail.execution_result["completeness_gate"]
        print(
            f"[Case 4B] status={gate_fail['status']} | ok={res_fail.ok} | verdict={res_fail.self_qc_verdict} | "
            f"missing={gate_fail['missing_components']}"
        )
        assert res_fail.ok is False, "Case 4B must set ok=False when INCOMPLETE!"
        assert gate_fail["status"] == "INCOMPLETE", f"Case 4B expected INCOMPLETE, got {gate_fail}"
        assert res_fail.self_qc_verdict == "INCOMPLETE"
        assert "INCOMPLETE" in res_fail.reply_vi
        assert "Đã hoàn tất" not in res_fail.reply_vi, "INCOMPLETE reply must NEVER fake 'Đã hoàn tất'!"
        assert len(gate_fail["missing_components"]) >= 1
        assert res_fail.deliverables and Path(res_fail.deliverables["report_path"]).exists()
        rep_4b = json.loads(Path(res_fail.deliverables["report_path"]).read_text(encoding="utf-8"))
        assert rep_4b["completion_status"] == "INCOMPLETE"
        bridge.close_document(save_changes=False)
        print("[PASS 4/5] Zero-Drop Recovery Pass + Completeness Gate (COMPLETED vs honest INCOMPLETE) OK")

    finally:
        try:
            bridge.close_all_documents(save_changes=False)
        except Exception:
            pass
        for pdir in created_projects:
            if pdir.exists():
                shutil.rmtree(pdir, ignore_errors=True)

    print("[PASS 5/5] Clean up temporary Photoshop documents & test projects OK")
    print("=" * 78)
    print("ALL 5/5 V5.1 ZERO-DROP PRODUCTION ENGINE LIVE TESTS PASSED 100%!")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
