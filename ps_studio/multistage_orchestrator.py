"""Dynamic Multi-Stage Design Orchestrator (V5.1 — Zero-Drop Production Engine).

100% general-purpose across ALL design projects (zero hardcoded stage/brand/layer names):
1. Auto-detects large/multi-part design tasks (e.g. prompt referencing an asset folder
   from `AssetFolderScanner`, multi-section layout brief, or full design build from scratch),
   while keeping short 1–2 step prompts on the fast single-turn `DesignPlanner` path.
2. Stage 0 (Dynamic Decomposition): Calls `agy_cli` (`gemini-4-neon-medium`) to split the
   brief into focused stages (<= 8–10 ops/stage). Automatically separates "container/card
   frames" (Stage A) from "inner icons/text placed by real canvas bounds" (Stage B), and
   locks exact top-to-bottom Group Z-Order (`group_order_top_to_bottom`) + `required_groups`.
3. Stages 1 → N Loop:
   - Injects the live canvas `bounds` table (`bounds_px`, `center_px`, `suggested_inner_max_width_px`)
     into EVERY stage before planning so child elements sit accurately inside containers.
   - Atomically enforces Group Z-Order (`enforce_group_order`) and Vietnamese Text
     Line-Spacing Guard (`enforce_text_line_spacing`) inside each stage's `suspendHistory`.
   - Runs Stage-Scoped Visual Self-QC (`max_retries=2`) with live `bounds` feedback and
     Smart Rollback (`score <= 4` rollback, `score >= 5` keep with note).
4. Zero-Drop Recovery Pass & Completeness Gate:
   - Any stage still failing (`ROLLED_BACK_FAIL` / `ERROR`) after `max_retries=2` automatically
     triggers 1 Recovery Pass splitting it into 2 simpler micro-stages (Geometry/Smart Object
     first → Text/Icon by real `bounds` second).
   - Before `export_deliverables`, verifies every stage and every mandatory Group/component:
     returns `COMPLETED` only when all required components are present; otherwise returns
     `INCOMPLETE` with the exact list of missing items (never fakes completion).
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
    DEFAULT_AGY_MODEL,
    DEFAULT_AGY_QC_MODEL,
    _overlay_coordinate_grid,
    compact_layer_tree,
    overlay_coordinate_grid,
    resize_image_for_context_diet,
)
from .brand_manager import BrandProfile
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS
from .ps_state_watcher import PSStateWatcher


RichProgressCallback = Callable[..., None]


MULTISTAGE_PLANNER_PROMPT = """Bạn là Creative Director điều phối thiết kế chuyên nghiệp trên Adobe Photoshop 2024 Local.
Nhiệm vụ của bạn ở BƯỚC 0 là đọc toàn bộ yêu cầu người dùng, danh mục tài nguyên READ-ONLY (nếu có) và ảnh tham chiếu (nếu có) để **chia bài toán thiết kế thành 3 đến 9 chặng thực thi nhỏ gọn, độc lập, tuần tự, rõ ràng**.

NGUYÊN TẮC BẮT BUỘC (TỔNG QUÁT CHO MỌI DỰ ÁN — 0% HARDCODE):
1. KHÔNG gắn cứng tên chặng, tên brand hay tên layer cố định — chia chặng 100% theo nhu cầu thực tế của prompt.
2. **GIỚI HẠN ĐỘ PHỨC TẠP (`<= 8–10 ops/chặng`):** Mỗi chặng chỉ làm một nhóm việc nhỏ gọn (tối đa khoảng 8–10 lệnh Photoshop). KHÔNG nhồi quá nhiều hình khối + ảnh + chữ vào 1 chặng.
3. **TÁCH KHUNG CHỨA & NỘI DUNG BÊN TRONG (CONTAINER-FIRST / CONTENT-SECOND):**
   - Với mọi cụm thiết kế gồm "khung/thẻ/hộp chứa + icon/chữ bên trong" (ví dụ danh sách thẻ tính năng, badge có chữ, nút CTA, khung giá, banner có ô thông tin...): **BẮT BUỘC tách thành 2 chặng liên tiếp**:
     * **Chặng A (Khung chứa):** Dựng các khung/thẻ (`add_shape_layer` / `place_smart_object`), góc xoay/nghiêng (`transform_layer`), gradient & đổ bóng (`layer_style`).
     * **Chặng B (Nội dung theo `bounds` thật):** Hệ thống sẽ tự đọc bảng tọa độ `bounds` pixel thật của các khung vừa tạo ở Chặng A rồi truyền vào Chặng B để bạn đặt icon & chữ vào đúng tâm khung với `max_width_px` bằng **75%–82%** chiều rộng khung (chống chạm icon & tràn mép).
4. **KHÓA THỨ TỰ CHỒNG LỚP Z-ORDER (`group_order_top_to_bottom`):**
   - Xuất mảng `group_order_top_to_bottom` liệt kê TẤT CẢ các Group cấp cao nhất theo đúng thứ tự **TỪ TRÊN XUỐNG DƯỚI** (phần tử `[0]` nằm trên cùng/phía trước, phần tử cuối nằm dưới cùng/phía sau — khớp đúng thứ tự prompt yêu cầu hoặc thứ tự chuẩn `[06]..[01]`). Hệ thống sẽ tự động khóa cứng Z-Order này sau MỖI chặng để không bao giờ bị Group tạo sau đè che Group phía trước!
   - Xuất mảng `required_groups` liệt kê các Group bắt buộc phải có thành phần trước khi hoàn tất.
5. KHÔNG cần tạo chặng xuất file vì hệ thống sẽ tự động chạy `export_deliverables` ở bước cuối cùng sau Cổng Kiểm Tra Đủ Thành Phần.
6. Nếu Photoshop chưa mở Project nào (hoặc prompt yêu cầu tạo thiết kế mới với kích thước cụ thể), điền `create_project: true`, `project_name` ngắn gọn không dấu, `canvas_width`, `canvas_height`, `resolution` (72 hoặc 300).
7. Luật Brand sắt: Mặc định KHÔNG có Brand nào trừ khi có block [ACTIVE BRAND GUIDELINE] bên dưới.
8. Thư mục ngoài là READ-ONLY: chỉ lấy `abs_path` làm nguồn đặt ảnh (`place_smart_object`), không bao giờ ghi ra thư mục ngoài.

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
  "group_order_top_to_bottom": [
    "[06] GLOBAL COLOR GRADING",
    "[05] TYPOGRAPHY & BADGES",
    "[04] ATMOSPHERE & LIGHT EFFECTS",
    "[03] MAIN SUBJECTS (SMART OBJECTS)",
    "[02] SHADOWS (CONTACT & CAST)",
    "[01] BACKGROUND & ENVIRONMENT"
  ],
  "required_groups": [
    "[01] BACKGROUND & ENVIRONMENT",
    "[03] MAIN SUBJECTS (SMART OBJECTS)",
    "[05] TYPOGRAPHY & BADGES"
  ],
  "stages": [
    {
      "stage_id": "stage_1",
      "title_vi": "Tên chặng ngắn gọn bằng tiếng Việt (3-7 từ)",
      "goal": "Mục tiêu kỹ thuật cụ thể cần hoàn thành trong chặng này (<= 8-10 lệnh)",
      "group_targets": ["[01] BACKGROUND & ENVIRONMENT"],
      "assets_to_use": ["D:/path/to/asset.png"],
      "max_ops_hint": 8
    }
  ]
}"""


MULTISTAGE_STEP_EXEC_TEMPLATE = """Bạn đang thực thi **CHẶNG {stage_index}/{total_stages}: {stage_title}** trong quy trình thiết kế Đa Chặng trên Adobe Photoshop 2024 Local.

MỤC TIÊU CHẶNG HIỆN TẠI:
- Stage ID: {stage_id}
- Tên chặng: {stage_title}
- Mục tiêu cụ thể: {stage_goal}
- Nhóm Layer đích (`parent_group`): {group_targets}
- Thứ tự Z-Order các Group từ TRÊN xuống DƯỚI (hệ thống tự khóa sau chặng): {group_order_json}
- Tài nguyên ưu tiên dùng trong chặng này: {assets_to_use}

BẢNG TỌA ĐỘ `bounds` THỰC TẾ CÁC LAYER ĐANG CÓ TRÊN CANVAS (ĐỂ CĂN CHÍNH XÁC THEO PIXEL):
{canvas_bounds_table_json}

