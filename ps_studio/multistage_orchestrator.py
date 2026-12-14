"""Dynamic Multi-Stage Design Orchestrator (V5.0 Step 2).

100% general-purpose across ALL design projects (zero hardcoded stage/brand/layer names):
1. Auto-detects large/multi-part design tasks (e.g. prompt referencing an asset folder
   from `AssetFolderScanner`, multi-section layout brief, or full design build from scratch),
   while keeping short 1–2 step prompts on the fast single-turn `DesignPlanner` path.
2. Stage 0 (Dynamic Decomposition): Calls `agy_cli` (`gemini-4-neon-medium`) with the user
   brief + READ-ONLY asset catalog + reference image(s) (if any) to dynamically split the
   project into 3–7 tailored stages: `[{stage_id, title_vi, goal, group_targets, assets_to_use}]`.
3. Stages 1 → N Loop:
   - Executes each stage via 100% Native Adobe Photoshop 2024 tools (`ps2024_bridge.py`).
   - Runs per-stage Reference-Aware Visual Self-QC (`Before` + `After` + optional `Reference`).
   - On `RETRY`: runs at most 1 silent refinement pass + MANDATORY Round 2 Visual Verification
     (NO blind PASS!). If Round 2 still fails, rolls back that stage cleanly (`undo(1)`) and
     records honest feedback.
   - Emits real-time stage progress events (`stage_index`, `total_stages`, `percent`,
     `stage_results`) for the Overlay progress bar.
4. Final Stage: Automatically calls `bridge.export_deliverables(...)` saving Master `.psd`,
   `.png`, `.jpg`, and `_report.json` 100% centralized inside `D:\\PhoToSop_AI_Studio\\projects\\<TenProject>\\`
   (keeping all external reference folders strictly READ-ONLY).
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .asset_folder_scanner import AssetFolderScanner
from .brain_provider import (
    BrainProvider,
    ContextDietPacket,
    compact_layer_tree,
    resize_image_for_context_diet,
)
from .brand_manager import BrandProfile
from .ps2024_bridge import PS2024Bridge
from .ps_state_watcher import PSStateWatcher


RichProgressCallback = Callable[..., None]


MULTISTAGE_PLANNER_PROMPT = """Bạn là Creative Director điều phối thiết kế chuyên nghiệp trên Adobe Photoshop 2024 Local.
Nhiệm vụ của bạn ở BƯỚC 0 là đọc toàn bộ yêu cầu người dùng, danh mục tài nguyên READ-ONLY (nếu có) và ảnh tham chiếu (nếu có) để **chia bài toán thiết kế thành 3 đến 7 chặng thực thi độc lập, tuần tự, rõ ràng**.

NGUYÊN TẮC BẮT BUỘC (TỔNG QUÁT CHO MỌI DỰ ÁN):
1. KHÔNG gắn cứng tên chặng, tên brand hay tên layer cố định — chia chặng 100% theo nhu cầu thực tế của prompt.
2. Số lượng chặng: **tối thiểu 3 chặng, tối đa 7 chặng** (gồm các chặng xây dựng từng lớp theo thứ tự từ dưới lên trên: cấu trúc/nền -> chủ thể/ảnh ghép -> hình khối/hiệu ứng -> chữ/typography -> tinh chỉnh ánh sáng/màu sắc nếu yêu cầu). KHÔNG cần tạo chặng xuất file vì hệ thống sẽ tự động chạy `export_deliverables` ở bước cuối cùng!
3. Nếu Photoshop chưa mở Project nào (hoặc prompt yêu cầu tạo thiết kế mới với kích thước cụ thể), điền `create_project: true`, `project_name` ngắn gọn không dấu, `canvas_width`, `canvas_height`, `resolution` (72 hoặc 300). Nếu đã có file/Project đang mở mà prompt muốn chỉnh tiếp trên file đó -> đặt `create_project: false`.
4. Luật Brand sắt: Mặc định KHÔNG có Brand nào trừ khi có block [ACTIVE BRAND GUIDELINE] bên dưới.
5. Thư mục ngoài là READ-ONLY: chỉ lấy `abs_path` làm nguồn đặt ảnh (`place_smart_object`), không bao giờ ghi ra thư mục ngoài.
6. Nếu có ảnh tham chiếu trong thư mục tài nguyên (ví dụ file reference/mockup/layout mẫu), ghi đường dẫn tuyệt đối của nó vào `reference_image_path` để các chặng sau đối chiếu trực tiếp.

TRẢ VỀ DUY NHẤT 1 OBJECT JSON HỢP LỆ (không markdown ngoài JSON):
{
  "summary_vi": "Tóm tắt chiến lược thiết kế tổng thể 1-2 câu",
  "create_project": true,
  "project_name": "Ten_Du_An_Ngan_Gon",
  "canvas_width": 1080,
  "canvas_height": 1080,
  "resolution": 72,
  "reference_image_path": null,
  "deliverable_stem": "Final_Design",
  "stages": [
    {
      "stage_id": "stage_1",
      "title_vi": "Tên chặng ngắn gọn bằng tiếng Việt (3-7 từ)",
      "goal": "Mục tiêu kỹ thuật cụ thể cần hoàn thành trong chặng này",
      "group_targets": ["[01] BACKGROUND & ENVIRONMENT"],
      "assets_to_use": ["D:/path/to/asset.png"]
    }
  ]
}"""


MULTISTAGE_STEP_EXEC_TEMPLATE = """Bạn đang thực thi **CHẶNG {stage_index}/{total_stages}: {stage_title}** trong quy trình thiết kế Đa Chặng trên Adobe Photoshop 2024 Local.

MỤC TIÊU CHẶNG HIỆN TẠI:
- Stage ID: {stage_id}
- Tên chặng: {stage_title}
- Mục tiêu cụ thể: {stage_goal}
- Nhóm Layer đích (`parent_group`): {group_targets}
- Tài nguyên ưu tiên dùng trong chặng này: {assets_to_use}

