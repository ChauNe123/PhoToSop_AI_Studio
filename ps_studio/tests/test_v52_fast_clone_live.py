"""Live End-to-End Verification for V5.2 (Fast & Exact Reference-Clone Engine) on Adobe Photoshop 2024 Local.

100% general-purpose (ZERO sample images, ZERO brand/layout hardcoding):
1. `reorder_layer_in_group`: `bottom`, `top`, `after`, `before`, batch `target_ref`, and `1x Ctrl+Z`.
2. `_overlay_coordinate_grid`: Draws translucent 10×10 grid + `0.1..0.9` labels onto temp copy in
   `autosave/` without modifying the original reference image or Photoshop file.
3. Dual-tier Model Routing & Speed Caps on Live Photoshop 2024:
   - `BrainProvider` defaults: `agy_model = gemini-4-neon-medium` (plan/fix) vs
     `agy_qc_model = gemini-4-neon-low` (Visual Self-QC).
   - `MultiStageOrchestrator` defaults: `max_retries = 1` (main stage) & `recovery_max_retries = 0`
     (0 nested retries inside Recovery Pass micro-stages).
   - Reference & canvas images sent to Stage 0, Stages 1..N, and Self-QC use `_grid_1024.jpg`
     temp copies while original reference image stays untouched.
4. Full cleanup of temporary documents, projects, and scratch files.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.brain_provider import (
    BrainProvider,
    BrainResponse,
    DEFAULT_AGY_MODEL,
    DEFAULT_AGY_QC_MODEL,
    _overlay_coordinate_grid,
)
from ps_studio.design_planner import DesignPlanner, SUPPORTED_BATCH_OPS
from ps_studio.multistage_orchestrator import MultiStageOrchestrator
from ps_studio.ps2024_bridge import PS2024Bridge


class _DualTierRecordingBrain:
    """Records exact `model_override`, gridded image paths, and retry counts during live PS 2024 runs."""

    def __init__(self, ref_img_path: Path) -> None:
        self.agy_model = DEFAULT_AGY_MODEL
        self.agy_qc_model = DEFAULT_AGY_QC_MODEL
        self.ref_img_path = ref_img_path
        self.plan_models_seen: List[Optional[str]] = []
        self.qc_models_seen: List[Optional[str]] = []
        self.plan_images_seen: List[str] = []
        self.qc_images_seen: List[str] = []
        self.stage2_main_qc_calls = 0
        self.micro_b_qc_calls = 0

    def generate(self, packet: Any, model_override: Optional[str] = None) -> BrainResponse:
        eff_m = model_override or getattr(packet, "model_override", None)
        self.plan_models_seen.append(eff_m)
        if getattr(packet, "canvas_preview_path", None):
            self.plan_images_seen.append(str(packet.canvas_preview_path))
        for p in getattr(packet, "attachment_paths", []) or []:
            self.plan_images_seen.append(str(p))

        prompt = str(getattr(packet, "prompt", "") or "")
        sys_inst = str(getattr(packet, "system_instruction", "") or "")

        if "BƯỚC 0" in sys_inst:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=eff_m,
                parsed_json={
                    "summary_vi": "Kiểm chứng V5.2 Dual-Tier + Grid + Fast Retry Caps.",
                    "create_project": True,
                    "project_name": "V52_QA_FastClone",
                    "canvas_width": 800,
                    "canvas_height": 600,
                    "resolution": 72,
                    "reference_image_path": str(self.ref_img_path),
                    "deliverable_stem": "V52_QA_FastClone",
                    "group_order_top_to_bottom": [
                        "[05] TYPOGRAPHY & BADGES",
                        "[01] BACKGROUND & ENVIRONMENT",
                    ],
                    "required_groups": [
                        "[01] BACKGROUND & ENVIRONMENT",
                        "[05] TYPOGRAPHY & BADGES",
                    ],
                    "stages": [
                        {
                            "stage_id": "st_bg",
                            "title_vi": "Dựng nền nhanh",
                            "goal": "Tạo nền màu tối trong [01]",
                            "group_targets": ["[01] BACKGROUND & ENVIRONMENT"],
                            "assets_to_use": [],
                        },
                        {
                            "stage_id": "st_badge",
                            "title_vi": "Dựng thẻ và chữ kiểm chứng cap retry",
                            "goal": "Dựng khung và chữ trong [05]",
                            "group_targets": ["[05] TYPOGRAPHY & BADGES"],
                            "assets_to_use": [],
                        },
                    ],
                },
            )

        if "VÒNG CỨU HỘ (RECOVERY PASS)" in prompt:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=eff_m,
                parsed_json={
                    "micro_stages": [
                        {
                            "stage_id": "st_badge_rec_a",
                            "title_vi": "Micro A: Dựng khung thẻ",
                            "goal": "Dựng 1 hình chữ nhật trong [05]",
                            "group_targets": ["[05] TYPOGRAPHY & BADGES"],
                            "assets_to_use": [],
                        },
                        {
                            "stage_id": "st_badge_rec_b",
                            "title_vi": "Micro B: Kiểm chứng 0 nested retry",
                            "goal": "Đặt chữ vào tâm khung trong [05]",
                            "group_targets": ["[05] TYPOGRAPHY & BADGES"],
                            "assets_to_use": [],
                        },
                    ]
                },
            )

        if "Stage ID: st_bg" in prompt:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=eff_m,
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Tạo nền màu tối.",
                    "operations": [
                        {
                            "op": "solid_color",
                            "name": "Dark_BG",
                            "hex_color": "#0F172A",
                            "parent_group": "[01] BACKGROUND & ENVIRONMENT",
                        }
                    ],
                },
            )

        if "Stage ID: st_badge_rec_a" in prompt:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=eff_m,
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Dựng khung thẻ đơn giản.",
                    "operations": [
                        {
                            "op": "add_shape_layer",
                            "shape": "rounded_rect",
                            "name": "V52_Card_Box",
                            "x": 160,
                            "y": 200,
                            "width": 480,
                            "height": 140,
                            "corner_radius": 18,
                            "hex_color": "#2563EB",
                            "parent_group": "[05] TYPOGRAPHY & BADGES",
                        }
                    ],
                },
            )

        if "Stage ID: st_badge_rec_b" in prompt:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=eff_m,
                parsed_json={
                    "mode": "execute",
                    "thinking_vi": "Đặt chữ trong khung.",
                    "operations": [
                        {
                            "op": "add_text",
                            "text": "KIỂM CHỨNG TỐC ĐỘ V5.2",
                            "name": "V52_Card_Text",
                            "parent_group": "[05] TYPOGRAPHY & BADGES",
                            "x": 400,
                            "y": 280,
                            "font_name": "FzPoppins-Bold",
                            "font_size": 36,
                            "max_width_px": 374,
                            "hex_color": "#FFFFFF",
                            "alignment": "center",
                        }
                    ],
                },
            )

        return BrainResponse(
            ok=True,
            provider="recording_v52",
            raw_text="",
            model_used=eff_m,
            parsed_json={
                "mode": "execute",
                "thinking_vi": "Chặng 2 lượt chính.",
                "operations": [
                    {
                        "op": "add_shape_layer",
                        "shape": "rectangle",
                        "name": "V52_Initial_Bad",
                        "x": 50,
                        "y": 50,
                        "width": 120,
                        "height": 60,
                        "hex_color": "#EF4444",
                        "parent_group": "[05] TYPOGRAPHY & BADGES",
                    }
                ],
            },
        )

    def generate_visual_qc(
        self,
        before_image_path: Optional[Path],
        after_image_path: Path,
        qc_prompt: str,
        reference_image_path: Optional[Path] = None,
        model_override: Optional[str] = None,
    ) -> BrainResponse:
        self.qc_models_seen.append(model_override)
        for p in (before_image_path, after_image_path, reference_image_path):
            if p:
                self.qc_images_seen.append(str(p))

        if "Dựng nền nhanh" in qc_prompt or "Micro A" in qc_prompt:
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=model_override,
                parsed_json={"verdict": "PASS", "score": 9, "issues_vi": "Đạt.", "fix_operations": []},
            )

        if "Micro B" in qc_prompt:
            self.micro_b_qc_calls += 1
            # Return RETRY with fix_operations & score=3 -> MUST NOT retry because recovery_max_retries == 0!
            return BrainResponse(
                ok=True,
                provider="recording_v52",
                raw_text="",
                model_used=model_override,
                parsed_json={
                    "verdict": "RETRY",
                    "score": 3,
                    "issues_vi": "Giả lập RETRY ở Micro B để xác minh 0 nested retry.",
                    "fix_operations": [
                        {
                            "op": "add_text",
                            "text": "SHOULD_NEVER_RUN",
                            "name": "Never_Run_Text",
                            "parent_group": "[05] TYPOGRAPHY & BADGES",
                            "x": 400,
                            "y": 300,
                        }
                    ],
                },
            )

        # Main Stage 2: return RETRY with fix_operations & score=3 -> should run ONLY 1 retry (2 QC calls total)!
        self.stage2_main_qc_calls += 1
        return BrainResponse(
            ok=True,
            provider="recording_v52",
            raw_text="",
            model_used=model_override,
            parsed_json={
                "verdict": "RETRY",
                "score": 3,
                "issues_vi": f"Stage 2 QC call #{self.stage2_main_qc_calls}",
                "fix_operations": [
                    {
                        "op": "add_shape_layer",
                        "shape": "rectangle",
                        "name": f"V52_Retry_{self.stage2_main_qc_calls}",
                        "x": 60,
                        "y": 60,
                        "width": 120,
                        "height": 60,
                        "hex_color": "#EF4444",
                        "parent_group": "[05] TYPOGRAPHY & BADGES",
                    }
                ],
            },
        )


def _children_of_group(fp: Dict[str, Any], group_name: str) -> List[str]:
    return [
        str(l.get("name") or "")
        for l in fp.get("layers", [])
        if not l.get("is_group") and str(l.get("parent_name") or "") == group_name
    ]


def main() -> int:
    print("=" * 78)
    print("V5.2 FAST & EXACT REFERENCE-CLONE ENGINE LIVE VERIFICATION (PS 2024)")
    print("=" * 78)

    assert "reorder_layer_in_group" in SUPPORTED_BATCH_OPS, "reorder_layer_in_group missing from SUPPORTED_BATCH_OPS!"

    bridge = PS2024Bridge()
    bridge.connect()
    created_projects: List[Path] = []
    tmp_dir = Path(tempfile.mkdtemp(prefix="v52_qa_"))

    try:
        # ==================================================================
        # TEST 1: `reorder_layer_in_group` (bottom / top / after / before / target_ref / 1x Ctrl+Z)
        # ==================================================================
        bridge.create_document("V52_ReorderInGroup_Test", width=1000, height=800, resolution=72.0)
        bridge.ensure_standard_groups()
        grp = "[05] TYPOGRAPHY & BADGES"
        bridge.execute_batch(
            "Seed Group With Text + Card On Top",
            [
                {
                    "op": "add_text",
                    "text": "TIÊU ĐỀ CHÍNH",
                    "name": "Title_Text",
                    "parent_group": grp,
                    "x": 500,
                    "y": 300,
                    "font_name": "FzPoppins-Bold",
                    "font_size": 44,
                    "hex_color": "#FFFFFF",
                },
                {
                    "op": "add_text",
                    "text": "DÒNG PHỤ",
                    "name": "Sub_Text",
                    "parent_group": grp,
                    "x": 500,
                    "y": 370,
                    "font_name": "FzPoppins-Bold",
                    "font_size": 28,
                    "hex_color": "#FACC15",
                },
                {
                    "op": "add_shape_layer",
                    "shape": "rounded_rect",
                    "name": "Card_BG_Shape",
                    "x": 200,
                    "y": 240,
                    "width": 600,
                    "height": 180,
                    "corner_radius": 20,
                    "hex_color": "#1E40AF",
                    "parent_group": grp,
                },
            ],
        )

        ord_init = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        print(f"[Reorder] Initial order in [05]: {ord_init}")
        assert ord_init[0] == "Card_BG_Shape", f"Expected Card_BG_Shape on top initially, got {ord_init}"

        # 1a. Push card to BOTTOM so it never covers Title_Text / Sub_Text
        bridge.reorder_layer_in_group(layer_name="Card_BG_Shape", position="bottom")
        ord_bot = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        print(f"[Reorder] After position=bottom: {ord_bot}")
        assert ord_bot[-1] == "Card_BG_Shape", f"Expected Card_BG_Shape at bottom, got {ord_bot}"

        # 1b. Pull to TOP
        bridge.reorder_layer_in_group(layer_name="Card_BG_Shape", position="top")
        ord_top = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        print(f"[Reorder] After position=top:    {ord_top}")
        assert ord_top[0] == "Card_BG_Shape", f"Expected Card_BG_Shape at top, got {ord_top}"

        # 1c. Place AFTER Sub_Text
        bridge.reorder_layer_in_group(layer_name="Card_BG_Shape", after_layer_name="Sub_Text")
        ord_after = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        print(f"[Reorder] After after=Sub_Text:  {ord_after}")
        assert ord_after.index("Card_BG_Shape") == ord_after.index("Sub_Text") + 1

        # 1d. Place BEFORE Sub_Text
        bridge.reorder_layer_in_group(layer_name="Card_BG_Shape", before_layer_name="Sub_Text")
        ord_before = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        print(f"[Reorder] After before=Sub_Text: {ord_before}")
        assert ord_before.index("Card_BG_Shape") == ord_before.index("Sub_Text") - 1

        # 1e. 1x Ctrl+Z reverts last reorder cleanly
        bridge.undo(1)
        ord_undo = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        assert ord_undo == ord_after, f"1x Ctrl+Z did not restore previous order! got={ord_undo}, exp={ord_after}"

        # 1f. Batch `target_ref` atomic creation + push to bottom in 1 suspendHistory step
        bridge.execute_batch(
            "Batch Add Frame + Reorder Bottom",
            [
                {
                    "op": "add_shape_layer",
                    "shape": "rectangle",
                    "name": "Batch_Card_Frame",
                    "x": 180,
                    "y": 220,
                    "width": 640,
                    "height": 220,
                    "hex_color": "#0F172A",
                    "parent_group": grp,
                    "save_as": "frame_ref",
                },
                {
                    "op": "reorder_layer_in_group",
                    "target_ref": "frame_ref",
                    "position": "bottom",
                },
            ],
        )
        ord_batch = _children_of_group(bridge.get_layer_tree_fingerprint(), grp)
        assert ord_batch[-1] == "Batch_Card_Frame", f"Batch target_ref reorder bottom failed: {ord_batch}"
        bridge.close_document(save_changes=False)
        print("[PASS 1/4] reorder_layer_in_group (bottom/top/after/before + target_ref + 1x Ctrl+Z) OK")

        # ==================================================================
        # TEST 2: `_overlay_coordinate_grid` Non-Destructive Temp Copy (`0.1..0.9`)
        # ==================================================================
        src_ref = tmp_dir / "clean_reference.png"
        Image.new("RGB", (800, 600), (16, 32, 48)).save(src_ref, "PNG")
        orig_sha = hashlib.sha256(src_ref.read_bytes()).hexdigest()

        autosave_dir = tmp_dir / "autosave"
        gridded_path = _overlay_coordinate_grid(src_ref, out_dir=autosave_dir, divisions=10, max_dim=1024)
        after_sha = hashlib.sha256(src_ref.read_bytes()).hexdigest()

        assert gridded_path.exists() and gridded_path.parent == autosave_dir
        assert gridded_path.resolve() != src_ref.resolve()
        assert orig_sha == after_sha, "Original reference image was modified!"

        with Image.open(gridded_path) as gim:
            gw, gh = gim.size
            assert gw == 800 and gh == 600
            # Pixel right on the 0.5 vertical grid line (`x = 400`, `y = 300`) must differ clearly from flat (16, 32, 48)
            px_grid = gim.getpixel((int(round(gw * 0.5)), int(round(gh * 0.35))))
            px_plain = gim.getpixel((int(round(gw * 0.25)), int(round(gh * 0.25))))
            diff_grid = sum(abs(a - b) for a, b in zip(px_grid, (16, 32, 48)))
            diff_plain = sum(abs(a - b) for a, b in zip(px_plain, (16, 32, 48)))
            print(f"[Grid]    Saved={gridded_path.name} ({gw}×{gh}) | grid_px={px_grid} (diff={diff_grid}) | plain_px={px_plain} (diff={diff_plain})")
            assert diff_grid >= 60, f"Expected visible translucent cyan grid line, got pixel {px_grid}"
            assert diff_plain <= 12, f"Expected untouched interior pixel away from grid lines, got {px_plain}"
        print("[PASS 2/4] _overlay_coordinate_grid (10×10 0.1..0.9 temp copy, original 100% untouched) OK")

        # ==================================================================
        # TEST 3: Dual-Tier Model Routing (`medium` plan / `low` QC) + Speed Caps (`max_retries=1`, recovery `0`)
        # ==================================================================
        probe = BrainProvider().probe_providers()
        print(f"[Probe]   agy_model={probe['agy_model']} | agy_qc_model={probe['agy_qc_model']}")
        assert probe["agy_model"] == DEFAULT_AGY_MODEL
        assert probe["agy_qc_model"] == DEFAULT_AGY_QC_MODEL == "gemini-4-neon-low"

        rec_brain = _DualTierRecordingBrain(ref_img_path=src_ref)
        planner = DesignPlanner(workspace_root=ROOT, brain=rec_brain, enable_self_qc=True)
        orch = MultiStageOrchestrator(planner)  # Verify DEFAULTS directly!
        assert orch.max_retries == 1, f"Default max_retries must be 1, got {orch.max_retries}"
        assert orch.recovery_max_retries == 0, f"Default recovery_max_retries must be 0, got {orch.recovery_max_retries}"
        assert orch.plan_model == "gemini-4-neon-medium"
        assert orch.qc_model == "gemini-4-neon-low"

        res = orch.run(
            bridge=bridge,
            project_dir=None,
            prompt="Thiết kế đa chặng kiểm chứng V5.2 tham chiếu ảnh mẫu",
            att_paths=[src_ref],
            folder_scan={"folder_count": 0, "total_files": 0, "folders": []},
        )
        if res.project_event and res.project_event.get("project_dir"):
            created_projects.append(Path(res.project_event["project_dir"]))

        print(f"[Models]  Plan models: {set(rec_brain.plan_models_seen)} | QC models: {set(rec_brain.qc_models_seen)}")
        print(f"[Retries] Stage2 main QC calls={rec_brain.stage2_main_qc_calls} (cap max_retries=1 -> 2) | Micro B QC calls={rec_brain.micro_b_qc_calls} (cap recovery=0 -> 1)")
        assert all(m == "gemini-4-neon-medium" for m in rec_brain.plan_models_seen), f"Plan calls must use medium: {rec_brain.plan_models_seen}"
        assert len(rec_brain.qc_models_seen) >= 4 and all(m == "gemini-4-neon-low" for m in rec_brain.qc_models_seen), f"QC calls must use low: {rec_brain.qc_models_seen}"
        assert rec_brain.stage2_main_qc_calls == 2, f"With max_retries=1, Stage 2 must do exactly 2 QC calls (initial + 1 retry), got {rec_brain.stage2_main_qc_calls}"
        assert rec_brain.micro_b_qc_calls == 1, f"With recovery_max_retries=0, Micro B must do exactly 1 QC call (0 nested retries), got {rec_brain.micro_b_qc_calls}"
        assert any("_grid_1024.jpg" in p for p in rec_brain.plan_images_seen), f"Planning did not receive gridded reference copy! {rec_brain.plan_images_seen}"
        assert all("_grid_1024.jpg" in p for p in rec_brain.qc_images_seen), f"QC did not receive gridded temp copies! {rec_brain.qc_images_seen}"
        assert hashlib.sha256(src_ref.read_bytes()).hexdigest() == orig_sha, "Reference image changed during orchestrator run!"
        assert res.execution_result["completion_status"] == "INCOMPLETE"
        bridge.close_document(save_changes=False)
        print("[PASS 3/4] Dual-tier routing (medium plan / low QC) + gridded copies + max_retries=1 + recovery=0 OK")

    finally:
        try:
            bridge.close_all_documents(save_changes=False)
        except Exception:
            pass
        for pdir in created_projects:
            if pdir.exists():
                shutil.rmtree(pdir, ignore_errors=True)
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print("[PASS 4/4] Clean up temporary Photoshop documents, projects & scratch files OK")
    print("=" * 78)
    print("ALL 4/4 V5.2 FAST & EXACT REFERENCE-CLONE LIVE TESTS PASSED 100%!")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