TIẾN ĐỘ CÁC CHẶNG KHÁC:
- Đã hoàn thành: {completed_summary}
- Sắp làm tiếp (KHÔNG làm sớm ở chặng này): {remaining_summary}

YÊU CẦU NGƯỜI DÙNG GỐC (để giữ thống nhất tổng thể):
{original_prompt}

QUY TẮC THỰC THI CHẶNG NÀY (V5.1 ZERO-DROP):
1. CHỈ thực thi đúng phạm vi của **Chặng {stage_index}/{total_stages}**, giữ gọn trong khoảng **<= 8–10 lệnh** (`operations`).
2. Dùng 100% công cụ Native Adobe Photoshop 2024 và BẮT BUỘC truyền `parent_group` cho mọi lệnh tạo layer để nằm gọn đúng Group đích.
3. **ĐẶT PHẦN TỬ CON THEO `bounds` THẬT:** Nếu chặng này đặt icon/chữ/nội dung vào bên trong khung/thẻ/nút đã có ở bảng `bounds` phía trên -> BẮT BUỘC lấy đúng `center_px` / `bounds_px` của khung đó và đặt `max_width_px` bằng **75%–82% chiều rộng khung** (dùng `suggested_inner_max_width_px` trong bảng) để chữ không bao giờ chạm icon hay tràn mép khung!
4. **CHỐNG DÍNH DẤU TIẾNG VIỆT (LINE-SPACING GUARD):** Khi đặt từ 2 Text Layer xếp chồng nhau theo chiều dọc (đặc biệt tiêu đề có dấu tiếng Việt như Ồ, Ề, Ệ, Ằ, Ụ...), BẮT BUỘC chừa khoảng hở dọc rõ ràng giữa `bottom` dòng trên và `top` dòng dưới (tối thiểu 18% cỡ chữ, khoảng `10–20px` tùy cỡ chữ).
5. Đối chiếu kỹ ảnh canvas hiện tại (Ảnh 1) và ảnh tham chiếu nếu có (Ảnh 2) — **đọc trực tiếp lưới thước tọa độ `0.1..0.9` ở viền trái & trên của ảnh tham chiếu** rồi nhân tỷ lệ `[x, y, w, h]` với kích thước canvas thật (`W×H`) để đặt Smart Object, Icon, Khung và Text chuẩn xác ngay từ lượt đầu tiên.
6. **CHỐNG KHUNG CHE CHỮ/ICON (`reorder_layer_in_group`):** Nếu đặt layer khung/thẻ/nền mới vào 1 Group đã có sẵn Icon hoặc Text Layer -> BẮT BUỘC gọi `reorder_layer_in_group` đẩy khung/nền xuống `"bottom"` (hoặc kéo Text/Icon lên `"top"`).
7. KHÔNG gọi `export_deliverables` ở đây — hệ thống tự động xuất sau Cổng Kiểm Tra Đủ Thành Phần.
8. Trả về JSON với `"mode": "execute"` và mảng `"operations": [...]` cụ thể."""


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
- **KIỂM TRA KHOẢNG HỞ DỌC TIẾNG VIỆT (Line-Spacing Guard):**
{line_spacing_issues_json}
- Ghi chú vòng kiểm tra: {round_note}

QUY TẮC CHẤM NGHIÊM NGẶT (STAGE-SCOPED QC):
1. **PHẠM VI CHẶNG (BẮT BUỘC):** CHỈ đánh giá đúng mục tiêu và các layer thuộc **Chặng {stage_index}/{total_stages}** trong bảng tọa độ trên. **TUYỆT ĐỐI KHÔNG** trừ điểm hay yêu cầu rollback xóa bỏ một chặng đã làm tốt chỉ vì một chặng trước đó bị thiếu hoặc chưa hoàn hảo!
2. **KIỂM TRA TỌA ĐỘ THEO LƯỚI THƯỚC `0.1..0.9`, KHUNG CHỨA & DẤU TIẾNG VIỆT:** Dựa trực tiếp vào lưới thước tọa độ `0.1..0.9` trên ảnh tham chiếu/After và bảng `bounds_px` / `bounds_pct` ở trên:
   - Vị trí Smart Object/Icon/Khung/Chữ có khớp đúng tỷ lệ lưới `0.1..0.9` so với ảnh tham chiếu không? Có layer khung/nền nào đang đè che mất Text/Icon trong cùng Group không (nếu có -> sửa bằng `reorder_layer_in_group`)?
   - Chữ nằm trong khung/thẻ có gọn trong 75–82% chiều rộng khung, không chạm icon/mép không?
   - Các dòng Text xếp chồng theo chiều dọc có bị chạm/dính dấu tiếng Việt (`Ồ, Ề, Ệ, Ằ, Ụ...`) hay `bottom` dòng trên chạm `top` dòng dưới không?
   - Có lỗi tràn lề, lỗi chữ ô vuông (`▯`), chữ chồng chữ, CAF nhân bản rác, bết tối/cháy sáng hay sai `parent_group` không?
3. **TÍNH TOÁN `fix_operations` THEO PIXEL THẬT:** Nếu cần sửa (`RETRY`), BẮT BUỘC dựa trên `bounds_px` thật ở trên để tính chính xác `x`, `y`, `dx`, `dy`, `width`, `max_width_px`, `font_size`, `scale_x/y` (hệ thống sẽ tự `undo(1)` chặng này trước khi chạy `fix_operations`, sau đó soi kiểm tra lại bằng mắt!).
4. **THANG ĐIỂM `score` (1–10) QUYẾT ĐỊNH NGƯỠNG ROLLBACK:**
   - `8–10`: Đạt chuẩn tốt -> trả `"verdict": "PASS"`.
   - `5–7`: Dùng được, chỉ lệch nhẹ vị trí/tỷ lệ nhỏ (có thể trả `"RETRY"` để tự tinh chỉnh chính xác hơn; nếu hết vòng retry hệ thống sẽ **GIỮ LẠI layer** kèm ghi chú chỉnh nhẹ, KHÔNG xóa trắng!).
   - `1–4`: Lỗi nặng không dùng được (chữ chồng chữ, dính dấu nặng, vỡ bố cục nghiêm trọng, hỏng chủ thể, CAF rác nặng) -> trả `"RETRY"` (hoặc `"FAIL"` nếu không thể tự sửa); nếu hết vòng retry vẫn `<= 4`, hệ thống sẽ `undo()` và kích hoạt Vòng Cứu Hộ (Recovery Pass) chia nhỏ chặng!

TRẢ VỀ DUY NHẤT 1 JSON:
{{
  "verdict": "PASS | RETRY | FAIL",
  "score": 8,
  "issues_vi": "Nhận xét ngắn gọn 1-2 câu về bố cục, tọa độ, khoảng hở chữ và kỷ luật layer của chặng này",
  "fix_operations": [],
  "tutorial_steps": []
}}"""