TIẾN ĐỘ CÁC CHẶNG KHÁC:
- Đã hoàn thành: {completed_summary}
- Sắp làm tiếp (KHÔNG làm sớm ở chặng này): {remaining_summary}

YÊU CẦU NGƯỜI DÙNG GỐC (để giữ thống nhất tổng thể):
{original_prompt}

QUY TẮC THỰC THI CHẶNG NÀY:
1. CHỈ thực thi đúng phạm vi của **Chặng {stage_index}/{total_stages}** (không làm trùng lặp layer đã tạo ở chặng trước, không làm phần của các chặng sau).
2. Dùng 100% công cụ Native Adobe Photoshop 2024 (tuyệt đối truyền `parent_group` cho mọi lệnh tạo layer để nằm gọn trong `[01]..[06]`).
3. Đối chiếu kỹ ảnh canvas hiện tại (Ảnh 1) và ảnh tham chiếu nếu có (Ảnh 2) để đặt đúng tỷ lệ, tọa độ, góc nghiêng (`transform_layer`), màu sắc, chữ nhiều dòng (`\\n` được cầu tự đổi sang `\\r`).
4. KHÔNG gọi `export_deliverables` ở đây — hệ thống tự động xuất ở bước cuối cùng sau khi mọi chặng đã qua Self-QC.
5. Trả về JSON với `"mode": "execute"` và mảng `"operations": [...]` cụ thể."""


MULTISTAGE_QC_TEMPLATE = """Bạn là Senior QA Art Director đang kiểm tra thị giác (Pass 2 Self-QC) cho **CHẶNG {stage_index}/{total_stages}: {stage_title}**.

ẢNH ĐÍNH KÈM:
- Ảnh 1: TRƯỚC CHẶNG NÀY (Before)
- Ảnh 2: SAU CHẶNG NÀY TRÊN PHOTOSHOP 2024 (After)
{reference_note}

THÔNG TIN CHẶNG:
- Mục tiêu chặng: {stage_goal}
- Yêu cầu gốc người dùng: {user_prompt}
- Operations đã chạy ở chặng này: {ops_json}
- Layer thay đổi thực tế ở chặng này: {changes_json}
- **BẢNG TỌA ĐỘ `bounds` THỰC TẾ CỦA CÁC LAYER CHẶNG NÀY (`[left, top, right, bottom]` theo pixel & % canvas):**
{bounds_table_json}
- Ghi chú vòng kiểm tra: {round_note}

QUY TẮC CHẤM NGHIÊM NGẶT (STAGE-SCOPED QC):
1. **PHẠM VI CHẶNG (BẮT BUỘC):** CHỈ đánh giá đúng mục tiêu và các layer thuộc **Chặng {stage_index}/{total_stages}** trong bảng tọa độ trên. **TUYỆT ĐỐI KHÔNG** trừ điểm hay yêu cầu rollback xóa bỏ một chặng đã làm tốt (ví dụ chặng chỉnh màu/ánh sáng cuối, chặng typography) chỉ vì một chặng trước đó bị thiếu hoặc chưa hoàn hảo!
2. **KIỂM TRA TỌA ĐỘ & KỸ THUẬT:** Dựa trực tiếp vào bảng `bounds_px` / `bounds_pct` ở trên và ảnh `After`: kiểm tra bố cục, tỷ lệ, góc nghiêng, nhóm Layer `parent_group`, lỗi tràn lề, lỗi chữ ô vuông (`▯`), chữ chồng chữ, CAF nhân bản rác, bết tối/cháy sáng.
3. **TÍNH TOÁN `fix_operations` THEO PIXEL THẬT:** Nếu cần sửa (`RETRY`), BẮT BUỘC dựa trên `bounds_px` thật ở trên để tính chính xác `x`, `y`, `dx`, `dy`, `width`, `max_width_px`, `font_size`, `scale_x/y` (hệ thống sẽ tự `undo(1)` chặng này trước khi chạy `fix_operations`, sau đó soi kiểm tra lại bằng mắt!).
4. **THANG ĐIỂM `score` (1–10) QUYẾT ĐỊNH NGƯỠNG ROLLBACK:**
   - `8–10`: Đạt chuẩn tốt -> trả `"verdict": "PASS"`.
   - `5–7`: Dùng được, chỉ lệch nhẹ vị trí/tỷ lệ nhỏ (có thể trả `"RETRY"` để tự tinh chỉnh chính xác hơn; nếu hết vòng retry hệ thống sẽ **GIỮ LẠI layer** kèm ghi chú chỉnh nhẹ, KHÔNG xóa trắng!).
   - `1–4`: Lỗi nặng không dùng được (chữ chồng chữ, vỡ bố cục nghiêm trọng, hỏng chủ thể, CAF rác nặng) -> trả `"RETRY"` (hoặc `"FAIL"` nếu không thể tự sửa); nếu hết vòng retry vẫn `<= 4`, hệ thống mới `undo()` xóa sạch chặng.

