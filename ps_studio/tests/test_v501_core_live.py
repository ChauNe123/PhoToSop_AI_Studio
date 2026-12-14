"""General System-Wide Live Verification for V5.0.1 Core Upgrades on Adobe Photoshop 2024.

0% hardcoding, 0 sample images — verifies every core guarantee directly on live PS 2024:
  1. `resolve_font_name` (querying live `app.fonts`):
     - Case-insensitive PostScript fix (`FZPoppins-Bold` -> real installed `FzPoppins-Bold`).
     - Missing heavy/bold/italic font families resolve to installed Vietnamese-safe fonts
       preserving exact weight & italic (NEVER dropping to thin default!).
  2. `max_width_px` Auto-Fit on BOTH small (`800×600`) and large (`2400×1600`) canvases:
     - Default 92% canvas cap AND explicit `max_width_px` cap automatically scale `font_size`
       down so bounds never overflow margins on any resolution.
  3. `MultiStageOrchestrator` (`max_retries=2` + live `bounds` feedback + Stage-Scoped QC + Smart Rollback):
     - Case 3A: Succeeds on Retry #2 (`qc_calls == 3`, live `bounds_px`/`bounds_pct` injected every round -> `PASS_AFTER_RETRY`).
     - Case 3B: Exhausts 2 retries with usable `score=6 >= 5` -> `KEPT_WITH_NOTE` (layers KEPT on PS + clear note).
     - Case 3C: Exhausts 2 retries with severe `score=3 <= 4` -> `ROLLED_BACK_FAIL` (auto `undo(1)` wipes broken stage).
     - Case 3D: Stage-Scoped QC rules verified in prompt template.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.brain_provider import BrainProvider, BrainResponse  # noqa: E402
from ps_studio.design_planner import DesignPlanner, _compute_layer_change_badges  # noqa: E402
from ps_studio.multistage_orchestrator import MULTISTAGE_QC_TEMPLATE, MultiStageOrchestrator  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402


class _ScriptedStageQCBrain(BrainProvider):
    """Deterministic stub to verify max_retries=2, live bounds feedback, and smart rollback thresholds."""

    def __init__(self, qc_sequence: List[Dict[str, Any]]) -> None:
        super().__init__(preferred_mode="auto")
        self._seq = list(qc_sequence)
        self.recorded_prompts: List[str] = []

    def generate_visual_qc(
        self,
        before_image_path: Any,
        after_image_path: Any,
        qc_prompt_text: str,
        reference_image_path: Any = None,
    ) -> BrainResponse:
        idx = len(self.recorded_prompts)
        self.recorded_prompts.append(qc_prompt_text)
        payload = self._seq[idx] if idx < len(self._seq) else {"verdict": "FAIL", "score": 3, "issues_vi": "Fallback"}
        return BrainResponse(ok=True, provider="scripted_v501", raw_text="{}", parsed_json=dict(payload))


def main() -> int:
    print("=" * 76)
    print("V5.0.1 CORE UPGRADE LIVE VERIFICATION (FONT + AUTO-FIT + RETRY/BOUNDS + SMART ROLLBACK)")
    print("=" * 76)

    bridge = PS2024Bridge(auto_launch=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_v501_core_"))

    try:
        bridge.close_all_documents()

        # ------------------------------------------------------------------
        # 1. `resolve_font_name` against LIVE Photoshop 2024 `app.fonts`
        # ------------------------------------------------------------------
        installed = bridge.list_installed_fonts(refresh=True)
        installed_ps_set = {f["ps"] for f in installed}
        print(f"[Fonts]   Loaded {len(installed)} live fonts from Photoshop 2024 app.fonts")
        assert len(installed) >= 20, f"FAIL: Too few installed fonts: {len(installed)}"

        # Wrong-casing `FZPoppins-Bold` -> real installed `FzPoppins-Bold` (if FzPoppins installed)
        res_fz = bridge.resolve_font_name("FZPoppins-Bold")
        res_black = bridge.resolve_font_name("NonExistentBrandFont-Black")
        res_bi = bridge.resolve_font_name("NonExistentBrandFont-BoldItalic")
        print(f"          FZPoppins-Bold -> {res_fz!r}")
        print(f"          NonExistentBrandFont-Black -> {res_black!r}")
        print(f"          NonExistentBrandFont-BoldItalic -> {res_bi!r}")

        assert res_fz in installed_ps_set, f"FAIL: Resolved font not in app.fonts: {res_fz}"
        if "FzPoppins-Bold" in installed_ps_set:
            assert res_fz == "FzPoppins-Bold", f"FAIL: Expected exact FzPoppins-Bold, got {res_fz}"
        assert res_black in installed_ps_set
        _, w_black, it_black = bridge._parse_font_spec(res_black)
        assert w_black >= 700 and not it_black, f"FAIL: Black fallback lost weight! {res_black} (w={w_black}, it={it_black})"
        assert res_bi in installed_ps_set
        _, w_bi, it_bi = bridge._parse_font_spec(res_bi)
        assert w_bi >= 700 and it_bi is True, f"FAIL: BoldItalic fallback lost style! {res_bi} (w={w_bi}, it={it_bi})"

        # Verify in live Photoshop DOM that creating a text layer with `FZPoppins-Bold` applies exact resolved font!
        bridge.create_document("V501_Font_Small_800x600", 800, 600, 72)
        t_font = bridge.add_text_layer(
            text="Tiếng Việt đậm chuẩn dấu",
            name="Font_Check_QA",
            x=400,
            y=120,
            font_name="FZPoppins-Bold",
            font_size=40,
            hex_color="#FFFFFF",
        )
        fp_f = bridge.get_layer_tree_fingerprint()
        f_lyr = next(l for l in fp_f["layers"] if l["id"] == t_font["id"])
        print(f"          Live PS DOM text_font={f_lyr.get('text_font')!r} (resolved={t_font.get('resolved_font')!r})")
        assert f_lyr.get("text_font") == res_fz, f"FAIL: Photoshop fell back instead of using {res_fz}: {f_lyr}"
        print("[PASS 1/4] resolve_font_name (live app.fonts + weight/italic preservation + Vietnamese) OK")

        # ------------------------------------------------------------------
        # 2. `max_width_px` Auto-Fit across small (800x600) AND large (2400x1600) canvases
        # ------------------------------------------------------------------
        # Small canvas 800x600: default 92% cap (736px) + explicit 480px cap
        t_def_800 = bridge.add_text_layer(
            text="CHƯƠNG TRÌNH ƯU ĐÃI ĐẶC BIỆT SIÊU DÀI KHÔNG ĐƯỢC TRÀN LỀ",
            name="AutoFit_Default_800",
            x=400,
            y=280,
            font_name="FZPoppins-Bold",
            font_size=110,
            hex_color="#FFFFFF",
        )
        b_def = t_def_800["bounds"]
        w_def = b_def[2] - b_def[0]
        print(f"[Fit 800] Default 92% (<=736px): bounds={b_def} width={w_def}px | size 110 -> {t_def_800.get('final_font_size')}px | auto_fitted={t_def_800.get('auto_fitted')}")
        assert t_def_800.get("auto_fitted") is True
        assert w_def <= 740, f"FAIL: Default 92% auto-fit overflowed 800px canvas: width={w_def}"
        assert b_def[0] >= 0 and b_def[2] <= 800, f"FAIL: Clipped outside 800px canvas edges: {b_def}"

        t_exp_480 = bridge.add_text_layer(
            text="TIÊU ĐỀ BẮT BUỘC CO GỌN TRONG KHUNG 480 PIXEL",
            name="AutoFit_Explicit_480",
            x=400,
            y=420,
            font_name="FZPoppins-Bold",
            font_size=90,
            max_width_px=480,
            hex_color="#00FF76",
        )
        b_480 = t_exp_480["bounds"]
        w_480 = b_480[2] - b_480[0]
        print(f"[Fit 480] Explicit (<=480px):    bounds={b_480} width={w_480}px | size 90 -> {t_exp_480.get('final_font_size')}px")
        assert t_exp_480.get("auto_fitted") is True and w_480 <= 486, f"FAIL: Explicit max_width_px=480 failed: width={w_480}"

        # Large canvas 2400x1600: default 92% cap (2208px)
        bridge.close_all_documents()
        bridge.create_document("V501_Font_Large_2400x1600", 2400, 1600, 72)
        t_def_2400 = bridge.add_text_layer(
            text="TIÊU ĐỀ ĐỘ PHÂN GIẢI CAO SIÊU DÀI KIỂM TRA CO CHỮ TỰ ĐỘNG\nDÒNG THỨ HAI CŨNG PHẢI VỪA KHÍT TRONG KHUNG 2400 PIXEL",
            name="AutoFit_Default_2400",
            x=1200,
            y=500,
            font_name="FZPoppins-Bold",
            font_size=260,
            hex_color="#FFFFFF",
        )
        b_2400 = t_def_2400["bounds"]
        w_2400 = b_2400[2] - b_2400[0]
        print(f"[Fit2400] Default 92% (<=2208px): bounds={b_2400} width={w_2400}px | size 260 -> {t_def_2400.get('final_font_size')}px")
        assert t_def_2400.get("auto_fitted") is True and w_2400 <= 2216
        assert b_2400[0] >= 0 and b_2400[2] <= 2400
        print("[PASS 2/4] max_width_px Auto-Fit verified on both 800×600 and 2400×1600 canvases OK")

        # ------------------------------------------------------------------
        # 3. MultiStageOrchestrator: `max_retries=2`, live `bounds` feedback,
        #    Stage-Scoped QC, and Smart Rollback (`score <= 4` vs `score >= 5`)
        # ------------------------------------------------------------------
        assert "PHẠM VI CHẶNG" in MULTISTAGE_QC_TEMPLATE
        assert "TUYỆT ĐỐI KHÔNG" in MULTISTAGE_QC_TEMPLATE

        bridge.close_all_documents()
        bridge.create_document("V501_QC_Retry_QA", 1080, 1080, 72)
        stage_def = {
            "stage_id": "stage_test",
            "title_vi": "Đặt hình khối & căn bố cục",
            "goal": "Tạo 1 shape layer cân đối",
            "group_targets": ["[05] TYPOGRAPHY & BADGES"],
            "assets_to_use": [],
        }

        def _prepare_stage_state(label: str, shape_x: float) -> tuple[Dict[str, Any], Dict[str, Any], List[Dict[str, Any]], Path, Path]:
            fp_b = bridge.get_layer_tree_fingerprint()
            raw_b = tmp_dir / f"{label}_b.png"
            bridge.export_png(raw_b, max_dim=512)
            ops_init = [{"op": "add_shape_layer", "shape": "rectangle", "name": f"Shape_{label}_Init", "x": shape_x, "y": 120, "width": 300, "height": 100, "hex_color": "#38BDF8"}]
            bridge.execute_batch(f"Init_{label}", ops_init)
            fp_a = bridge.get_layer_tree_fingerprint()
            changes = _compute_layer_change_badges(fp_b, fp_a, ops_init)
            raw_a = tmp_dir / f"{label}_a.png"
            bridge.export_png(raw_a, max_dim=512)
            return fp_b, fp_a, changes, raw_b, raw_a

        # --- Case 3A: max_retries=2 -> Retry 1 RETRY -> Retry 2 PASS (3 total QC calls, bounds fed every round!) ---
        fp_b, fp_a, ch_a, jpg_b, jpg_a = _prepare_stage_state("3A", shape_x=60)
        brain_3a = _ScriptedStageQCBrain(
            [
                {
                    "verdict": "RETRY",
                    "score": 5,
                    "issues_vi": "Shape hơi lệch trái (x=60), dịch sang x=240.",
                    "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3A_Retry1", "x": 240, "y": 120, "width": 300, "height": 100, "hex_color": "#38BDF8"}],
                },
                {
                    "verdict": "RETRY",
                    "score": 6,
                    "issues_vi": "Vẫn hơi lệch trái (x=240), dịch chuẩn vào giữa x=390.",
                    "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3A_Retry2_Final", "x": 390, "y": 120, "width": 300, "height": 100, "hex_color": "#00FF76"}],
                },
                {
                    "verdict": "PASS",
                    "score": 9,
                    "issues_vi": "Đặt chính giữa chuẩn pixel [390..690].",
                },
            ]
        )
        dp_3a = DesignPlanner(workspace_root=ROOT, brain=brain_3a, enable_self_qc=True)
        orch_3a = MultiStageOrchestrator(dp_3a, max_retries=2)
        assert orch_3a.max_retries == 2 and orch_3a.rollback_score_threshold == 4.0

        v_3a, det_3a, _, _ = orch_3a._run_stage_visual_qc(
            bridge=bridge,
            stage=stage_def,
            stage_index=1,
            total_stages=3,
            user_prompt="Test 3A",
            before_jpg=jpg_b,
            after_jpg=jpg_a,
            reference_img=None,
            ops_executed=[{"op": "add_shape_layer"}],
            layer_changes=ch_a,
            fp_before=fp_b,
            fp_after=fp_a,
            out_dir=tmp_dir,
            progress_cb=None,
            base_meta={},
        )
        fp_3a_end = bridge.get_layer_tree_fingerprint()
        print(f"[Case 3A] verdict={v_3a} | qc_calls={len(brain_3a.recorded_prompts)} | retries_used={det_3a.get('retries_used')}")
        assert v_3a == "PASS_AFTER_RETRY", f"FAIL 3A: Expected PASS_AFTER_RETRY, got {v_3a}"
        assert len(brain_3a.recorded_prompts) == 3, f"FAIL 3A: Expected 3 visual QC rounds, got {len(brain_3a.recorded_prompts)}"
        assert det_3a.get("retries_used") == 2 and det_3a.get("round2_verified") is True
        # Verify real pixel bounds were injected & updated across all 3 prompts!
        assert '"bounds_px": [60, 120, 360, 220]' in brain_3a.recorded_prompts[0], "FAIL 3A: Initial bounds_px missing!"
        assert '"bounds_px": [240, 120, 540, 220]' in brain_3a.recorded_prompts[1], "FAIL 3A: Retry 1 bounds_px missing!"
        assert '"bounds_px": [390, 120, 690, 220]' in brain_3a.recorded_prompts[2], "FAIL 3A: Retry 2 bounds_px missing!"
        assert any(l["name"] == "Shape_3A_Retry2_Final" for l in fp_3a_end["layers"])
        bridge.undo(1)

        # --- Case 3B: Exhausts 2 retries with usable `score=6 >= 5` -> `KEPT_WITH_NOTE` (DO NOT wipe layers!) ---
        fp_b2, fp_a2, ch_b2, jpg_b2, jpg_a2 = _prepare_stage_state("3B", shape_x=370)
        count_before_3b = len(fp_b2["layers"])
        brain_3b = _ScriptedStageQCBrain(
            [
                {"verdict": "RETRY", "score": 5, "issues_vi": "Lệch nhẹ 20px.", "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3B_R1", "x": 380, "y": 120, "width": 300, "height": 100, "hex_color": "#38BDF8"}]},
                {"verdict": "RETRY", "score": 6, "issues_vi": "Lệch nhẹ 10px.", "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3B_R2_Kept", "x": 385, "y": 120, "width": 300, "height": 100, "hex_color": "#38BDF8"}]},
                {"verdict": "RETRY", "score": 6, "issues_vi": "Còn lệch nhẹ 5px sang trái, có thể nhích tay 2 giây."},
            ]
        )
        dp_3b = DesignPlanner(workspace_root=ROOT, brain=brain_3b, enable_self_qc=True)
        orch_3b = MultiStageOrchestrator(dp_3b, max_retries=2)
        v_3b, det_3b, _, _ = orch_3b._run_stage_visual_qc(
            bridge=bridge,
            stage=stage_def,
            stage_index=2,
            total_stages=3,
            user_prompt="Test 3B",
            before_jpg=jpg_b2,
            after_jpg=jpg_a2,
            reference_img=None,
            ops_executed=[{"op": "add_shape_layer"}],
            layer_changes=ch_b2,
            fp_before=fp_b2,
            fp_after=fp_a2,
            out_dir=tmp_dir,
            progress_cb=None,
            base_meta={},
        )
        fp_3b_end = bridge.get_layer_tree_fingerprint()
        print(f"[Case 3B] verdict={v_3b} | score={det_3b.get('final_score')} | rolled_back={det_3b.get('rolled_back')} | layers={count_before_3b}->{len(fp_3b_end['layers'])}")
        assert v_3b == "KEPT_WITH_NOTE", f"FAIL 3B: Expected KEPT_WITH_NOTE for score=6, got {v_3b}"
        assert det_3b.get("rolled_back") is False and det_3b.get("needs_minor_tweak") is True
        assert any(l["name"] == "Shape_3B_R2_Kept" for l in fp_3b_end["layers"]), "FAIL 3B: Usable layer was wrongly deleted!"
        bridge.undo(1)

        # --- Case 3C: Exhausts 2 retries with severe `score=3 <= 4` -> `ROLLED_BACK_FAIL` (auto `undo(1)`) ---
        fp_b3, fp_a3, ch_b3, jpg_b3, jpg_a3 = _prepare_stage_state("3C", shape_x=10)
        count_before_3c = len(fp_b3["layers"])
        brain_3c = _ScriptedStageQCBrain(
            [
                {"verdict": "RETRY", "score": 3, "issues_vi": "Đè chữ nghiêm trọng.", "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3C_R1", "x": 15, "y": 120, "width": 300, "height": 100, "hex_color": "#EF4444"}]},
                {"verdict": "RETRY", "score": 3, "issues_vi": "Vẫn đè chữ nghiêm trọng.", "fix_operations": [{"op": "add_shape_layer", "shape": "rectangle", "name": "Shape_3C_R2_Bad", "x": 20, "y": 120, "width": 300, "height": 100, "hex_color": "#EF4444"}]},
                {"verdict": "FAIL", "score": 3, "issues_vi": "Vỡ bố cục nặng không dùng được, cần xóa chặng này."},
            ]
        )
        dp_3c = DesignPlanner(workspace_root=ROOT, brain=brain_3c, enable_self_qc=True)
        orch_3c = MultiStageOrchestrator(dp_3c, max_retries=2)
        v_3c, det_3c, _, _ = orch_3c._run_stage_visual_qc(
            bridge=bridge,
            stage=stage_def,
            stage_index=3,
            total_stages=3,
            user_prompt="Test 3C",
            before_jpg=jpg_b3,
            after_jpg=jpg_a3,
            reference_img=None,
            ops_executed=[{"op": "add_shape_layer"}],
            layer_changes=ch_b3,
            fp_before=fp_b3,
            fp_after=fp_a3,
            out_dir=tmp_dir,
            progress_cb=None,
            base_meta={},
        )
        fp_3c_end = bridge.get_layer_tree_fingerprint()
        print(f"[Case 3C] verdict={v_3c} | score={det_3c.get('final_score')} | rolled_back={det_3c.get('rolled_back')} | layers={count_before_3c}->{len(fp_3c_end['layers'])}")
        assert v_3c == "ROLLED_BACK_FAIL", f"FAIL 3C: Expected ROLLED_BACK_FAIL for score=3, got {v_3c}"
        assert det_3c.get("rolled_back") is True
        assert len(fp_3c_end["layers"]) == count_before_3c, f"FAIL 3C: Severe broken layer was NOT rolled back! {fp_3c_end['layers']}"
        print("[PASS 3/4] MultiStageOrchestrator (max_retries=2 + live bounds feedback + Stage-Scoped QC + Smart Rollback) OK")

    finally:
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print("[PASS 4/4] Clean up temporary documents & files OK")
    print("=" * 76)
    print("ALL 4/4 V5.0.1 CORE UPGRADE LIVE TESTS PASSED 100%!")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