MULTISTAGE_RECOVERY_SPLIT_PROMPT = """Bạn đang điều phối **VÒNG CỨU HỘ (RECOVERY PASS)** cho một chặng thiết kế vừa bị thất bại (`ROLLED_BACK_FAIL`) vì quá phức tạp trong 1 lượt.
Nhiệm vụ: Chia chặng bị lỗi dưới đây thành **ĐÚNG 2 MICRO-STAGE ĐƠN GIẢN HƠN** (mỗi micro-stage tối đa 4–6 lệnh Photoshop):
- **Micro-stage A:** Dựng phần nền tảng trước (Hình khối / Khung chứa / Smart Object / Mask / Đổ bóng).
- **Micro-stage B:** Đọc bảng `bounds` thật của Micro-stage A rồi đặt phần nội dung chi tiết (Text / Icon / Nhấn sáng) vào đúng tọa độ với `max_width_px` = 75–82% khung chứa & khoảng hở dấu tiếng Việt thoáng.

THÔNG TIN CHẶNG CẦN CỨU HỘ:
- Tên chặng gốc: {stage_title}
- Mục tiêu gốc: {stage_goal}
- Lý do fail trước đó: {failure_reason}
- Nhóm Layer đích: {group_targets}
- Tài nguyên ưu tiên: {assets_to_use}
- Bảng `bounds` hiện tại trên canvas:
{canvas_bounds_table_json}

TRẢ VỀ DUY NHẤT 1 JSON:
{{
  "micro_stages": [
    {{
      "stage_id": "{stage_id}_rec_a",
      "title_vi": "Tên micro-stage A (hình khối / Smart Object)",
      "goal": "Mục tiêu đơn giản A (<= 5 ops)",
      "group_targets": {group_targets},
      "assets_to_use": {assets_to_use}
    }},
    {{
      "stage_id": "{stage_id}_rec_b",
      "title_vi": "Tên micro-stage B (Text / Icon theo bounds thật)",
      "goal": "Mục tiêu đơn giản B (<= 5 ops) căn theo bounds vừa tạo ở A",
      "group_targets": {group_targets},
      "assets_to_use": {assets_to_use}
    }}
  ]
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


def _has_vietnamese_diacritics(text: Optional[str]) -> bool:
    if not text:
        return False
    return any(ord(ch) > 127 for ch in str(text))


def detect_text_line_collisions(
    fp: Optional[Dict[str, Any]],
    target_layer_ids: Optional[Sequence[int]] = None,
    min_gap_ratio: float = 0.18,
    min_gap_px: float = 8.0,
) -> List[Dict[str, Any]]:
    """Detect vertical bounds collisions/crowding between vertically stacked Text Layers.

    Flags pairs where horizontally overlapping Text Layers (`>= 20%` width overlap) have
    `top_lower - bottom_upper < required_gap`, paying special attention to stacked Vietnamese
    diacritics (`Ồ, Ề, Ệ, Ằ, Ụ...`).
    """
    if not fp or not fp.get("has_document"):
        return []
    scope_set = {int(i) for i in target_layer_ids} if target_layer_ids else None
    text_items: List[Dict[str, Any]] = []
    for lyr in fp.get("layers", []):
        if lyr.get("is_group") or not lyr.get("visible", True):
            continue
        if str(lyr.get("kind") or "") != "LayerKind.TEXT":
            continue
        b = lyr.get("bounds") or [0, 0, 0, 0]
        l_px, t_px, r_px, b_px = int(b[0]), int(b[1]), int(b[2]), int(b[3])
        w_px, h_px = r_px - l_px, b_px - t_px
        if w_px <= 0 or h_px <= 0:
            continue
        txt = str(lyr.get("text_content") or "")
        sz = float(lyr.get("text_size") or h_px)
        text_items.append(
            {
                "id": int(lyr["id"]),
                "name": str(lyr.get("name") or f"Text#{lyr['id']}"),
                "left": l_px,
                "top": t_px,
                "right": r_px,
                "bottom": b_px,
                "width": w_px,
                "height": h_px,
                "font_size": sz,
                "has_vietnamese": _has_vietnamese_diacritics(txt),
            }
        )

    text_items.sort(key=lambda it: (it["top"], it["left"]))
    collisions: List[Dict[str, Any]] = []
    for i in range(len(text_items)):
        upper = text_items[i]
        for j in range(i + 1, len(text_items)):
            lower = text_items[j]
            if scope_set is not None and upper["id"] not in scope_set and lower["id"] not in scope_set:
                continue
            overlap_x = min(upper["right"], lower["right"]) - max(upper["left"], lower["left"])
            min_w = max(1, min(upper["width"], lower["width"]))
            if overlap_x <= 0 or (overlap_x / min_w) < 0.20:
                continue
            has_vn = upper["has_vietnamese"] or lower["has_vietnamese"]
            ref_size = min(upper["font_size"], lower["font_size"], upper["height"], lower["height"])
            ratio = min_gap_ratio if has_vn else max(0.10, min_gap_ratio * 0.67)
            req_gap = max(float(min_gap_px), min(36.0, round(ref_size * ratio)))
            gap_y = lower["top"] - upper["bottom"]
            if gap_y < req_gap:
                collisions.append(
                    {
                        "upper_id": upper["id"],
                        "upper_name": upper["name"],
                        "lower_id": lower["id"],
                        "lower_name": lower["name"],
                        "gap_px": int(gap_y),
                        "required_gap_px": int(req_gap),
                        "suggested_dy_px": int(max(1, round(req_gap - gap_y))),
                        "has_vietnamese": has_vn,
                    }
                )
    return collisions


def _normalize_group_key(name: str) -> str:
    s = str(name or "").strip().lower()
    if len(s) >= 4 and s[0] == "[" and s[3] == "]":
        return s[:4]
    return s


class MultiStageOrchestrator:
    """Dynamic Multi-Stage Design Orchestrator (V5.2 — Fast & Exact Reference-Clone Engine)."""

    def __init__(
        self,
        planner: Any,
        max_retries: int = 1,
        recovery_max_retries: int = 0,
        rollback_score_threshold: float = 4.0,
        max_ops_per_stage: int = 10,
        enable_recovery_pass: bool = True,
        plan_model: Optional[str] = None,
        qc_model: Optional[str] = None,
    ) -> None:
        self.planner = planner
        self.brain: BrainProvider = planner.brain
        self.workspace = planner.workspace
        self.brand_mgr = planner.brand_mgr
        self.folder_scanner: AssetFolderScanner = planner.folder_scanner
        self.max_retries = max(0, int(max_retries))
        self.recovery_max_retries = max(0, int(recovery_max_retries))
        self.rollback_score_threshold = float(rollback_score_threshold)
        self.max_ops_per_stage = max(4, int(max_ops_per_stage))
        self.enable_recovery_pass = bool(enable_recovery_pass)
        self.plan_model = (
            plan_model or getattr(self.brain, "agy_model", None) or DEFAULT_AGY_MODEL
        ).strip()
        self.qc_model = (
            qc_model or getattr(self.brain, "agy_qc_model", None) or DEFAULT_AGY_QC_MODEL
        ).strip()

    @staticmethod
    def _grid_copy_safe(
        img_path: Optional[Path],
        out_dir: Path,
        tag: Optional[str] = None,
    ) -> Optional[Path]:
        """Create a 10×10 (0.1..0.9) gridded scratch copy inside `out_dir` without touching the original."""
        if not img_path or not Path(img_path).exists():
            return img_path
        try:
            return _overlay_coordinate_grid(img_path, out_dir=out_dir, divisions=10, max_dim=1024, tag=tag)
        except Exception:
            return img_path

    def _call_brain_generate(
        self,
        packet: ContextDietPacket,
        model_override: Optional[str] = None,
    ) -> Any:
        """Invoke `self.brain.generate` with `model_override` (safe fallback for custom/mock brains)."""
        eff_model = (model_override or self.plan_model or "").strip() or None
        packet.model_override = eff_model
        try:
            return self.brain.generate(packet, model_override=eff_model)
        except TypeError:
            return self.brain.generate(packet)

    def _call_brain_visual_qc(
        self,
        before_jpg: Optional[Path],
        after_jpg: Path,
        qc_prompt: str,
        reference_image_path: Optional[Path] = None,
        model_override: Optional[str] = None,
    ) -> Any:
        """Invoke `self.brain.generate_visual_qc` using fast QC model (`gemini-4-neon-low`) by default."""
        eff_qc = (model_override or self.qc_model or DEFAULT_AGY_QC_MODEL).strip() or None
        try:
            return self.brain.generate_visual_qc(
                before_jpg,
                after_jpg,
                qc_prompt,
                reference_image_path=reference_image_path,
                model_override=eff_qc,
            )
        except TypeError:
            return self.brain.generate_visual_qc(
                before_jpg,
                after_jpg,
                qc_prompt,
                reference_image_path=reference_image_path,
            )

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
            cx_px = int(round((l_px + r_px) / 2.0))
            cy_px = int(round((t_px + b_px) / 2.0))
            entry: Dict[str, Any] = {
                "id": int(lid),
                "name": lyr.get("name"),
                "kind": lyr.get("kind"),
                "parent": lyr.get("parent_name"),
                "bounds_px": [l_px, t_px, r_px, b_px],
                "size_px": [w_px, h_px],
                "center_px": [cx_px, cy_px],
                "bounds_pct": [
                    round((l_px / doc_w) * 100.0, 1),
                    round((t_px / doc_h) * 100.0, 1),
                    round((r_px / doc_w) * 100.0, 1),
                    round((b_px / doc_h) * 100.0, 1),
                ],
            }
            if str(lyr.get("kind") or "") == "LayerKind.TEXT":
                entry["text_size"] = lyr.get("text_size")
                entry["text_content"] = (str(lyr.get("text_content") or ""))[:60]
            elif w_px >= 60:
                entry["suggested_inner_max_width_px"] = int(round(w_px * 0.78))
            stage_layers.append(entry)
        return {"canvas_px": [doc_w, doc_h], "stage_layers": stage_layers}

    @staticmethod
    def _build_canvas_bounds_table(
        fp: Optional[Dict[str, Any]],
        max_layers: int = 40,
    ) -> Dict[str, Any]:
        """Build live pixel & % canvas bounds table of ALL visible non-group layers currently on canvas.

        Used before every stage so Stage B (Text/Icons) reads the exact pixel `bounds_px`,
        `center_px`, and `suggested_inner_max_width_px` (~78% of container width) of shapes/cards
        created in Stage A instead of guessing coordinates.
        """
        if not fp or not fp.get("has_document"):
            return {"canvas_px": [0, 0], "layers": []}
        doc_w = max(1, int(fp.get("width") or 1080))
        doc_h = max(1, int(fp.get("height") or 1080))
        rows: List[Dict[str, Any]] = []
        for lyr in fp.get("layers", []):
            if lyr.get("is_group") or not lyr.get("visible", True):
                continue
            b = lyr.get("bounds") or [0, 0, 0, 0]
            l_px, t_px, r_px, b_px = int(b[0]), int(b[1]), int(b[2]), int(b[3])
            w_px, h_px = max(0, r_px - l_px), max(0, b_px - t_px)
            if w_px <= 0 or h_px <= 0:
                continue
            cx_px = int(round((l_px + r_px) / 2.0))
            cy_px = int(round((t_px + b_px) / 2.0))
            kind_str = str(lyr.get("kind") or "")
            item: Dict[str, Any] = {
                "id": int(lyr["id"]),
                "name": lyr.get("name"),
                "kind": kind_str,
                "parent": lyr.get("parent_name"),
                "bounds_px": [l_px, t_px, r_px, b_px],
                "size_px": [w_px, h_px],
                "center_px": [cx_px, cy_px],
                "bounds_pct": [
                    round((l_px / doc_w) * 100.0, 1),
                    round((t_px / doc_h) * 100.0, 1),
                    round((r_px / doc_w) * 100.0, 1),
                    round((b_px / doc_h) * 100.0, 1),
                ],
            }
            if kind_str == "LayerKind.TEXT":
                item["text_size"] = lyr.get("text_size")
                item["text_content"] = (str(lyr.get("text_content") or ""))[:60]
            elif w_px >= 60 and w_px < doc_w * 0.96:
                # Non-fullscreen shape/card/badge container -> expose exact 78% inner width guidance
                item["suggested_inner_max_width_px"] = int(round(w_px * 0.78))
            rows.append(item)
            if len(rows) >= max_layers:
                break
        return {"canvas_px": [doc_w, doc_h], "layers": rows}

    @staticmethod
    def _resolve_ordered_group_names(
        plan_data: Dict[str, Any],
        stages: Sequence[Dict[str, Any]],
        fp_current: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """Resolve top-to-bottom Group Z-Order dynamically from Stage 0 plan (0% hardcode)."""
        explicit = [
            str(g).strip()
            for g in (plan_data.get("group_order_top_to_bottom") or [])
            if str(g or "").strip()
        ]
        if len(explicit) >= 2:
            return explicit

        # Fallback: derive bottom-to-top from stage progression + standard groups, then reverse to top-to-bottom
        ordered_bottom_to_top: List[str] = []
        seen: set[str] = set()
        for g in STANDARD_GROUPS:
            k = _normalize_group_key(g)
            if k not in seen:
                seen.add(k)
                ordered_bottom_to_top.append(g)
        for st in stages:
            for g in st.get("group_targets") or []:
                gs = str(g or "").strip()
                k = _normalize_group_key(gs)
                if gs and k not in seen:
                    seen.add(k)
                    ordered_bottom_to_top.append(gs)
        # Keep only groups that exist or are targeted so we don't noise up custom docs
        if fp_current and fp_current.get("has_document"):
            existing_top = [
                str(l.get("name") or "")
                for l in fp_current.get("layers", [])
                if l.get("is_group") and int(l.get("depth") or 0) == 0
            ]
            for eg in reversed(existing_top):
                k = _normalize_group_key(eg)
                if eg and k not in seen:
                    seen.add(k)
                    ordered_bottom_to_top.append(eg)
        return list(reversed(ordered_bottom_to_top))

    @staticmethod
    def _append_stage_guards(
        ops: Sequence[Dict[str, Any]],
        ordered_group_names: Sequence[str],
        include_text_spacing_guard: bool = True,
    ) -> List[Dict[str, Any]]:
        """Append atomic Line-Spacing Guard and Group Z-Order enforcement inside the stage batch.

        Running both inside the same `execute_batch` (`suspendHistory`) guarantees:
        1. Every stage automatically fixes stacked Vietnamese text collisions & locks Z-Order.
        2. `1x Ctrl+Z` (`bridge.undo(1)`) still cleanly undoes the entire stage!
        """
        out = [dict(op) for op in ops if isinstance(op, dict)]
        if not out:
            return out
        has_text_op = any(
            op.get("op") in ("add_text", "update_text", "transform_layer") for op in out
        )
        if include_text_spacing_guard and has_text_op:
            if not any(op.get("op") == "enforce_text_line_spacing" for op in out):
                out.append(
                    {
                        "op": "enforce_text_line_spacing",
                        "min_gap_ratio": 0.18,
                        "min_gap_px": 8.0,
                    }
                )
        if ordered_group_names and len(ordered_group_names) >= 2:
            if not any(op.get("op") == "enforce_group_order" for op in out):
                out.append(
                    {
                        "op": "enforce_group_order",
                        "ordered_group_names": list(ordered_group_names),
                        "bottom_to_top": False,
                    }
                )
        return out

    @staticmethod
    def _evaluate_completeness_gate(
        plan_data: Dict[str, Any],
        stages: Sequence[Dict[str, Any]],
        stage_results: Sequence[Dict[str, Any]],
        fp_final: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Zero-Drop Completeness Gate: verify all stages and mandatory groups before reporting status.

        Returns `status == "COMPLETED"` ONLY when every stage succeeded (directly or via Recovery
        Pass) AND every mandatory Group exists with at least 1 child layer. Otherwise returns
        `status == "INCOMPLETE"` with exact missing items (never fakes completion!).
        """
        failed_stages: List[Dict[str, Any]] = []
        recovered_stages: List[str] = []
        for r in stage_results:
            if r.get("recovered"):
                recovered_stages.append(f"Chặng {r['stage_index']}: {r['title_vi']}")
            if not r.get("ok"):
                failed_stages.append(
                    {
                        "stage_index": r.get("stage_index"),
                        "stage_id": r.get("stage_id"),
                        "title_vi": r.get("title_vi"),
                        "verdict": r.get("self_qc_verdict"),
                        "reason": r.get("issues_vi") or "Chưa đạt sau vòng cứu hộ",
                    }
                )

        # Collect mandatory groups from Stage 0 `required_groups` + `group_targets` of all stages
        req_groups: List[str] = []
        seen_req: set[str] = set()
        raw_req = list(plan_data.get("required_groups") or [])
        if not raw_req:
            for st in stages:
                raw_req.extend(st.get("group_targets") or [])
        for g in raw_req:
            gs = str(g or "").strip()
            k = _normalize_group_key(gs)
            if gs and k not in seen_req:
                seen_req.add(k)
                req_groups.append(gs)

        # Inspect live Photoshop layer tree for group existence and child count
        layers = (fp_final or {}).get("layers", [])
        group_by_key: Dict[str, Dict[str, Any]] = {}
        child_count_by_gid: Dict[int, int] = {}
        for lyr in layers:
            if lyr.get("is_group"):
                nm = str(lyr.get("name") or "")
                group_by_key[_normalize_group_key(nm)] = lyr
                group_by_key[nm.strip().lower()] = lyr
                child_count_by_gid.setdefault(int(lyr["id"]), 0)
        for lyr in layers:
            pid = lyr.get("parent_id")
            if pid is not None and int(pid) in child_count_by_gid and not lyr.get("is_group"):
                child_count_by_gid[int(pid)] += 1
        # Also credit nested sub-groups that have descendants
        parent_of: Dict[int, Optional[int]] = {
            int(l["id"]): (int(l["parent_id"]) if l.get("parent_id") is not None else None)
            for l in layers
            if l.get("id") is not None
        }
        for lyr in layers:
            if lyr.get("is_group"):
                continue
            cur_pid = lyr.get("parent_id")
            visited: set[int] = set()
            while cur_pid is not None and int(cur_pid) not in visited:
                cid = int(cur_pid)
                visited.add(cid)
                if cid in child_count_by_gid:
                    child_count_by_gid[cid] = max(child_count_by_gid[cid], 1)
                cur_pid = parent_of.get(cid)

        missing_groups: List[str] = []
        empty_groups: List[str] = []
        for req_g in req_groups:
            hit = group_by_key.get(req_g.strip().lower()) or group_by_key.get(_normalize_group_key(req_g))
            if not hit:
                missing_groups.append(req_g)
            elif child_count_by_gid.get(int(hit["id"]), 0) <= 0:
                empty_groups.append(str(hit.get("name") or req_g))

        missing_components: List[str] = []
        for fs in failed_stages:
            missing_components.append(
                f"Chặng {fs['stage_index']} ({fs['title_vi']}): {fs['verdict']} — {fs['reason']}"
            )
        for mg in missing_groups:
            missing_components.append(f"Thiếu Group bắt buộc: {mg}")
        for eg in empty_groups:
            missing_components.append(f"Group rỗng chưa có nội dung: {eg}")

        status = "COMPLETED" if not missing_components else "INCOMPLETE"
        return {
            "status": status,
            "total_stages": len(stages),
            "completed_stages": sum(1 for r in stage_results if r.get("ok")),
            "failed_stages": failed_stages,
            "recovered_stages": recovered_stages,
            "missing_groups": missing_groups,
            "empty_groups": empty_groups,
            "missing_components": missing_components,
        }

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
        if any(k in low for k in ("đa chặng", "multi-stage", "multistage", "từng chặng")):
            return True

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
        """Stage 0: Ask AI (`gemini-4-neon-medium`) to dynamically decompose the brief into 3–9 stages (<=10 ops each)."""
        ref_ctx = AssetFolderScanner.format_prompt_context(folder_scan)
        grid_dir = (pdir / "autosave") if (pdir and pdir.exists()) else self.planner._tmp_ctx_dir
        grid_dir.mkdir(parents=True, exist_ok=True)
        has_ref = bool(ref_images)
        inspect_atts: List[Path] = []
        seen_p: set[str] = set()
        for idx_a, p in enumerate(list(att_paths) + list(ref_images)):
            if p.exists():
                k = str(p.resolve()).lower()
                if k not in seen_p:
                    seen_p.add(k)
                    if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
                        inspect_atts.append(self._grid_copy_safe(p, grid_dir, tag=f"plan_ref{idx_a}") or p)
                    else:
                        inspect_atts.append(p)

        plan_canvas = (
            self._grid_copy_safe(canvas_preview, grid_dir, tag="plan_canvas")
            if (canvas_preview and has_ref)
            else canvas_preview
        )
        packet = ContextDietPacket(
            prompt=prompt,
            canvas_preview_path=plan_canvas,
            attachment_paths=inspect_atts[:4],
            layer_tree_slim=compact_layer_tree(fp_before),
            brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
            project_summary_lines=self.planner._build_project_summary_lines(pdir, active_brand, app_info),
            reference_assets_context=ref_ctx,
            system_instruction=MULTISTAGE_PLANNER_PROMPT,
            model_override=self.plan_model,
        )
        resp = self._call_brain_generate(packet, model_override=self.plan_model)
        if not resp.ok or not isinstance(resp.parsed_json, dict):
            return False, None, resp.provider, resp.error or "Không thể chia chặng thiết kế từ AI Brain."

        data = resp.parsed_json
        raw_stages = list(data.get("stages") or [])
        stages: List[Dict[str, Any]] = []
        for idx, s in enumerate(raw_stages[:10], start=1):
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
                    "max_ops_hint": min(self.max_ops_per_stage, int(s.get("max_ops_hint") or self.max_ops_per_stage)),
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
        ordered_group_names: Sequence[str] = (),
        max_retries_override: Optional[int] = None,
    ) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]], Optional[Path]]:
        """Stage-Scoped Visual Self-QC with up to `max_retries=2`, live `bounds` + Line-Spacing feedback & smart rollback."""
        from .design_planner import SUPPORTED_BATCH_OPS, _compute_layer_change_badges

        if not self.planner.enable_self_qc or not before_jpg or not after_jpg or not after_jpg.exists():
            return "SKIPPED", {}, layer_changes, after_jpg

        eff_max_retries = self.max_retries if max_retries_override is None else max(0, int(max_retries_override))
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
                try:
                    bridge.undo(1)
                except Exception as u_exc:
                    latest_data["rollback_error"] = str(u_exc)
                latest_data["rolled_back"] = True
                latest_data["round2_verified"] = False
                return "ROLLED_BACK_FAIL", latest_data, [], before_jpg

            latest_data["rolled_back"] = False
            latest_data["needs_minor_tweak"] = True
            note = str(latest_data.get("issues_vi") or "Chặng đã dựng ổn, chỉ cần nhích nhẹ vị trí nếu muốn.").strip()
            latest_data["issues_vi"] = f"Giữ lại layer (điểm {score_val:g}/10 — chỉ cần chỉnh nhẹ tay): {note}"
            return "KEPT_WITH_NOTE", latest_data, cur_changes, cur_after_jpg

        for round_idx in range(0, eff_max_retries + 1):
            bounds_table = self._build_stage_bounds_table(cur_fp_after, cur_changes)
            touched_ids = [
                int(c["id"])
                for c in cur_changes
                if isinstance(c, dict) and c.get("id") is not None and c.get("status") in ("new", "modified")
            ]
            spacing_issues = detect_text_line_collisions(cur_fp_after, target_layer_ids=touched_ids or None)

            if round_idx == 0:
                round_note = f"Vòng kiểm tra lần 1 (tối đa {eff_max_retries} vòng tự sửa kèm tọa độ bounds thật)."
                self._emit(
                    progress_cb,
                    "multistage_qc",
                    f"Đang Self-QC Chặng {stage_index}/{total_stages}: {stage['title_vi']}...",
                    base_meta,
                )
            else:
                round_note = (
                    f"VÒNG KIỂM TRA LẦN {round_idx + 1} (sau Retry {round_idx}/{eff_max_retries}) — "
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
                line_spacing_issues_json=json.dumps(spacing_issues, ensure_ascii=False) if spacing_issues else "[] (Không có dòng chữ nào chạm/dính dấu)",
                round_note=round_note,
            )
            qc_before_send = self._grid_copy_safe(before_jpg, out_dir, tag=f"s{stage_index}_r{round_idx}_before")
            qc_after_send = self._grid_copy_safe(cur_after_jpg, out_dir, tag=f"s{stage_index}_r{round_idx}_after") or cur_after_jpg
            qc_ref_send = (
                self._grid_copy_safe(reference_img, out_dir, tag=f"s{stage_index}_ref")
                if (reference_img and reference_img.exists())
                else None
            )
            resp = self._call_brain_visual_qc(
                qc_before_send,
                qc_after_send,
                qc_prompt,
                reference_image_path=qc_ref_send,
                model_override=self.qc_model,
            )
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
                    "line_spacing_issues": spacing_issues,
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

            if round_idx >= eff_max_retries:
                return _finalize_unresolved(qc_data)

            fix_ops = [
                op
                for op in (qc_data.get("fix_operations") or [])
                if isinstance(op, dict) and op.get("op") in SUPPORTED_BATCH_OPS and op.get("op") != "export_deliverables"
            ]
            fix_ops = self.planner._deduplicate_adjustment_ops(fix_ops, fp_before, locked_layer_id=None)
            if verdict == "FAIL" or not fix_ops:
                return _finalize_unresolved(qc_data)

            retries_used += 1
            self._emit(
                progress_cb,
                "multistage_retry",
                f"Self-QC Chặng {stage_index}/{total_stages} đang tinh chỉnh lần {retries_used}/{eff_max_retries} (theo tọa độ bounds thật)...",
                base_meta,
            )
            retry_committed = False
            try:
                bridge.undo(1)
                guarded_fix_ops = self._append_stage_guards(fix_ops, ordered_group_names, include_text_spacing_guard=True)
                bridge.execute_batch(f"Stage {stage_index}/{total_stages}: {stage['title_vi']} (Retry {retries_used})", guarded_fix_ops)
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

    def _plan_recovery_micro_stages(
        self,
        failed_stage: Dict[str, Any],
        failure_reason: str,
        fp_current: Dict[str, Any],
        before_jpg: Optional[Path],
        pdir: Optional[Path],
        active_brand: Optional[BrandProfile],
        app_info: Dict[str, Any],
        ref_ctx: str,
    ) -> List[Dict[str, Any]]:
        """Split a failed stage into 2 simpler micro-stages (Geometry/SO first -> Text/Icon by real bounds second)."""
        canvas_bounds = self._build_canvas_bounds_table(fp_current)
        rec_prompt = MULTISTAGE_RECOVERY_SPLIT_PROMPT.format(
            stage_id=failed_stage["stage_id"],
            stage_title=failed_stage["title_vi"],
            stage_goal=failed_stage["goal"],
            failure_reason=failure_reason or "Self-QC chưa đạt sau các vòng retry",
            group_targets=json.dumps(failed_stage.get("group_targets") or [], ensure_ascii=False),
            assets_to_use=json.dumps(failed_stage.get("assets_to_use") or [], ensure_ascii=False),
            canvas_bounds_table_json=json.dumps(canvas_bounds, ensure_ascii=False),
        )
        packet = ContextDietPacket(
            prompt=rec_prompt,
            canvas_preview_path=before_jpg,
            layer_tree_slim=compact_layer_tree(fp_current),
            brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
            project_summary_lines=self.planner._build_project_summary_lines(pdir, active_brand, app_info),
            reference_assets_context=ref_ctx,
            system_instruction="Bạn là Senior Design Recovery Coordinator. Trả về đúng JSON chứa 2 micro_stages đơn giản hơn.",
            model_override=self.plan_model,
        )
        try:
            resp = self._call_brain_generate(packet, model_override=self.plan_model)
            if resp.ok and isinstance(resp.parsed_json, dict):
                raw_ms = list(resp.parsed_json.get("micro_stages") or [])
                parsed: List[Dict[str, Any]] = []
                for mi, item in enumerate(raw_ms[:2], start=1):
                    if not isinstance(item, dict):
                        continue
                    parsed.append(
                        {
                            "stage_id": str(item.get("stage_id") or f"{failed_stage['stage_id']}_rec_{mi}"),
                            "title_vi": str(item.get("title_vi") or f"{failed_stage['title_vi']} (Cứu hộ {mi}/2)").strip(),
                            "goal": str(item.get("goal") or failed_stage["goal"]).strip(),
                            "group_targets": list(item.get("group_targets") or failed_stage.get("group_targets") or []),
                            "assets_to_use": list(item.get("assets_to_use") or failed_stage.get("assets_to_use") or []),
                        }
                    )
                if len(parsed) >= 2:
                    return parsed
        except Exception:
            pass

        # Deterministic 2-part fallback micro-split (0% hardcode)
        return [
            {
                "stage_id": f"{failed_stage['stage_id']}_rec_a",
                "title_vi": f"{failed_stage['title_vi']} — Phần 1 (Hình khối / Smart Object)",
                "goal": (
                    f"[RECOVERY 1/2] Chỉ dựng phần khung chứa, hình khối, ảnh Smart Object hoặc nền cho mục tiêu: "
                    f"{failed_stage['goal']} (tối đa 5 lệnh, CHƯA đặt chữ/icon bên trong)."
                ),
                "group_targets": list(failed_stage.get("group_targets") or []),
                "assets_to_use": list(failed_stage.get("assets_to_use") or []),
            },
            {
                "stage_id": f"{failed_stage['stage_id']}_rec_b",
                "title_vi": f"{failed_stage['title_vi']} — Phần 2 (Chữ / Icon theo bounds thật)",
                "goal": (
                    f"[RECOVERY 2/2] Dựa vào bảng bounds pixel thật của các layer vừa dựng ở Phần 1 để đặt chữ/icon/hiệu ứng hoàn thiện mục tiêu: "
                    f"{failed_stage['goal']} (tối đa 5 lệnh, max_width_px = 75–82% khung chứa)."
                ),
                "group_targets": list(failed_stage.get("group_targets") or []),
                "assets_to_use": list(failed_stage.get("assets_to_use") or []),
            },
        ]

    def _execute_stage_unit(
        self,
        bridge: PS2024Bridge,
        stage: Dict[str, Any],
        stage_index: int,
        total_stages: int,
        original_prompt: str,
        completed_summary: str,
        remaining_summary: str,
        ordered_group_names: Sequence[str],
        primary_ref: Optional[Path],
        pdir: Optional[Path],
        active_brand: Optional[BrandProfile],
        app_info: Dict[str, Any],
        ref_ctx: str,
        ctx_dir: Path,
        progress_cb: Optional[RichProgressCallback],
        base_meta: Dict[str, Any],
        file_tag: str,
        max_retries_override: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Execute one stage or recovery micro-stage with live canvas `bounds`, Z-order lock, Line-Spacing Guard & Visual Self-QC."""
        from .design_planner import SUPPORTED_BATCH_OPS, V42_SYSTEM_PROMPT, _compute_layer_change_badges

        fp_before_st = bridge.get_layer_tree_fingerprint()
        before_st_jpg: Optional[Path] = None
        try:
            raw_b = ctx_dir / f"_ms_{file_tag}_before_1024.png"
            bridge.export_png(raw_b, max_dim=1024)
            before_st_jpg = resize_image_for_context_diet(raw_b, max_dim=1024, out_dir=ctx_dir)
        except Exception:
            before_st_jpg = None

        canvas_bounds_table = self._build_canvas_bounds_table(fp_before_st)
        stage_prompt = MULTISTAGE_STEP_EXEC_TEMPLATE.format(
            stage_index=stage_index,
            total_stages=total_stages,
            stage_id=stage["stage_id"],
            stage_title=stage["title_vi"],
            stage_goal=stage["goal"],
            group_targets=json.dumps(stage.get("group_targets") or [], ensure_ascii=False),
            group_order_json=json.dumps(list(ordered_group_names), ensure_ascii=False),
            assets_to_use=json.dumps(stage.get("assets_to_use") or [], ensure_ascii=False),
            canvas_bounds_table_json=json.dumps(canvas_bounds_table, ensure_ascii=False),
            completed_summary=completed_summary,
            remaining_summary=remaining_summary,
            original_prompt=original_prompt,
        )

        stage_atts: List[Path] = []
        if primary_ref and primary_ref.exists():
            stage_atts.append(self._grid_copy_safe(primary_ref, ctx_dir, tag=f"{file_tag}_ref") or primary_ref)

        gridded_before = (
            self._grid_copy_safe(before_st_jpg, ctx_dir, tag=f"{file_tag}_before")
            if (before_st_jpg and (primary_ref is not None))
            else before_st_jpg
        )

        st_packet = ContextDietPacket(
            prompt=stage_prompt,
            canvas_preview_path=gridded_before,
            attachment_paths=stage_atts,
            layer_tree_slim=compact_layer_tree(fp_before_st),
            brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
            project_summary_lines=self.planner._build_project_summary_lines(pdir, active_brand, app_info),
            reference_assets_context=ref_ctx,
            system_instruction=V42_SYSTEM_PROMPT,
            model_override=self.plan_model,
        )
        st_resp = self._call_brain_generate(st_packet, model_override=self.plan_model)
        if not st_resp.ok or not isinstance(st_resp.parsed_json, dict):
            return {
                "ok": False,
                "provider_used": st_resp.provider,
                "thinking_vi": "",
                "valid_ops": [],
                "layer_changes": [],
                "before_jpg": before_st_jpg,
                "after_jpg": before_st_jpg,
                "verdict": "ERROR",
                "qc_detail": {"error": st_resp.error or "AI không trả JSON hợp lệ cho chặng này."},
                "canvas_bounds_sent": canvas_bounds_table,
            }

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
                guarded_ops = self._append_stage_guards(valid_ops, ordered_group_names, include_text_spacing_guard=True)
                bridge.execute_batch(f"Stage {stage_index}/{total_stages}: {stage['title_vi']}", guarded_ops)
                fp_after_st = bridge.get_layer_tree_fingerprint()
                st_changes = _compute_layer_change_badges(fp_before_st, fp_after_st, valid_ops)
                raw_a = ctx_dir / f"_ms_{file_tag}_after_1024.png"
                bridge.export_png(raw_a, max_dim=1024)
                after_st_jpg = resize_image_for_context_diet(raw_a, max_dim=1024, out_dir=ctx_dir)

                st_verdict, st_qc_detail, st_changes, after_st_jpg = self._run_stage_visual_qc(
                    bridge=bridge,
                    stage=stage,
                    stage_index=stage_index,
                    total_stages=total_stages,
                    user_prompt=original_prompt,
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
                    ordered_group_names=ordered_group_names,
                    max_retries_override=max_retries_override,
                )
            except Exception as exc:
                st_verdict = "ERROR"
                st_qc_detail = {"error": str(exc)}

        return {
            "ok": st_verdict in ("PASS", "PASS_AFTER_RETRY", "KEPT_WITH_NOTE", "SKIPPED", "WARN"),
            "provider_used": st_resp.provider,
            "thinking_vi": str(st_plan.get("thinking_vi") or ""),
            "valid_ops": valid_ops,
            "layer_changes": st_changes,
            "before_jpg": before_st_jpg,
            "after_jpg": after_st_jpg,
            "verdict": st_verdict,
            "qc_detail": st_qc_detail,
            "canvas_bounds_sent": canvas_bounds_table,
        }

    def _run_stage_recovery_pass(
        self,
        bridge: PS2024Bridge,
        failed_stage: Dict[str, Any],
        stage_index: int,
        total_stages: int,
        failure_reason: str,
        original_prompt: str,
        completed_summary: str,
        remaining_summary: str,
        ordered_group_names: Sequence[str],
        primary_ref: Optional[Path],
        pdir: Optional[Path],
        active_brand: Optional[BrandProfile],
        app_info: Dict[str, Any],
        ref_ctx: str,
        ctx_dir: Path,
        progress_cb: Optional[RichProgressCallback],
        base_meta: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Zero-Drop Recovery Pass: decompose a rolled-back stage into 2 simpler micro-stages and execute sequentially."""
        self._emit(
            progress_cb,
            "multistage_recovery",
            f"Vòng cứu hộ (Recovery Pass) Chặng {stage_index}/{total_stages}: chia nhỏ thành 2 micro-stage đơn giản hơn...",
            base_meta,
        )
        fp_now = bridge.get_layer_tree_fingerprint()
        before_rec_jpg: Optional[Path] = None
        try:
            raw_rb = ctx_dir / f"_ms_stage{stage_index}_rec_init_1024.png"
            bridge.export_png(raw_rb, max_dim=1024)
            before_rec_jpg = resize_image_for_context_diet(raw_rb, max_dim=1024, out_dir=ctx_dir)
        except Exception:
            before_rec_jpg = None

        micro_stages = self._plan_recovery_micro_stages(
            failed_stage=failed_stage,
            failure_reason=failure_reason,
            fp_current=fp_now,
            before_jpg=before_rec_jpg,
            pdir=pdir,
            active_brand=active_brand,
            app_info=app_info,
            ref_ctx=ref_ctx,
        )

        micro_results: List[Dict[str, Any]] = []
        combined_ops: List[Dict[str, Any]] = []
        combined_changes: List[Dict[str, Any]] = []
        latest_after_jpg = before_rec_jpg
        micro_completed = completed_summary

        for mi, ms in enumerate(micro_stages, start=1):
            self._emit(
                progress_cb,
                "multistage_recovery_exec",
                f"Cứu hộ Chặng {stage_index}/{total_stages} — Micro {mi}/{len(micro_stages)}: {ms['title_vi']}...",
                base_meta,
            )
            ms_res = self._execute_stage_unit(
                bridge=bridge,
                stage=ms,
                stage_index=stage_index,
                total_stages=total_stages,
                original_prompt=original_prompt,
                completed_summary=micro_completed,
                remaining_summary=remaining_summary,
                ordered_group_names=ordered_group_names,
                primary_ref=primary_ref,
                pdir=pdir,
                active_brand=active_brand,
                app_info=app_info,
                ref_ctx=ref_ctx,
                ctx_dir=ctx_dir,
                progress_cb=progress_cb,
                base_meta=base_meta,
                file_tag=f"stage{stage_index}_rec{mi}",
                max_retries_override=self.recovery_max_retries,
            )
            micro_results.append(
                {
                    "micro_index": mi,
                    "stage_id": ms["stage_id"],
                    "title_vi": ms["title_vi"],
                    "ok": ms_res["ok"],
                    "verdict": ms_res["verdict"],
                    "ops_count": len(ms_res["valid_ops"]),
                    "issues_vi": str(ms_res["qc_detail"].get("issues_vi") or ms_res["qc_detail"].get("error") or ""),
                }
            )
            combined_ops.extend(ms_res["valid_ops"])
            combined_changes.extend(ms_res["layer_changes"])
            if ms_res.get("after_jpg"):
                latest_after_jpg = ms_res["after_jpg"]
            micro_completed = f"{micro_completed}; Micro {mi} ({ms['title_vi']}): {ms_res['verdict']}"

        all_ok = bool(micro_results) and all(m["ok"] for m in micro_results)
        any_note = any(m["verdict"] == "KEPT_WITH_NOTE" for m in micro_results)
        if all_ok:
            rec_verdict = "RECOVERED_WITH_NOTE" if any_note else "RECOVERED"
            rec_issue = f"Đã cứu hộ thành công qua {len(micro_results)} micro-stage (hình khối trước -> chữ/icon theo bounds thật)."
        else:
            failed_parts = [f"Micro {m['micro_index']} ({m['title_vi']}): {m['verdict']}" for m in micro_results if not m["ok"]]
            rec_verdict = "ROLLED_BACK_FAIL"
            rec_issue = f"Vòng cứu hộ vẫn chưa đạt ở: {', '.join(failed_parts)}"

        return {
            "ok": all_ok,
            "recovered": all_ok,
            "verdict": rec_verdict,
            "issues_vi": rec_issue,
            "micro_results": micro_results,
            "valid_ops": combined_ops,
            "layer_changes": combined_changes,
            "after_jpg": latest_after_jpg,
        }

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
        """Execute full dynamic Multi-Stage workflow (Stage 0 -> Stages 1..N + Recovery -> Completeness Gate -> Export)."""
        from .design_planner import PlannerTurnResult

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
        # Stage 0: Dynamic Stage Decomposition (<= 10 ops/stage + Z-Order)
        # ------------------------------------------------------------------
        self._emit(
            progress_cb,
            "multistage_plan",
            "Bước 0: AI đang đọc kho tài nguyên & chia chặng thiết kế động (<= 10 ops/chặng)...",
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

        primary_ref: Optional[Path] = None
        if plan_data.get("reference_image_path"):
            cand_ref = Path(str(plan_data["reference_image_path"]))
            if cand_ref.exists() and cand_ref.is_file():
                primary_ref = cand_ref
        if primary_ref is None and ref_images:
            primary_ref = ref_images[0]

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
                f"Đang tạo Project {proj_name} ({cw}×{ch}px) & Group chuẩn trên Photoshop 2024...",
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

        fp_post_init = bridge.get_layer_tree_fingerprint()
        ordered_group_names = self._resolve_ordered_group_names(plan_data, stages, fp_post_init)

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
        # Loop Stages 1 -> N (with Atomic Z-Order + Line-Spacing + Recovery Pass)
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

            unit = self._execute_stage_unit(
                bridge=bridge,
                stage=st,
                stage_index=idx,
                total_stages=total_stages,
                original_prompt=prompt,
                completed_summary=completed_summary,
                remaining_summary=remaining_summary,
                ordered_group_names=ordered_group_names,
                primary_ref=primary_ref,
                pdir=pdir,
                active_brand=active_brand,
                app_info=app_info,
                ref_ctx=ref_ctx,
                ctx_dir=ctx_dir,
                progress_cb=progress_cb,
                base_meta=base_meta,
                file_tag=f"stage{idx}",
            )

            st_verdict = unit["verdict"]
            st_qc_detail = dict(unit["qc_detail"])
            st_changes = list(unit["layer_changes"])
            valid_ops = list(unit["valid_ops"])
            before_st_jpg = unit["before_jpg"]
            after_st_jpg = unit["after_jpg"]
            recovered = False
            recovery_detail: Optional[Dict[str, Any]] = None

            # Zero-Drop Recovery Pass: NEVER skip a failed stage without attempting a 2-part micro-split!
            if self.enable_recovery_pass and st_verdict in ("ROLLED_BACK_FAIL", "ERROR"):
                fail_reason = str(st_qc_detail.get("issues_vi") or st_qc_detail.get("error") or st_verdict)
                rec = self._run_stage_recovery_pass(
                    bridge=bridge,
                    failed_stage=st,
                    stage_index=idx,
                    total_stages=total_stages,
                    failure_reason=fail_reason,
                    original_prompt=prompt,
                    completed_summary=completed_summary,
                    remaining_summary=remaining_summary,
                    ordered_group_names=ordered_group_names,
                    primary_ref=primary_ref,
                    pdir=pdir,
                    active_brand=active_brand,
                    app_info=app_info,
                    ref_ctx=ref_ctx,
                    ctx_dir=ctx_dir,
                    progress_cb=progress_cb,
                    base_meta=base_meta,
                )
                recovery_detail = {
                    "attempted": True,
                    "recovered": rec["recovered"],
                    "micro_results": rec["micro_results"],
                }
                st_qc_detail["recovery_pass"] = recovery_detail
                st_verdict = rec["verdict"]
                st_qc_detail["issues_vi"] = rec["issues_vi"]
                recovered = bool(rec["recovered"])
                if rec["layer_changes"]:
                    st_changes = rec["layer_changes"]
                if rec["valid_ops"]:
                    valid_ops = rec["valid_ops"]
                if rec.get("after_jpg"):
                    after_st_jpg = rec["after_jpg"]

            if st_verdict == "ROLLED_BACK_FAIL" and st_qc_detail.get("tutorial_steps"):
                last_tutorial_steps = self.planner._normalize_tutorial_steps(st_qc_detail["tutorial_steps"])

            all_layer_changes.extend([c for c in st_changes if c.get("status") in ("new", "modified")])
            st_elapsed = round(time.time() - st_t0, 2)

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
                    "provider_used": unit["provider_used"],
                    "thinking_vi": unit["thinking_vi"],
                    "operations": valid_ops,
                    "layer_changes": st_changes,
                    "self_qc_verdict": st_verdict,
                    "self_qc_detail": st_qc_detail,
                    "recovery_pass": recovery_detail,
                    "ordered_group_names": ordered_group_names,
                    "elapsed_sec": st_elapsed,
                },
            )

            stage_ok = st_verdict in (
                "PASS",
                "PASS_AFTER_RETRY",
                "KEPT_WITH_NOTE",
                "RECOVERED",
                "RECOVERED_WITH_NOTE",
                "SKIPPED",
                "WARN",
            )
            stage_results.append(
                {
                    "stage_index": idx,
                    "stage_id": st["stage_id"],
                    "title_vi": st["title_vi"],
                    "ok": stage_ok,
                    "recovered": recovered,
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
                    "percent": min(93, pct_done),
                    "stage_results": list(stage_results),
                },
            )

        # ------------------------------------------------------------------
        # Zero-Drop Completeness Gate (Before Export Deliverables!)
        # ------------------------------------------------------------------
        if ordered_group_names and len(ordered_group_names) >= 2:
            try:
                bridge.enforce_group_order(ordered_group_names)
            except Exception:
                pass

        fp_final = bridge.get_layer_tree_fingerprint()
        completeness_gate = self._evaluate_completeness_gate(plan_data, stages, stage_results, fp_final)
        completion_status = completeness_gate["status"]  # "COMPLETED" | "INCOMPLETE"

        # ------------------------------------------------------------------
        # Final Stage: Auto Export Deliverables 100% Inside `projects/`
        # ------------------------------------------------------------------
        self._emit(
            progress_cb,
            "multistage_export",
            f"Cổng kiểm tra: {completion_status} • Đang xuất Master .psd, .png, .jpg & báo cáo vào thư mục Project...",
            {
                "multistage": True,
                "stage_index": total_stages,
                "total_stages": total_stages,
                "percent": 96,
                "completion_status": completion_status,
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
            if deliverables.get("ok") and deliverables.get("report_path"):
                rp = Path(deliverables["report_path"])
                if rp.exists():
                    try:
                        rep_data = json.loads(rp.read_text(encoding="utf-8"))
                        rep_data["completion_status"] = completion_status
                        rep_data["completeness_gate"] = completeness_gate
                        rep_data["ordered_group_names"] = ordered_group_names
                        rep_data["stage_results"] = stage_results
                        rp.write_text(json.dumps(rep_data, ensure_ascii=False, indent=2), encoding="utf-8")
                    except Exception:
                        pass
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

        passed_cnt = sum(1 for r in stage_results if r["self_qc_verdict"] in ("PASS", "PASS_AFTER_RETRY", "RECOVERED"))
        kept_cnt = sum(1 for r in stage_results if r["self_qc_verdict"] in ("KEPT_WITH_NOTE", "RECOVERED_WITH_NOTE"))

        if completion_status == "INCOMPLETE":
            overall_verdict = "INCOMPLETE"
            lines = [
                f"⚠ Quy trình **Đa Chặng ({total_stages} chặng)** dừng ở trạng thái **INCOMPLETE** (chưa đủ thành phần sau Vòng cứu hộ):",
            ]
        else:
            overall_verdict = "PASS" if kept_cnt == 0 and passed_cnt > 0 else "WARN"
            lines = [
                f"Đã hoàn tất quy trình **Đa Chặng ({total_stages} chặng)** — Trạng thái: **COMPLETED**:",
            ]

        for r in stage_results:
            v = r["self_qc_verdict"]
            icon = (
                "✓"
                if v in ("PASS", "PASS_AFTER_RETRY", "RECOVERED")
                else ("⚠" if v in ("KEPT_WITH_NOTE", "RECOVERED_WITH_NOTE") else ("↩" if v == "ROLLED_BACK_FAIL" else "•"))
            )
            note = f" — {r['issues_vi']}" if r.get("issues_vi") else ""
            lines.append(f"- {icon} **Chặng {r['stage_index']}/{total_stages}: {r['title_vi']}** (`Self-QC {v}`){note}")

        if completion_status == "INCOMPLETE" and completeness_gate["missing_components"]:
            lines.append("")
            lines.append("**Thành phần còn thiếu / chưa đạt (Zero-Drop Completeness Gate):**")
            for item in completeness_gate["missing_components"]:
                lines.append(f"- ✕ {item}")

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
                    "completion_status": completion_status,
                    "completeness_gate": completeness_gate,
                    "stage_results": stage_results,
                    "deliverables": deliverables,
                    "doc_key": doc_key,
                },
            )

        done_msg = (
            "Hoàn tất toàn bộ Đa Chặng (COMPLETED) & xuất thành phẩm."
            if completion_status == "COMPLETED"
            else f"Kết thúc ở trạng thái INCOMPLETE ({len(completeness_gate['missing_components'])} thành phần còn thiếu)."
        )
        self._emit(
            progress_cb,
            "done",
            done_msg,
            {
                "multistage": True,
                "stage_index": total_stages,
                "total_stages": total_stages,
                "percent": 100,
                "completion_status": completion_status,
                "stage_results": stage_results,
            },
        )

        return PlannerTurnResult(
            ok=(completion_status == "COMPLETED"),
            mode="hybrid" if last_tutorial_steps else "execute",
            reply_vi=reply_vi,
            thinking_vi=str(plan_data.get("summary_vi") or f"Đã điều phối {total_stages} chặng động ({completion_status})."),
            active_brand=active_brand.brand_slug if active_brand else None,
            provider_used=provider_used,
            snapshot_id=snap_id,
            layer_changes=all_layer_changes[-12:],
            tutorial_steps=last_tutorial_steps,
            project_event=project_event,
            plan_json={
                "multistage_plan": plan_data,
                "ordered_group_names": ordered_group_names,
                "stage_results": stage_results,
                "completeness_gate": completeness_gate,
                "deliverables": deliverables,
            },
            execution_result={
                "multistage": True,
                "completion_status": completion_status,
                "completeness_gate": completeness_gate,
                "ordered_group_names": ordered_group_names,
                "stage_results": stage_results,
                "deliverables": deliverables,
            },
            self_qc_verdict=overall_verdict,
            self_qc_detail={
                "multistage": True,
                "completion_status": completion_status,
                "completeness_gate": completeness_gate,
                "passed_stages": passed_cnt,
                "total_stages": total_stages,
                "stage_results": stage_results,
            },
            qc_audit=last_qc_bundle,
            stage_results=stage_results,
            deliverables=deliverables if deliverables.get("ok") else None,
            elapsed_sec=total_elapsed,
            error=(
                None
                if completion_status == "COMPLETED"
                else f"INCOMPLETE: {'; '.join(completeness_gate['missing_components'])}"
            ),
        )