TRẢ VỀ DUY NHẤT 1 JSON:
{{
  "verdict": "PASS | RETRY | FAIL",
  "score": 8,
  "issues_vi": "Nhận xét ngắn gọn 1-2 câu về bố cục, tọa độ, chữ và kỷ luật layer của chặng này",
  "fix_operations": [],
  "tutorial_steps": []
}}"""


def _looks_like_simple_control_prompt(prompt: str) -> bool:
    low = (prompt or "").strip().lower()
    if not low:
        return True
    simple_prefixes = (
        "xóa project",
        "mở project",
        "đóng tab",
        "hoàn tác",
        "undo",
        "xem trước sau",
        "so sánh trước sau",
        "hướng dẫn tao",
        "chỉ tao",
        "tư vấn",
        "nhận xét ảnh",
    )
    return any(low.startswith(p) for p in simple_prefixes)


def _pick_reference_images_from_scan(folder_scan: Dict[str, Any], max_refs: int = 2) -> List[Path]:
    """Identify likely reference/layout preview images in a scanned READ-ONLY folder (generic keywords)."""
    candidates: List[Tuple[int, Path]] = []
    ref_keywords = ("ref", "reference", "mau", "mẫu", "layout", "mockup", "example", "sample", "guide", "brief")
    for folder in folder_scan.get("folders", []):
        for item in folder.get("files", []):
            if item.get("kind") != "image":
                continue
            p = Path(item["abs_path"])
            if not p.exists():
                continue
            rel_low = str(item.get("rel_path") or "").lower()
            score = 0
            if any(k in rel_low for k in ref_keywords):
                score += 10
            if score > 0:
                candidates.append((score, p))
    candidates.sort(key=lambda pair: -pair[0])
    return [p for _, p in candidates[:max_refs]]


class MultiStageOrchestrator:
    """Dynamic Multi-Stage Design Orchestrator (V5.0.1 — max_retries=2, live bounds, smart rollback)."""

    def __init__(
        self,
        planner: Any,
        max_retries: int = 2,
        rollback_score_threshold: float = 4.0,
    ) -> None:
        self.planner = planner
        self.brain: BrainProvider = planner.brain
        self.workspace = planner.workspace
        self.brand_mgr = planner.brand_mgr
        self.folder_scanner: AssetFolderScanner = planner.folder_scanner
        self.max_retries = max(0, int(max_retries))
        self.rollback_score_threshold = float(rollback_score_threshold)

    @staticmethod
    def _build_stage_bounds_table(
        fp_after: Optional[Dict[str, Any]],
        layer_changes: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Build exact live pixel & % canvas bounds table for layers created/modified in this stage."""
        doc_w = max(1, int((fp_after or {}).get("width") or 1080))
        doc_h = max(1, int((fp_after or {}).get("height") or 1080))
        touched_ids = {
            int(c["id"])
            for c in layer_changes
            if isinstance(c, dict) and c.get("id") is not None and c.get("status") in ("new", "modified")
        }
        stage_layers: List[Dict[str, Any]] = []
        for lyr in (fp_after or {}).get("layers", []):
            lid = lyr.get("id")
            if lid is None or int(lid) not in touched_ids:
                continue
            if lyr.get("is_group"):
                continue
            b = lyr.get("bounds") or [0, 0, 0, 0]
            l_px, t_px, r_px, b_px = int(b[0]), int(b[1]), int(b[2]), int(b[3])
            w_px, h_px = max(0, r_px - l_px), max(0, b_px - t_px)
            stage_layers.append(
                {
                    "id": int(lid),
                    "name": lyr.get("name"),
                    "kind": lyr.get("kind"),
                    "parent": lyr.get("parent_name"),
                    "bounds_px": [l_px, t_px, r_px, b_px],
                    "size_px": [w_px, h_px],
                    "bounds_pct": [
                        round((l_px / doc_w) * 100.0, 1),
                        round((t_px / doc_h) * 100.0, 1),
                        round((r_px / doc_w) * 100.0, 1),
                        round((b_px / doc_h) * 100.0, 1),
                    ],
                }
            )
        return {"canvas_px": [doc_w, doc_h], "stage_layers": stage_layers}

    @staticmethod
    def should_use_multistage(
        prompt: str,
        folder_scan: Optional[Dict[str, Any]] = None,
        attachments: Optional[Sequence[Path]] = None,
    ) -> bool:
        """Detect genuinely large/multi-part design briefs; keep short 1–2 edit prompts single-turn."""
        text = (prompt or "").strip()
        if not text or _looks_like_simple_control_prompt(text):
            return False

        low = text.lower()
        # Explicit opt-in keywords
        if any(k in low for k in ("đa chặng", "multi-stage", "multistage", "từng chặng")):
            return True

        # Asset folder detected with >= 2 resources + design/build intent
        has_folder_assets = bool(
            folder_scan
            and int(folder_scan.get("folder_count", 0)) >= 1
            and int(folder_scan.get("total_files", 0)) >= 2
        )
        design_verbs = (
            "thiết kế",
            "dựng",
            "tạo poster",
            "tạo banner",
            "tạo kv",
            "làm poster",
            "làm banner",
            "ghép",
            "bố cục",
            "hoàn chỉnh",
            "từ đầu",
            "xuất file",
            "campaign",
            "poster",
            "banner",
        )
        has_design_intent = any(v in low for v in design_verbs)
        if has_folder_assets and has_design_intent:
            return True

        # Long structured multi-requirement brief (>= 3 numbered/bulleted items or >= 280 chars + build intent)
        numbered_items = re.findall(r"(?m)^\s*(?:\d+[\.\)]|[-*•])\s+\S+", text)
        if len(numbered_items) >= 3 and has_design_intent:
            return True
        if len(text) >= 320 and has_design_intent and (len(attachments or []) >= 2 or len(numbered_items) >= 2):
            return True

        return False

    def _emit(
        self,
        cb: Optional[RichProgressCallback],
        stage: str,
        msg: str,
        meta: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.planner._emit_progress(cb, stage, msg, meta)

    def _plan_stages(
        self,
        prompt: str,
        folder_scan: Dict[str, Any],
        att_paths: List[Path],
        ref_images: List[Path],
        pdir: Optional[Path],
        active_brand: Optional[BrandProfile],
        app_info: Dict[str, Any],
        fp_before: Dict[str, Any],
        canvas_preview: Optional[Path],
    ) -> Tuple[bool, Optional[Dict[str, Any]], str, Optional[str]]:
        """Stage 0: Ask AI (`gemini-4-neon-medium`) to dynamically decompose the brief into 3–7 stages."""
        ref_ctx = AssetFolderScanner.format_prompt_context(folder_scan)
        inspect_atts: List[Path] = []
        seen_p: set[str] = set()
        for p in list(att_paths) + list(ref_images):
            if p.exists():
                k = str(p.resolve()).lower()
                if k not in seen_p:
                    seen_p.add(k)
                    inspect_atts.append(p)

        packet = ContextDietPacket(
            prompt=prompt,
            canvas_preview_path=canvas_preview,
            attachment_paths=inspect_atts[:4],
            layer_tree_slim=compact_layer_tree(fp_before),
            brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
            project_summary_lines=self.planner._build_project_summary_lines(pdir, active_brand, app_info),
            reference_assets_context=ref_ctx,
            system_instruction=MULTISTAGE_PLANNER_PROMPT,
        )
        resp = self.brain.generate(packet)
        if not resp.ok or not isinstance(resp.parsed_json, dict):
            return False, None, resp.provider, resp.error or "Không thể chia chặng thiết kế từ AI Brain."

        data = resp.parsed_json
        raw_stages = list(data.get("stages") or [])
        stages: List[Dict[str, Any]] = []
        for idx, s in enumerate(raw_stages[:7], start=1):
            if not isinstance(s, dict):
                continue
            title = str(s.get("title_vi") or s.get("title") or f"Chặng {idx}").strip()
            goal = str(s.get("goal") or title).strip()
            stages.append(
                {
                    "stage_id": str(s.get("stage_id") or f"stage_{idx}"),
                    "title_vi": title,
                    "goal": goal,
                    "group_targets": list(s.get("group_targets") or []),
                    "assets_to_use": list(s.get("assets_to_use") or []),
                }
            )
        if not stages:
            return False, None, resp.provider, "AI không xuất được danh sách chặng hợp lệ."
        data["stages"] = stages
        return True, data, resp.provider, None

    def _run_stage_visual_qc(
        self,
        bridge: PS2024Bridge,
        stage: Dict[str, Any],
        stage_index: int,
        total_stages: int,
        user_prompt: str,
        before_jpg: Optional[Path],
        after_jpg: Optional[Path],
        reference_img: Optional[Path],
        ops_executed: List[Dict[str, Any]],
        layer_changes: List[Dict[str, Any]],
        fp_before: Dict[str, Any],
        fp_after: Dict[str, Any],
        out_dir: Path,
        progress_cb: Optional[RichProgressCallback],
        base_meta: Dict[str, Any],
    ) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]], Optional[Path]]:
        """Stage-Scoped Visual Self-QC with up to `max_retries=2`, live `bounds` feedback & smart rollback.

        Smart Rollback Threshold:
        - Up to `self.max_retries` (default 2) visual retry passes, passing live `bounds_px`/`bounds_pct`
          each round so AI computes exact pixel corrections instead of guessing.
        - Returns `PASS` / `PASS_AFTER_RETRY` ONLY when a visual QC round genuinely returns `verdict == "PASS"`.
        - If still not PASS after exhausting retries (or no fix_ops):
          * `score <= rollback_score_threshold` (default 4): severe/unusable -> `bridge.undo(1)` -> `ROLLED_BACK_FAIL`.
          * `score > rollback_score_threshold` (i.e. `score >= 5`): usable with minor nudge -> KEEP layer(s) on
            Photoshop with clear note -> `KEPT_WITH_NOTE` (NEVER wipes usable work!).
        """
        from .design_planner import SUPPORTED_BATCH_OPS, _compute_layer_change_badges

        if not self.planner.enable_self_qc or not before_jpg or not after_jpg or not after_jpg.exists():
            return "SKIPPED", {}, layer_changes, after_jpg

        ref_note = (
            "- Ảnh 3: ẢNH THAM CHIẾU / LAYOUT MẪU (Reference) — dùng để đối chiếu bố cục, tỷ lệ, góc nghiêng & thẩm mỹ."
            if (reference_img and reference_img.exists())
            else "- (Không có ảnh tham chiếu riêng — chấm trực tiếp theo ảnh Before/After và mục tiêu chặng.)"
        )

        cur_ops = list(ops_executed)
        cur_changes = list(layer_changes)
        cur_fp_after = fp_after
        cur_after_jpg = after_jpg
        retries_used = 0
        history_rounds: List[Dict[str, Any]] = []

        def _parse_score(data: Dict[str, Any], default: float = 3.0) -> float:
            try:
                val = data.get("score")
                if val is None:
                    return default
                return float(val)
            except Exception:
                return default

        def _finalize_unresolved(latest_data: Dict[str, Any]) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]], Optional[Path]]:
            score_val = _parse_score(latest_data, default=3.0)
            latest_data["retries_used"] = retries_used
            latest_data["rounds"] = history_rounds
            latest_data["final_score"] = score_val

            if score_val <= self.rollback_score_threshold:
                # Severe / unusable defect (`score <= 4`) -> rollback this stage cleanly!
                try:
                    bridge.undo(1)
                except Exception as u_exc:
                    latest_data["rollback_error"] = str(u_exc)
                latest_data["rolled_back"] = True
                latest_data["round2_verified"] = False
                return "ROLLED_BACK_FAIL", latest_data, [], before_jpg

            # Usable (`score >= 5`, only minor offset/tweak) -> KEEP layers on Photoshop + clear note!
            latest_data["rolled_back"] = False
            latest_data["needs_minor_tweak"] = True
            note = str(latest_data.get("issues_vi") or "Chặng đã dựng ổn, chỉ cần nhích nhẹ vị trí nếu muốn.").strip()
            latest_data["issues_vi"] = f"Giữ lại layer (điểm {score_val:g}/10 — chỉ cần chỉnh nhẹ tay): {note}"
            return "KEPT_WITH_NOTE", latest_data, cur_changes, cur_after_jpg

        for round_idx in range(0, self.max_retries + 1):
            bounds_table = self._build_stage_bounds_table(cur_fp_after, cur_changes)
            if round_idx == 0:
                round_note = f"Vòng kiểm tra lần 1 (tối đa {self.max_retries} vòng tự sửa kèm tọa độ bounds thật)."
                self._emit(
                    progress_cb,
                    "multistage_qc",
                    f"Đang Self-QC Chặng {stage_index}/{total_stages}: {stage['title_vi']}...",
                    base_meta,
                )
            else:
                round_note = (
                    f"VÒNG KIỂM TRA LẦN {round_idx + 1} (sau Retry {round_idx}/{self.max_retries}) — "
                    "chỉ trả PASS nếu ảnh After mới thực sự đạt chuẩn; nếu còn lỗi nhẹ (score 5–7) hệ thống sẽ giữ lại kèm ghi chú khi hết lượt, chỉ rollback khi score <= 4."
                )
                self._emit(
                    progress_cb,
                    f"multistage_qc{round_idx + 1}",
                    f"Đang soi kiểm tra lần {round_idx + 1} Chặng {stage_index}/{total_stages}: {stage['title_vi']}...",
                    base_meta,
                )

            qc_prompt = MULTISTAGE_QC_TEMPLATE.format(
                stage_index=stage_index,
                total_stages=total_stages,
                stage_title=stage["title_vi"],
                reference_note=ref_note,
                stage_goal=stage["goal"],
                user_prompt=user_prompt,
                ops_json=json.dumps(cur_ops, ensure_ascii=False),
                changes_json=json.dumps(cur_changes, ensure_ascii=False),
                bounds_table_json=json.dumps(bounds_table, ensure_ascii=False),
                round_note=round_note,
            )
            resp = self.brain.generate_visual_qc(before_jpg, cur_after_jpg, qc_prompt, reference_image_path=reference_img)
            if not resp.ok or not isinstance(resp.parsed_json, dict):
                err_data = {"error": resp.error or f"Stage Self-QC round {round_idx + 1} parse error", "score": 5}
                history_rounds.append({"round": round_idx + 1, "verdict": "WARN", "bounds_sent": bounds_table})
                if round_idx == 0:
                    return "WARN", err_data, cur_changes, cur_after_jpg
                return _finalize_unresolved(err_data)

            qc_data = dict(resp.parsed_json)
            verdict = str(qc_data.get("verdict") or "PASS").strip().upper()
            history_rounds.append(
                {
                    "round": round_idx + 1,
                    "verdict": verdict,
                    "score": qc_data.get("score"),
                    "issues_vi": qc_data.get("issues_vi"),
                    "bounds_sent": bounds_table,
                }
            )

            if verdict == "PASS":
                qc_data["retries_used"] = retries_used
                qc_data["rounds"] = history_rounds
                if retries_used > 0:
                    qc_data["retried"] = True
                    qc_data["round2_verified"] = True
                    return "PASS_AFTER_RETRY", qc_data, cur_changes, cur_after_jpg
                return "PASS", qc_data, cur_changes, cur_after_jpg

            # If we already exhausted all `max_retries`, apply smart rollback threshold now
            if round_idx >= self.max_retries:
                return _finalize_unresolved(qc_data)

            # Extract valid `fix_operations` for the next retry pass
            fix_ops = [
                op
                for op in (qc_data.get("fix_operations") or [])
                if isinstance(op, dict) and op.get("op") in SUPPORTED_BATCH_OPS and op.get("op") != "export_deliverables"
            ]
            fix_ops = self.planner._deduplicate_adjustment_ops(fix_ops, fp_before, locked_layer_id=None)
            if verdict == "FAIL" or not fix_ops:
                return _finalize_unresolved(qc_data)

            # Execute Retry pass `retries_used + 1` using exact `bounds` feedback
            retries_used += 1
            self._emit(
                progress_cb,
                "multistage_retry",
                f"Self-QC Chặng {stage_index}/{total_stages} đang tinh chỉnh lần {retries_used}/{self.max_retries} (theo tọa độ bounds thật)...",
                base_meta,
            )
            retry_committed = False
            try:
                bridge.undo(1)
                bridge.execute_batch(f"Stage {stage_index}/{total_stages}: {stage['title_vi']} (Retry {retries_used})", fix_ops)
                retry_committed = True
                cur_ops = fix_ops
                cur_fp_after = bridge.get_layer_tree_fingerprint()
                cur_changes = _compute_layer_change_badges(fp_before, cur_fp_after, fix_ops)
                raw_next = out_dir / f"_ms_stage{stage_index}_retry{retries_used}_1024.png"
                bridge.export_png(raw_next, max_dim=1024)
                cur_after_jpg = resize_image_for_context_diet(raw_next, max_dim=1024, out_dir=out_dir)
            except Exception as exc:
                if retry_committed:
                    try:
                        bridge.undo(1)
                    except Exception:
                        pass
                qc_data["retried"] = True
                qc_data["retries_used"] = retries_used
                qc_data["retry_error"] = str(exc)
                qc_data["rolled_back"] = True
                qc_data["rounds"] = history_rounds
                return "ROLLED_BACK_FAIL", qc_data, [], before_jpg

        return "WARN", {"rounds": history_rounds}, cur_changes, cur_after_jpg

    def run(
        self,
        bridge: PS2024Bridge,
        project_dir: Optional[Path],
        prompt: str,
        att_paths: List[Path],
        folder_scan: Dict[str, Any],
        progress_cb: Optional[RichProgressCallback] = None,
        t0: Optional[float] = None,
    ) -> Any:
        """Execute full dynamic Multi-Stage workflow (Stage 0 -> Stages 1..N -> Export Deliverables)."""
        from .design_planner import (
            PlannerTurnResult,
            SUPPORTED_BATCH_OPS,
            V42_SYSTEM_PROMPT,
            _compute_layer_change_badges,
        )

        start_ts = t0 if t0 is not None else time.time()
        pdir = Path(project_dir) if project_dir else None
        app_info = bridge.get_app_info()
        has_doc = int(app_info.get("documents_count", 0)) > 0

        if pdir is None and has_doc and app_info.get("active_path"):
            pdir = self.workspace.find_project_for_document_path(app_info["active_path"])

        active_brand = (
            self.brand_mgr.get_project_active_brand(pdir)
            if (pdir and (pdir / "project_meta.json").exists())
            else None
        )
        fp_initial = bridge.get_layer_tree_fingerprint() if has_doc else {"has_document": False, "layers": []}
        ctx_dir = (pdir / "autosave") if (pdir and pdir.exists()) else self.planner._tmp_ctx_dir
        ctx_dir.mkdir(parents=True, exist_ok=True)

        canvas_initial: Optional[Path] = None
        if has_doc:
            try:
                raw_init = ctx_dir / "_ms_initial_1024.png"
                bridge.export_png(raw_init, max_dim=1024)
                canvas_initial = resize_image_for_context_diet(raw_init, max_dim=1024, out_dir=ctx_dir)
            except Exception:
                canvas_initial = None

        ref_images = _pick_reference_images_from_scan(folder_scan, max_refs=2)
        if not ref_images and att_paths:
            ref_images = [p for p in att_paths if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")][:1]

        # ------------------------------------------------------------------
        # Stage 0: Dynamic Stage Decomposition
        # ------------------------------------------------------------------
        self._emit(
            progress_cb,
            "multistage_plan",
            "Bước 0: AI đang đọc kho tài nguyên & chia chặng thiết kế động...",
            {"stage_index": 0, "total_stages": 0, "percent": 4, "multistage": True},
        )
        ok_plan, plan_data, provider_used, plan_err = self._plan_stages(
            prompt=prompt,
            folder_scan=folder_scan,
            att_paths=att_paths,
            ref_images=ref_images,
            pdir=pdir,
            active_brand=active_brand,
            app_info=app_info,
            fp_before=fp_initial,
            canvas_preview=canvas_initial,
        )
        if not ok_plan or not plan_data:
            return PlannerTurnResult(
                ok=False,
                mode="error",
                reply_vi=f"Không thể lập kế hoạch Đa Chặng từ AI Brain ({provider_used}): {plan_err}",
                provider_used=provider_used,
                elapsed_sec=round(time.time() - start_ts, 2),
                error=plan_err,
            )

        stages: List[Dict[str, Any]] = plan_data["stages"]
        total_stages = len(stages)
        project_event: Optional[Dict[str, Any]] = None

        # Resolve primary reference image for per-stage visual comparison
        primary_ref: Optional[Path] = None
        if plan_data.get("reference_image_path"):
            cand_ref = Path(str(plan_data["reference_image_path"]))
            if cand_ref.exists() and cand_ref.is_file():
                primary_ref = cand_ref
        if primary_ref is None and ref_images:
            primary_ref = ref_images[0]

        # Auto-create managed Project inside `projects/` if requested or if PS is on Home Screen
        need_create_proj = bool(plan_data.get("create_project")) and (pdir is None or not has_doc)
        if not has_doc:
            need_create_proj = True

        if need_create_proj:
            proj_name = str(plan_data.get("project_name") or "MultiStage_Design").strip()
            cw = int(plan_data.get("canvas_width") or 1080)
            ch = int(plan_data.get("canvas_height") or 1080)
            dpi = float(plan_data.get("resolution") or 72.0)
            self._emit(
                progress_cb,
                "multistage_init_project",
                f"Đang tạo Project {proj_name} ({cw}×{ch}px) & 6 Group chuẩn trên Photoshop 2024...",
                {"stage_index": 0, "total_stages": total_stages, "percent": 8, "multistage": True},
            )
            pdir, meta = self.workspace.create_project(
                name=proj_name,
                preset=None,
                width=cw,
                height=ch,
                resolution=dpi,
                bridge=bridge,
                active_brand=None,
                init_standard_groups=True,
            )
            ctx_dir = pdir / "autosave"
            ctx_dir.mkdir(parents=True, exist_ok=True)
            has_doc = True
            project_event = {
                "action": "created",
                "project_dir": str(pdir),
                "project_id": meta.project_id,
                "name": meta.name,
            }
            PSStateWatcher(pdir).record_ai_checkpoint(bridge, label="multistage_project_created")
            app_info = bridge.get_app_info()

        # Log user prompt in project chat_history if managed
        doc_key = self.planner.resolve_doc_session_key(pdir, app_info)
        if pdir and (pdir / "project_meta.json").exists():
            self.workspace.append_chat_message(
                pdir,
                role="user",
                content=prompt,
                attachments=[str(p) for p in att_paths],
                extra={"multistage": True, "total_stages": total_stages, "doc_key": doc_key},
            )

        # ------------------------------------------------------------------
        # Loop Stages 1 -> N
        # ------------------------------------------------------------------
        ref_ctx = AssetFolderScanner.format_prompt_context(folder_scan)
        stage_results: List[Dict[str, Any]] = []
        all_layer_changes: List[Dict[str, Any]] = []
        last_qc_bundle: Optional[Dict[str, Any]] = None
        last_tutorial_steps: List[Dict[str, Any]] = []

        for idx, st in enumerate(stages, start=1):
            st_t0 = time.time()
            pct_start = int(round(((idx - 0.65) / (total_stages + 1)) * 100))
            base_meta = {
                "multistage": True,
                "stage_index": idx,
                "total_stages": total_stages,
                "stage_title": st["title_vi"],
                "percent": max(10, min(92, pct_start)),
                "stage_results": list(stage_results),
            }
            self._emit(
                progress_cb,
                "multistage_exec",
                f"Đang chạy Chặng {idx}/{total_stages}: {st['title_vi']}...",
                base_meta,
            )

            fp_before_st = bridge.get_layer_tree_fingerprint()
            before_st_jpg: Optional[Path] = None
            try:
                raw_b = ctx_dir / f"_ms_stage{idx}_before_1024.png"
                bridge.export_png(raw_b, max_dim=1024)
                before_st_jpg = resize_image_for_context_diet(raw_b, max_dim=1024, out_dir=ctx_dir)
            except Exception:
                before_st_jpg = None

            completed_summary = (
                "; ".join(f"Chặng {r['stage_index']} ({r['title_vi']}): {r['self_qc_verdict']}" for r in stage_results)
                if stage_results
                else "Chưa có (đây là chặng đầu tiên)"
            )
            remaining_summary = (
                "; ".join(f"Chặng {j}: {stages[j - 1]['title_vi']}" for j in range(idx + 1, total_stages + 1))
                if idx < total_stages
                else "Không còn (đây là chặng thiết kế cuối trước khi xuất file)"
            )

            stage_prompt = MULTISTAGE_STEP_EXEC_TEMPLATE.format(
                stage_index=idx,
                total_stages=total_stages,
                stage_id=st["stage_id"],
                stage_title=st["title_vi"],
                stage_goal=st["goal"],
                group_targets=json.dumps(st.get("group_targets") or [], ensure_ascii=False),
                assets_to_use=json.dumps(st.get("assets_to_use") or [], ensure_ascii=False),
                completed_summary=completed_summary,
                remaining_summary=remaining_summary,
                original_prompt=prompt,
            )

            stage_atts: List[Path] = []
            if primary_ref and primary_ref.exists():
                stage_atts.append(primary_ref)

            st_packet = ContextDietPacket(
                prompt=stage_prompt,
                canvas_preview_path=before_st_jpg,
                attachment_paths=stage_atts,
                layer_tree_slim=compact_layer_tree(fp_before_st),
                brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
                project_summary_lines=self.planner._build_project_summary_lines(pdir, active_brand, app_info),
                reference_assets_context=ref_ctx,
                system_instruction=V42_SYSTEM_PROMPT,
            )
            st_resp = self.brain.generate(st_packet)
            if not st_resp.ok or not isinstance(st_resp.parsed_json, dict):
                stage_results.append(
                    {
                        "stage_index": idx,
                        "stage_id": st["stage_id"],
                        "title_vi": st["title_vi"],
                        "ok": False,
                        "ops_count": 0,
                        "self_qc_verdict": "ERROR",
                        "issues_vi": st_resp.error or "AI không trả JSON hợp lệ cho chặng này.",
                        "elapsed_sec": round(time.time() - st_t0, 2),
                    }
                )
                continue

            st_plan = st_resp.parsed_json
            raw_ops = list(st_plan.get("operations") or [])
            valid_ops = [
                op
                for op in raw_ops
                if isinstance(op, dict) and op.get("op") in SUPPORTED_BATCH_OPS and op.get("op") != "export_deliverables"
            ]
            valid_ops = self.planner._deduplicate_adjustment_ops(valid_ops, fp_before_st, locked_layer_id=None)

            st_changes: List[Dict[str, Any]] = []
            after_st_jpg = before_st_jpg
            st_verdict = "SKIPPED"
            st_qc_detail: Dict[str, Any] = {}

            if valid_ops:
                try:
                    bridge.execute_batch(f"Stage {idx}/{total_stages}: {st['title_vi']}", valid_ops)
                    fp_after_st = bridge.get_layer_tree_fingerprint()
                    st_changes = _compute_layer_change_badges(fp_before_st, fp_after_st, valid_ops)
                    raw_a = ctx_dir / f"_ms_stage{idx}_after_1024.png"
                    bridge.export_png(raw_a, max_dim=1024)
                    after_st_jpg = resize_image_for_context_diet(raw_a, max_dim=1024, out_dir=ctx_dir)

                    st_verdict, st_qc_detail, st_changes, after_st_jpg = self._run_stage_visual_qc(
                        bridge=bridge,
                        stage=st,
                        stage_index=idx,
                        total_stages=total_stages,
                        user_prompt=prompt,
                        before_jpg=before_st_jpg,
                        after_jpg=after_st_jpg,
                        reference_img=primary_ref,
                        ops_executed=valid_ops,
                        layer_changes=st_changes,
                        fp_before=fp_before_st,
                        fp_after=fp_after_st,
                        out_dir=ctx_dir,
                        progress_cb=progress_cb,
                        base_meta=base_meta,
                    )
                except Exception as exc:
                    st_verdict = "ERROR"
                    st_qc_detail = {"error": str(exc)}

            if st_verdict == "ROLLED_BACK_FAIL" and st_qc_detail.get("tutorial_steps"):
                last_tutorial_steps = self.planner._normalize_tutorial_steps(st_qc_detail["tutorial_steps"])

            all_layer_changes.extend([c for c in st_changes if c.get("status") in ("new", "modified")])
            st_elapsed = round(time.time() - st_t0, 2)

            # Persist per-stage QC audit bundle
            last_qc_bundle = self.planner._write_qc_audit_bundle(
                pdir,
                before_st_jpg,
                after_st_jpg,
                {
                    "document_name": app_info.get("active_document") or "",
                    "multistage": True,
                    "stage_index": idx,
                    "total_stages": total_stages,
                    "stage_id": st["stage_id"],
                    "stage_title": st["title_vi"],
                    "user_prompt": prompt,
                    "provider_used": st_resp.provider,
                    "thinking_vi": str(st_plan.get("thinking_vi") or ""),
                    "operations": valid_ops,
                    "layer_changes": st_changes,
                    "self_qc_verdict": st_verdict,
                    "self_qc_detail": st_qc_detail,
                    "elapsed_sec": st_elapsed,
                },
            )

            stage_results.append(
                {
                    "stage_index": idx,
                    "stage_id": st["stage_id"],
                    "title_vi": st["title_vi"],
                    "ok": st_verdict in ("PASS", "PASS_AFTER_RETRY", "KEPT_WITH_NOTE", "SKIPPED", "WARN"),
                    "ops_count": len(valid_ops),
                    "self_qc_verdict": st_verdict,
                    "score": st_qc_detail.get("final_score", st_qc_detail.get("score")),
                    "retries_used": int(st_qc_detail.get("retries_used", 0)),
                    "issues_vi": str(st_qc_detail.get("issues_vi") or st_qc_detail.get("error") or ""),
                    "qc_turn_id": last_qc_bundle["turn_id"] if last_qc_bundle else None,
                    "elapsed_sec": st_elapsed,
                }
            )
            pct_done = int(round((idx / (total_stages + 1)) * 100))
            self._emit(
                progress_cb,
                "multistage_stage_done",
                f"Xong Chặng {idx}/{total_stages}: {st['title_vi']} • Self-QC {st_verdict}",
                {
                    "multistage": True,
                    "stage_index": idx,
                    "total_stages": total_stages,
                    "stage_title": st["title_vi"],
                    "percent": min(94, pct_done),
                    "stage_results": list(stage_results),
                },
            )

        # ------------------------------------------------------------------
        # Final Stage: Auto Export Deliverables 100% Inside `projects/`
        # ------------------------------------------------------------------
        self._emit(
            progress_cb,
            "multistage_export",
            "Chặng cuối: Đang xuất Master .psd, .png, .jpg & báo cáo vào thư mục Project...",
            {
                "multistage": True,
                "stage_index": total_stages,
                "total_stages": total_stages,
                "percent": 96,
                "stage_results": list(stage_results),
            },
        )
        deliverables: Dict[str, Any] = {}
        try:
            deliverables = bridge.export_deliverables(
                project_dir=pdir,
                stem=str(plan_data.get("deliverable_stem") or (pdir.name if pdir else "Final_Design")),
                hide_reference_layers=True,
                save_psd=True,
                export_png=True,
                export_jpg=True,
                write_report=True,
                workspace_root=self.planner.workspace_root,
            )
        except Exception as exc:
            deliverables = {"ok": False, "error": str(exc)}

        snap_id: Optional[str] = None
        if pdir and (pdir / "project_meta.json").exists():
            try:
                snap = self.workspace.create_snapshot(pdir, bridge, label="multistage_final", save_psd=False)
                snap_id = snap.snapshot_id
                PSStateWatcher(pdir).record_ai_checkpoint(bridge, label="multistage_done")
            except Exception:
                pass

        passed_cnt = sum(1 for r in stage_results if r["self_qc_verdict"] in ("PASS", "PASS_AFTER_RETRY"))
        kept_cnt = sum(1 for r in stage_results if r["self_qc_verdict"] == "KEPT_WITH_NOTE")
        rolled_cnt = sum(1 for r in stage_results if r["self_qc_verdict"] == "ROLLED_BACK_FAIL")
        overall_verdict = (
            "PASS"
            if rolled_cnt == 0 and kept_cnt == 0 and passed_cnt > 0
            else ("WARN" if (passed_cnt + kept_cnt) > 0 else "ROLLED_BACK_FAIL")
        )

        lines = [
            f"Đã hoàn tất quy trình **Đa Chặng ({total_stages} chặng)** trên Adobe Photoshop 2024 Local:",
        ]
        for r in stage_results:
            v = r["self_qc_verdict"]
            icon = (
                "✓"
                if v in ("PASS", "PASS_AFTER_RETRY")
                else ("⚠" if v == "KEPT_WITH_NOTE" else ("↩" if v == "ROLLED_BACK_FAIL" else "•"))
            )
            note = f" — {r['issues_vi']}" if r.get("issues_vi") else ""
            lines.append(f"- {icon} **Chặng {r['stage_index']}/{total_stages}: {r['title_vi']}** (`Self-QC {v}`){note}")

        if deliverables.get("ok"):
            lines.append("")
            lines.append("**Thành phẩm đã lưu gọn trong `projects/`:**")
            if deliverables.get("psd_path"):
                lines.append(f"- Master PSD: `{Path(deliverables['psd_path']).name}`")
            if deliverables.get("png_path"):
                lines.append(f"- PNG: `{Path(deliverables['png_path']).name}`")
            if deliverables.get("jpg_path"):
                lines.append(f"- JPG: `{Path(deliverables['jpg_path']).name}`")

        reply_vi = "\n".join(lines)
        total_elapsed = round(time.time() - start_ts, 2)

        if pdir and (pdir / "project_meta.json").exists():
            self.workspace.append_chat_message(
                pdir,
                role="assistant",
                content=reply_vi,
                extra={
                    "mode": "execute",
                    "multistage": True,
                    "stage_results": stage_results,
                    "deliverables": deliverables,
                    "doc_key": doc_key,
                },
            )

        self._emit(
            progress_cb,
            "done",
            "Hoàn tất toàn bộ Đa Chặng & xuất thành phẩm.",
            {"multistage": True, "stage_index": total_stages, "total_stages": total_stages, "percent": 100, "stage_results": stage_results},
        )

        return PlannerTurnResult(
            ok=True,
            mode="hybrid" if last_tutorial_steps else "execute",
            reply_vi=reply_vi,
            thinking_vi=str(plan_data.get("summary_vi") or f"Đã điều phối {total_stages} chặng động."),
            active_brand=active_brand.brand_slug if active_brand else None,
            provider_used=provider_used,
            snapshot_id=snap_id,
            layer_changes=all_layer_changes[-12:],
            tutorial_steps=last_tutorial_steps,
            project_event=project_event,
            plan_json={"multistage_plan": plan_data, "stage_results": stage_results, "deliverables": deliverables},
            execution_result={"multistage": True, "stage_results": stage_results, "deliverables": deliverables},
            self_qc_verdict=overall_verdict,
            self_qc_detail={"multistage": True, "passed_stages": passed_cnt, "total_stages": total_stages, "stage_results": stage_results},
            qc_audit=last_qc_bundle,
            stage_results=stage_results,
            deliverables=deliverables if deliverables.get("ok") else None,
            elapsed_sec=total_elapsed,
        )
