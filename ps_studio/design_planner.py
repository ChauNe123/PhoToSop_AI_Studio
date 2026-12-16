"""Real Multimodal AI Design Planner (V4.2.1) — agy Pro Headless + Non-Destructive Guard + Universal QC Audit.

Upgrades in V4.2.1 (System-Wide General for ALL Design Genres):
1. Primary `agy` CLI Headless Brain (Antigravity Pro) with Gemini API automatic fallback.
2. System-Wide Non-Destructive Anti-Stacking Rule + Deterministic Guard: before creating
   any global Adjustment Layer (`Curves`, `Exposure`, `Levels`, `Color Balance`,
   `Hue/Saturation`, `Photo Filter`), checks the live Photoshop Layer Tree and updates
   matching existing layer IDs in-place (`~ SỬA`) so highlights/shadows never crush or blow out.
3. Tightened General Pass 2 Visual Self-QC Loop (`SELF_QC_PROMPT_TEMPLATE`): flags `RETRY`
   for crushed blacks, blown highlights, harsh/unnatural color/contrast, layout misalignment,
   duplicate stacked layers, or insufficient fidelity to user requirements.
4. Universal QC Evidence Vault (`qc_audit/`): saves `turn_XXX_before.jpg`, `turn_XXX_after.jpg`,
   and `turn_XXX.json` for BOTH managed Projects (`projects/<Project>/qc_audit/`) AND
   ad-hoc external photos (`projects/_adhoc_qc_audit/`).
"""

from __future__ import annotations

import json
import shutil
import tempfile
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .asset_folder_scanner import AssetFolderScanner
from .asset_generator import AssetGenerator
from .multistage_orchestrator import MultiStageOrchestrator
from .brain_provider import (
    BrainProvider,
    ContextDietPacket,
    _overlay_coordinate_grid,
    compact_layer_tree,
    overlay_coordinate_grid,
    resize_image_for_context_diet,
)
from .brand_manager import BrandManager, BrandProfile
from .knowledge_router import KnowledgeRouter
from .multi_asset_pipeline import AssetSpec, MultiAssetPipeline
from .project_workspace import DEFAULT_WORKSPACE_ROOT, ProjectWorkspace
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS
from .ps_state_watcher import HumanEditDiff, PSStateWatcher


ProgressCallback = Callable[[str, str], None]

SUPPORTED_BATCH_OPS = {
    "ensure_standard_groups",
    "place_smart_object",
    "solid_color",
    "curves",
    "hue_saturation",
    "levels",
    "color_balance",
    "exposure",
    "photo_filter",
    "high_pass",
    "surface_blur",
    "frequency_separation",
    "add_layer_mask",
    "gaussian_blur",
    "layer_style",
    "add_text",
    "update_text",
    "set_layer_properties",
    "update_layer_color_or_adjustment",
    "transform_layer",
    "duplicate_layer",
    "delete_layer",
    "remove_regions",
    "inpaint_regions",
    "select_subject_mask",
    "remove_background",
    "create_gradient_fill",
    "gradient_fill",
    "add_shape_layer",
    "shape_layer",
    "enforce_group_order",
    "reorder_layer_in_group",
    "enforce_text_line_spacing",
    "export_deliverables",
}

ADJUSTMENT_OP_TO_PS_KIND = {
    "curves": "LayerKind.CURVES",
    "exposure": "LayerKind.EXPOSURE",
    "levels": "LayerKind.LEVELS",
    "color_balance": "LayerKind.COLORBALANCE",
    "hue_saturation": "LayerKind.HUESATURATION",
    "photo_filter": "LayerKind.PHOTOFILTER",
}

V42_SYSTEM_PROMPT = """Bạn là Senior Retoucher & Art Director điều khiển TRỰC TIẾP Adobe Photoshop 2024 Local qua Action Manager.
Bạn đang nhìn thấy ảnh canvas thật của Photoshop 2024 (nếu đang mở tài liệu), toàn bộ cây Layer, lịch sử hội thoại gần nhất và mọi ảnh người dùng dán/kéo thả kèm theo.

NGUYÊN TẮC BẮT BUỘC (ÁP DỤNG TỔNG QUÁT CHO MỌI THỂ LOẠI THIẾT KẾ):
1. LUẬT BRAND SẮT: Mặc định KHÔNG có Brand nào. TUYỆT ĐỐI KHÔNG nhắc tên, KHÔNG gợi ý và KHÔNG áp màu của bất kỳ Brand nào trừ khi có block [ACTIVE BRAND GUIDELINE] ở ngữ cảnh bên dưới.
2. TÔN TRỌNG SỬA TAY: Nếu có [HUMAN EDIT DIFF], bảo toàn 100% layer Quản lý/User vừa sửa/ẩn/xóa/Ctrl+Z.
3. QUY TẮC NON-DESTRUCTIVE CHỐNG CHỒNG ĐÈ LAYER HỎNG ẢNH (BẮT BUỘC MỌI LƯỢT):
   - Trước khi tạo bất kỳ Adjustment Layer mới nào (`curves`, `exposure`, `levels`, `color_balance`, `hue_saturation`, `photo_filter`), BẮT BUỘC rà soát `[CURRENT PS 2024 LAYER TREE]` và `[RECENT CONVERSATION HISTORY]`.
   - Nếu đã tồn tại Layer cùng loại hoặc cùng mục đích trên ảnh -> **BẮT BUỘC `~ SỬA` trực tiếp trên `layer_id` cũ đó** bằng `update_layer_color_or_adjustment` hoặc `set_layer_properties` (TUYỆT ĐỐI KHÔNG tạo chồng thêm Adjustment Layer trùng lặp làm bết đen vùng tối, cháy sáng vùng sáng hoặc vỡ dải tương phản).
   - Bám sát ĐẦY ĐỦ dữ liệu thực tế của phiên (ảnh canvas mới nhất, cây Layer hiện tại, lịch sử 6–8 lượt gần nhất, mọi ảnh đính kèm/dán `Ctrl+V`, `Human Edit Diff`, và `Brand Guideline` nếu project có gắn) để lập kế hoạch chi tiết, tinh tế, giữ trọn chi tiết vùng tối/vùng sáng và khớp chính xác yêu cầu người dùng.
4. KHÓA LAYER ĐÍCH DANH: Nếu có block [LOCKED TARGET LAYER], bạn CHỈ ĐƯỢC phép sửa trực tiếp đúng `layer_id` đó (hoặc tạo 1 Adjustment Layer có `clipping_mask: true` gắn vào đúng `target_layer_id` đó nếu layer bị khóa là Smart Object/ảnh gốc). CẤM sửa/xóa các layer khác!
5. QUY TẮC TỌA ĐỘ, CLIPPING, KHUNG CHỨA & FONT TIẾNG VIỆT (LINE-SPACING GUARD):
   - Trong `place_smart_object`: `(x, y)` là tọa độ **góc trên-trái (`top-left`)**, KHÔNG phải tâm (`x: 0, y: 0` cho ảnh phủ full canvas). Nếu là ảnh PNG trong suốt khớp nguyên khung canvas -> đặt `"full_frame": true` để không bị trim lệch đỉnh.
   - Khi gắn Adjustment Layer chỉ ảnh hưởng 1 Smart Object vừa đặt trong cùng batch -> đặt `"target_ref": "<save_as_key>"` (hoặc `"target_layer_id": <id>`) VÀ `"clipping_mask": true` để gắn chuẩn mũi tên `↳`.
   - Font tiếng Việt ưu tiên `FzPoppins-Bold`, `FzPoppins-Black`, `BeVietnamPro-Bold`, `SegoeUI-Bold`. KHÔNG dùng ký tự `✓` với `ArialMT` (dùng dấu `•` thay thế).
   - Khi đặt chữ/icon vào bên trong khung/thẻ chứa đã có trên canvas -> căn theo đúng tọa độ `bounds` thật của khung và đặt `max_width_px` khoảng **75%–82%** chiều rộng khung (chống chạm icon & tràn mép).
   - **Line-Spacing Guard:** Khi xếp nhiều Text Layer chồng nhau theo chiều dọc (đặc biệt tiêu đề tiếng Việt có dấu tầng như Ồ, Ề, Ệ, Ằ, Ụ...), chừa khoảng hở dọc rõ ràng (`top` dòng dưới cách `bottom` dòng trên tối thiểu 18% cỡ chữ, khoảng `10–20px`) — không bao giờ để dấu chạm/dính nhau.
   - **Luật thứ tự lớp trong Group (`reorder_layer_in_group`):** Khi đặt một layer khung/thẻ/nền mới vào một Group đã có sẵn Icon hoặc Text Layer, BẮT BUỘC gọi `reorder_layer_in_group` đẩy layer khung/nền đó xuống `"bottom"` (hoặc kéo Text/Icon lên `"top"`) để tuyệt đối không bao giờ che khuất chữ/icon!
   - **Luật đọc lưới thước tọa độ `0.0–1.0`:** Khi ảnh tham chiếu hoặc ảnh canvas đính kèm có lưới thước `10×10` (nhãn `0.1..0.9` ở viền trái và trên), BẮT BUỘC đọc chính xác tọa độ tỷ lệ `[x, y, w, h]` trực tiếp từ lưới thước trên ảnh tham chiếu rồi nhân với kích thước canvas thật (`W×H`) để đặt Smart Object, Icon, Khung và Text chuẩn xác ngay từ lượt đầu tiên.
6. NON-DESTRUCTIVE: Ưu tiên Adjustment Layer, Smart Object, Layer Mask, Frequency Separation; điều chỉnh thông số mượt mà, bảo toàn dải động (dynamic range) tự nhiên.
7. BỘ LUẬT BẤT BIẾN VỀ CÔNG CỤ NATIVE ADOBE PHOTOSHOP 2024 (ÁP DỤNG MỌI THỂ LOẠI THIẾT KẾ):
   - **Luật Layer sạch (Clean Surface Before Placement):** KHÔNG BAO GIỜ đặt Text Layer mới hoặc vật thể mới đè trực tiếp lên nội dung/chữ cũ chưa được xóa sạch hoặc chưa được ẩn/che nền hợp lệ.
   - **Luật giới hạn `Content-Aware Fill` (`remove_regions`):** CHỈ dùng `Content-Aware Fill` cho các vùng vật thể/chữ **nhỏ** nằm trên nền **đơn giản, đồng nhất** (truyền `boxes: [[x1, y1, x2, y2], ...]` tỉ lệ `0.0–1.0`, bao cả bóng đổ, không cắt lẹm chủ thể chính, `feather_px: 6`). Với vùng **lớn** hoặc nền **phức tạp nhiều chi tiết** (dễ bị CAF nhân bản rác/méo hình), ƯU TIÊN tách chủ thể (`select_subject_mask` = `Select Subject + Layer Mask`) + dựng nền sạch bằng công cụ Photoshop (`solid_color` / Gradient / Mask), hoặc làm phần chắc chắn bằng tool Photoshop rồi kết hợp `mode: "hybrid"` + **Tutorial Highlight** cho phần tinh chỉnh khó.
   - **Luật tách chủ thể (`select_subject_mask`):** Khi cần tách chủ thể/tách nền, gọi `{"op": "select_subject_mask", "name": "Subject_Cutout", "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)", "duplicate_if_background": true, "hide_background": true, "feather_px": 0.5}` để tạo Layer Mask Non-Destructive chỉnh được bằng Brush `B`.
   - **Luật Group chuẩn (`parent_group`):** Truyền `parent_group` cho TẤT CẢ các lệnh tạo Layer (`add_text`, `select_subject_mask`, `remove_regions`, `place_smart_object`, Adjustment Layers...) khi tài liệu có bộ Group chuẩn `[01]..[06]` — TUYỆT ĐỐI không tạo Group rỗng rồi vứt layer ra ngoài!
8. STRICT PROMPT ADHERENCE & PHẠM VI CÔNG CỤ (CẤM LÀM THỪA):
   - **CHỈ thực hiện ĐÚNG và ĐỦ** những gì người dùng yêu cầu trong `[USER PROMPT]` hiện tại.
   - **TUYỆT ĐỐI KHÔNG** tự ý thêm bất kỳ Adjustment Layer đổi màu/sáng/tối nào (`curves`, `exposure`, `levels`, `color_balance`, `hue_saturation`, `photo_filter`, `solid_color`) hay vignette/hiệu ứng phụ nào nếu người dùng KHÔNG yêu cầu chỉnh màu/sáng.
   - CHỈ dùng `compose_attachments` / tạo asset mới (icon, mũi tên, mockup, background mới) khi người dùng yêu cầu RÕ vẽ/tạo thành phần mới hoặc ghép nhiều ảnh — **TUYỆT ĐỐI KHÔNG** gọi khi người dùng chỉ chỉnh sửa ảnh có sẵn.
   - Nếu phần nào quá phức tạp cho tự động hóa hoàn toàn -> thực thi phần làm chắc chắn bằng tool Photoshop 2024 trước, rồi dùng `mode: "hybrid"` kèm `tutorial_steps` để bật Tutorial Highlight chỉ rõ bước cho người dùng tinh chỉnh tay tiếp.

TRẢ VỀ DUY NHẤT 1 OBJECT JSON HỢP LỆ (không markdown ngoài JSON) THEO SCHEMA:
{
  "mode": "execute | hybrid | tutorial | project_action | answer",
  "thinking_vi": "Phân tích ngắn gọn ảnh thật + cây Layer + lịch sử lượt trước + quyết định kỹ thuật (2-4 câu)",
  "reply_vi": "Phản hồi tự nhiên, rõ ràng bằng tiếng Việt (hỗ trợ Markdown **đậm**, `code`, bullet)",
  "history_name": "Tên bước Ctrl+Z ngắn gọn (cho mode execute/hybrid)",
  "operations": [
    // Dùng ĐÚNG tên op & tham số bên dưới:
    // {"op": "curves", "name": "...", "points": [[0,0],[128,140],[255,255]], "channel": "composite|red|green|blue", "opacity": 80, "blend_mode": "normal", "group_name": "...", "target_layer_id": null, "target_ref": null, "clipping_mask": false}
    // {"op": "levels", "name": "...", "shadow_in": 5, "gamma": 1.08, "highlight_in": 250, "opacity": 100, "target_layer_id": null, "clipping_mask": false}
    // {"op": "hue_saturation", "name": "...", "hue": 0, "saturation": 12, "lightness": 4, "colorize": false, "opacity": 100, "target_layer_id": null, "clipping_mask": false}
    // {"op": "color_balance", "name": "...", "shadows": [0,0,0], "midtones": [4,-2,-4], "highlights": [4,2,-3], "opacity": 70, "target_layer_id": null, "clipping_mask": false}
    // {"op": "exposure", "name": "...", "exposure": 0.25, "offset": 0.0, "gamma_correction": 1.0, "opacity": 100, "target_layer_id": null, "clipping_mask": false}
    // {"op": "photo_filter", "name": "...", "hex_color": "#EC8A00", "density": 20, "opacity": 65, "target_layer_id": null, "clipping_mask": false}
    // {"op": "solid_color", "name": "...", "hex_color": "#111827", "parent_group": "[01] BACKGROUND & ENVIRONMENT", "opacity": 30, "blend_mode": "soft_light", "target_layer_id": null, "clipping_mask": false}
    // {"op": "create_gradient_fill", "name": "BG_Gradient", "gradient_type": "linear|radial", "angle": 135, "stops": [{"pos":0,"hex":"#0F172A","opacity":100},{"pos":100,"hex":"#1E293B","opacity":100}], "parent_group": "[01] BACKGROUND & ENVIRONMENT", "opacity": 100, "blend_mode": "normal"}
    // {"op": "add_shape_layer", "shape": "rectangle|rounded_rect|ellipse|line", "name": "Accent_Bar", "x": 100, "y": 200, "width": 320, "height": 64, "corner_radius": 16, "thickness": 8, "angle": 0, "hex_color": "#FFFFFF", "parent_group": "[05] TYPOGRAPHY & BADGES", "opacity": 100}
    // {"op": "frequency_separation", "group_name": "FreqSep_Retouch", "blur_radius": 5.0, "high_pass_radius": 2.5, "low_opacity": 70, "high_opacity": 40}
    // {"op": "surface_blur", "radius": 6.0, "threshold": 15, "layer_id": null}
    // {"op": "high_pass", "radius": 2.5, "blend_mode": "overlay", "opacity": 45, "layer_id": null}
    // {"op": "gaussian_blur", "radius": 6.0, "layer_id": null}
    // {"op": "add_layer_mask", "layer_id": null, "reveal_all": true}
    // {"op": "layer_style", "layer_id": null, "drop_shadow": {"color":"#000000","opacity":65,"angle":120,"distance":10,"size":18}, "outer_glow": {"color":"#FFFFFF","opacity":40,"size":18}}
    // {"op": "add_text", "text": "Tiếng Việt chuẩn\nDòng 2", "name": "Headline", "parent_group": "[05] TYPOGRAPHY & BADGES", "x": 540, "y": 180, "font_name": "FzPoppins-Bold", "font_size": 52, "max_width_px": 920, "hex_color": "#FFFFFF", "alignment": "center"}
    // {"op": "update_text", "layer_id": 12, "new_text": "...", "hex_color": "#FFFFFF", "font_size": 48}
    // {"op": "set_layer_properties", "layer_id": 12, "visible": true, "opacity": 50, "blend_mode": "soft_light", "new_name": "..."}
    // {"op": "update_layer_color_or_adjustment", "layer_id": 12, "adjustment_type": "auto|solid_color|hue_saturation|curves|levels|color_balance|exposure|photo_filter", "hex_color": "#...", "hue": 0, "saturation": 0, "lightness": 0, "points": [[0,0],[128,140],[255,255]], "shadow_in": 0, "gamma": 1.0, "highlight_in": 255, "shadows": [0,0,0], "midtones": [0,0,0], "highlights": [0,0,0], "exposure": 0.0, "offset": 0.0, "gamma_correction": 1.0, "density": 15, "opacity": 45}
    // {"op": "transform_layer", "layer_id": 12, "dx": 0, "dy": 0, "scale_x": 100, "scale_y": 100, "angle": 0, "skew_x": 0, "skew_y": 0, "perspective_corners": null}
    // {"op": "duplicate_layer", "layer_id": null, "new_name": "...", "parent_group": null}
    // {"op": "delete_layer", "layer_id": 12}
    // {"op": "place_smart_object", "file_path": "D:/...", "name": "...", "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)", "x": 0, "y": 0, "width": 500, "opacity": 100, "blend_mode": "normal", "full_frame": false, "save_as": "subj_1"}
    // {"op": "remove_regions", "name": "Cleaned_Object_Removal", "parent_group": null, "boxes": [[0.65, 0.52, 0.92, 0.78]], "expand_pct": 0.02, "feather_px": 6}
    // {"op": "select_subject_mask", "name": "Subject_Cutout", "parent_group": "[03] MAIN SUBJECTS (SMART OBJECTS)", "layer_id": null, "duplicate_if_background": true, "hide_background": true, "feather_px": 0.5, "invert": false}
    // {"op": "enforce_group_order", "ordered_group_names": ["[06] GLOBAL COLOR GRADING", "[05] TYPOGRAPHY & BADGES", "..."]}
    // {"op": "reorder_layer_in_group", "layer_id": 12, "target_ref": "card_1", "position": "bottom|top", "before_layer_id": null, "after_layer_id": null}
    // {"op": "enforce_text_line_spacing", "min_gap_ratio": 0.18, "min_gap_px": 8}
    // {"op": "export_deliverables", "stem": "Final_Design", "hide_reference_layers": true, "save_psd": true, "export_png": true, "export_jpg": true, "write_report": true}
    // {"op": "ensure_standard_groups"}
  ],
  "tutorial_steps": [
    // Dùng cho mode "tutorial" hoặc "hybrid"
  ],
  "project_action": {
    // CHỈ dùng khi mode == "project_action":
    // "action": "create_project | open_project | delete_project | close_document | switch_document | restore_snapshot | export_final | before_after | undo | brand_register | brand_bind | compose_attachments"
    // "params": { "name": "...", "preset": "square|poster|banner|print_a4", "width": 1080, "height": 1080, "snapshot_id": "v00", "fmt": "png", "steps": 1, "brand_name": "...", "brand_slug": "...", "headline": "..." }
  }
}

CHỌN MODE CHÍNH XÁC:
- Tạo/mở/xóa Project, đóng/đổi tab, xem trước/sau, undo, khôi phục snapshot, xuất PNG/JPG, hoặc lưu/gắn brand -> `mode: "project_action"`.
- Chỉnh màu/sáng/da/chữ/xóa vật thể (`remove_regions` native Content-Aware Fill)/tách chủ thể (`select_subject_mask` native Select Subject + Layer Mask) tự động -> `mode: "execute"` với `operations[]` thật.
- Khi có phần quá phức tạp cho tự động hóa (Liquify `Shift+Ctrl+X`, tô Brush tinh chỉnh tóc/mask tay) -> thực thi phần chắc chắn bằng tool Photoshop rồi trả `mode: "hybrid"` kèm `tutorial_steps` để bật Tutorial Highlight hướng dẫn người dùng.
- Hỏi "chỉ tao / hướng dẫn tao tự làm..." -> `mode: "tutorial"`.
- Chỉ hỏi tư vấn/nhận xét ảnh -> `mode: "answer"` (KHÔNG điền `operations[]`)."""

SELF_QC_PROMPT_TEMPLATE = """Bạn là Senior QA Art Director đang tự kiểm tra thị giác nghiêm ngặt (Pass 2 Self-QC — áp dụng tổng quát cho mọi thể loại thiết kế) giữa 2 ảnh đính kèm:
- Ảnh 1: TRƯỚC KHI CHỈNH (Before)
- Ảnh 2: SAU KHI CHỈNH TRÊN PHOTOSHOP 2024 (After)

THÔNG TIN LƯỢT CHẠY:
- Chế độ thực thi: {execution_mode_info}
- Yêu cầu người dùng: {user_prompt}
- Khóa Layer (nếu có): {locked_info}
- Operations đã chạy: {ops_json}
- Layer thay đổi thực tế: {changes_json}

TIÊU CHÍ CHẤM NGHIÊM NGẶT (PHẢI TRẢ `"verdict": "RETRY"` HOẶC `"FAIL"` NẾU VI PHẠM BẤT KỲ ĐIỂM NÀO):
1. **Dải sáng/tối (Dynamic Range):** Ảnh `After` có bị mất chi tiết vùng tối (bết đen / crushed blacks) hoặc cháy vùng sáng (blown highlights) so với ảnh gốc không?
2. **Màu sắc & Tương phản:** Màu sắc, độ bão hòa hoặc độ tương phản có bị gắt, chói, ám màu hoặc thiếu tự nhiên không?
3. **Bố cục, Chữ, Dấu Tiếng Việt & Layer sạch:** Có bị text đè lên chữ/vật thể cũ chưa xóa sạch, lỗi ô vuông chữ (`▯`), **dính/chạm dấu tiếng Việt giữa các dòng tiêu đề xếp chồng dọc (`Ồ, Ề, Ệ, Ằ, Ụ...` khi `bottom` dòng trên chạm `top` dòng dưới)**, chữ tràn mép khung chứa (>82% khung), lệch tọa độ, sai tỷ lệ, CAF nhân bản rác/méo chủ thể, hoặc lộ viền cắt ghép không?
4. **Kỷ luật Layer Non-Destructive & Group:** Có tạo chồng/trùng lặp Adjustment Layer cùng loại (`Curves`, `Exposure`, `Levels`, `Color Balance`, `Hue/Saturation`, `Photo Filter`), vứt layer ra ngoài Group chuẩn, hoặc sửa nhầm Layer ngoài khóa không?
5. **Strict Prompt Adherence & Xóa vật thể (nếu có `remove_regions`):** Kết quả có làm **ĐÚNG và ĐỦ** yêu cầu hiện tại mà KHÔNG làm thừa (ví dụ: không tự ý đổi màu/sáng khi người dùng chỉ yêu cầu xóa vật thể hoặc sửa chữ) không? Nếu có `remove_regions`, soi kỹ xem vật thể thừa & bóng đổ đã sạch hoàn toàn chưa, nền vẽ bù có tự nhiên và không cắt lẹm vào chủ thể chính không; nếu còn sót vật thể/bóng đổ, bị CAF nhân bản rác, hoặc làm thừa ngoài yêu cầu -> trả `"verdict": "RETRY"` (kèm `fix_operations` sửa chắc chắn) hoặc `"verdict": "FAIL"` (kèm `tutorial_steps` để hoàn tác sạch và hướng dẫn người dùng làm tay)!

QUY TẮC QUYẾT ĐỊNH:
- Nếu ảnh `After` đạt cả 5 tiêu chí trên (đẹp tự nhiên, bảo toàn chi tiết vùng tối/sáng, đúng yêu cầu, không chồng layer trùng lặp) -> trả `"verdict": "PASS"`.
- Nếu phát hiện bất kỳ lỗi nào trong 5 tiêu chí trên -> BẮT BUỘC trả `"verdict": "RETRY"` kèm `fix_operations` tinh chỉnh chuẩn xác hơn (hệ thống sẽ tự `undo(1)` trước khi chạy `fix_operations`, nên `fix_operations` cần sửa trực tiếp bằng `update_layer_color_or_adjustment` cho layer đã có từ trước hoặc thông số dịu/chính xác hơn).

TRẢ VỀ DUY NHẤT 1 JSON:
{{
  "verdict": "PASS | RETRY",
  "score": 8,
  "issues_vi": "Nhận xét ngắn gọn 1-2 câu bằng tiếng Việt về dải sáng/tối, màu sắc, bố cục và kỷ luật layer",
  "fix_operations": [],
  "fix_reply_vi": "",
  "tutorial_steps": []
}}"""


@dataclass
class PlannerTurnResult:
    ok: bool
    mode: str  # execute | hybrid | tutorial | project_action | answer | error
    reply_vi: str
    thinking_vi: str = ""
    active_brand: Optional[str] = None
    provider_used: str = ""
    human_diff_summary: Optional[str] = None
    selected_skills: List[str] = field(default_factory=list)
    snapshot_id: Optional[str] = None
    layer_changes: List[Dict[str, Any]] = field(default_factory=list)
    tutorial_steps: List[Dict[str, Any]] = field(default_factory=list)
    before_after_pair: Optional[Dict[str, str]] = None
    project_event: Optional[Dict[str, Any]] = None
    plan_json: Dict[str, Any] = field(default_factory=dict)
    execution_result: Dict[str, Any] = field(default_factory=dict)
    self_qc_verdict: str = "SKIPPED"  # PASS | PASS_AFTER_RETRY | ROLLED_BACK_FAIL | SKIPPED | WARN
    self_qc_detail: Dict[str, Any] = field(default_factory=dict)
    qc_audit: Optional[Dict[str, Any]] = None
    history_turns_sent: int = 0
    locked_layer_id: Optional[int] = None
    locked_layer_name: Optional[str] = None
    stage_results: List[Dict[str, Any]] = field(default_factory=list)
    deliverables: Optional[Dict[str, Any]] = None
    elapsed_sec: float = 0.0
    error: Optional[str] = None

    @property
    def intent(self) -> str:
        return self.mode

    @property
    def message_vi(self) -> str:
        return self.reply_vi

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _compute_layer_change_badges(
    before_fp: Optional[Dict[str, Any]],
    after_fp: Optional[Dict[str, Any]],
    ops_executed: Optional[Sequence[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Compare live PS 2024 layer tree before/after execution into `+ MỚI` / `~ SỬA` / `= GIỮ`."""
    if not after_fp or not after_fp.get("has_document"):
        return []
    prev_map = {l["id"]: l for l in (before_fp or {}).get("layers", [])}
    explicitly_updated_ids = set()
    for op in ops_executed or []:
        if op.get("op") in (
            "update_layer_color_or_adjustment",
            "set_layer_properties",
            "update_text",
            "transform_layer",
            "layer_style",
        ):
            lid = op.get("layer_id") or op.get("target_layer_id")
            if lid is not None:
                try:
                    explicitly_updated_ids.add(int(lid))
                except Exception:
                    pass

    out: List[Dict[str, Any]] = []
    for lyr in after_fp.get("layers", []):
        lid = lyr["id"]
        name = lyr.get("name", f"Layer#{lid}")
        if lid not in prev_map:
            out.append({"status": "new", "badge": "+ MỚI", "id": lid, "name": name, "kind": lyr.get("kind")})
        else:
            p = prev_map[lid]
            changed = (
                lid in explicitly_updated_ids
                or p.get("name") != lyr.get("name")
                or p.get("visible") != lyr.get("visible")
                or abs(float(p.get("opacity", 100)) - float(lyr.get("opacity", 100))) >= 0.5
                or p.get("blend_mode") != lyr.get("blend_mode")
                or p.get("text_content") != lyr.get("text_content")
                or p.get("text_color") != lyr.get("text_color")
                or p.get("bounds") != lyr.get("bounds")
                or sorted(p.get("effects") or []) != sorted(lyr.get("effects") or [])
                or p.get("has_mask") != lyr.get("has_mask")
                or p.get("grouped") != lyr.get("grouped")
            )
            if changed:
                out.append({"status": "modified", "badge": "~ SỬA", "id": lid, "name": name, "kind": lyr.get("kind")})

    kept_count = 0
    for lyr in after_fp.get("layers", []):
        if lyr["id"] in prev_map and not any(item["id"] == lyr["id"] for item in out):
            if not lyr.get("is_group"):
                out.append({"status": "kept", "badge": "= GIỮ", "id": lyr["id"], "name": lyr.get("name"), "kind": lyr.get("kind")})
                kept_count += 1
                if kept_count >= 3:
                    break
    return out


class DesignPlanner:
    """Real Multimodal AI Orchestrator for Adobe Photoshop 2024 (V4.2)."""

    def __init__(
        self,
        workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT,
        brain: Optional[BrainProvider] = None,
        enable_self_qc: bool = True,
    ) -> None:
        self.workspace_root = Path(workspace_root)
        self.workspace = ProjectWorkspace(self.workspace_root)
        self.brand_mgr = BrandManager(self.workspace_root)
        self.knowledge = KnowledgeRouter(self.workspace_root)
        self.folder_scanner = AssetFolderScanner(max_depth=3)
        self.asset_gen = AssetGenerator(self.workspace_root)
        self.compositor = MultiAssetPipeline(self.workspace, self.asset_gen)
        self.brain = brain or BrainProvider(preferred_mode="auto")
        self.enable_self_qc = enable_self_qc
        self._tmp_ctx_dir = Path(tempfile.gettempdir()) / "ps_studio_v42_ctx"
        self._tmp_ctx_dir.mkdir(parents=True, exist_ok=True)
        self._ad_hoc_baselines_by_doc: Dict[str, Dict[str, Any]] = {}
        self._ad_hoc_history_by_doc: Dict[str, List[Dict[str, Any]]] = {}
        self.orchestrator = MultiStageOrchestrator(self)

    def _emit_progress(
        self,
        cb: Optional[ProgressCallback],
        stage: str,
        msg: str,
        meta: Optional[Dict[str, Any]] = None,
    ) -> None:
        if cb:
            try:
                if meta is not None:
                    try:
                        cb(stage, msg, meta)
                        return
                    except TypeError:
                        pass
                cb(stage, msg)
            except Exception:
                pass

    @staticmethod
    def _normalize_tutorial_steps(raw_steps: Any) -> List[Dict[str, Any]]:
        """Normalize tutorial steps whether AI returns list[str], list[dict], or mixed."""
        if not raw_steps:
            return []
        items = [raw_steps] if isinstance(raw_steps, (str, dict)) else list(raw_steps)
        out: List[Dict[str, Any]] = []
        for idx, item in enumerate(items, start=1):
            if isinstance(item, dict):
                entry = dict(item)
                entry.setdefault("step", idx)
                entry.setdefault("title", f"Bước {idx}")
                entry.setdefault("instruction", str(entry.get("description") or entry.get("text") or ""))
                entry.setdefault("shortcut", "")
                entry.setdefault("ui_region", "toolbar_left")
                out.append(entry)
            elif item is not None:
                text = str(item).strip()
                if not text:
                    continue
                out.append(
                    {
                        "step": idx,
                        "title": f"Bước {idx}",
                        "instruction": text,
                        "shortcut": "",
                        "ui_region": "toolbar_left",
                    }
                )
        return out

    # ------------------------------------------------------------------
    # Item 1: Per-Document Isolated Conversation Memory & Session Cut ("Chat mới")
    # ------------------------------------------------------------------
    @staticmethod
    def resolve_doc_session_key(
        project_dir: Optional[Path],
        app_info: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Return a stable normalized key identifying the active Photoshop document/tab."""
        info = app_info or {}
        act_path = str(info.get("active_path") or "").strip()
        if act_path:
            try:
                return f"path::{Path(act_path).resolve().as_posix().lower()}"
            except Exception:
                return f"path::{act_path.lower()}"
        act_doc = str(info.get("active_document") or "").strip()
        if act_doc:
            return f"doc::{act_doc.lower()}"
        if project_dir:
            try:
                return f"proj::{Path(project_dir).resolve().as_posix().lower()}"
            except Exception:
                return f"proj::{str(project_dir).lower()}"
        return "home"

    def reset_chat_session(
        self,
        project_dir: Optional[Path | str] = None,
        doc_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Start a fresh chat session without deleting any PSD, Layers, or Snapshots.

        - Clears in-RAM ad-hoc history for `doc_key` (or all in-RAM sessions if `doc_key` is None).
        - If inside a managed Project, appends a `session_reset` cut marker to `chat_history.json`
          so future turns only see messages after this cut (preserving full audit archive on disk).
        """
        pdir = Path(project_dir) if project_dir else None
        if doc_key:
            self._ad_hoc_history_by_doc.pop(doc_key, None)
        else:
            self._ad_hoc_history_by_doc.clear()

        marker_written = False
        if pdir and (pdir / "project_meta.json").exists():
            self.workspace.append_chat_message(
                pdir,
                role="system",
                content="--- NEW_CHAT_SESSION ---",
                extra={"session_reset": True, "doc_key": doc_key or ""},
            )
            marker_written = True

        return {
            "ok": True,
            "doc_key": doc_key or "",
            "marker_written": marker_written,
        }

    def _load_recent_conversation(
        self,
        project_dir: Optional[Path],
        doc_key: Optional[str] = None,
        max_messages: int = 8,
    ) -> List[Dict[str, Any]]:
        """Read last 6–8 chat entries strictly scoped to the active document & after the latest session cut."""
        if project_dir and (project_dir / "chat_history.json").exists():
            # Read a generous tail so we always detect the latest `session_reset` cut marker
            raw_msgs = self.workspace.load_chat_history(project_dir, limit=80)
            scoped: List[Dict[str, Any]] = []
            for m in reversed(raw_msgs):
                extra = m.get("extra") or {}
                if extra.get("session_reset"):
                    # Stop at the session cut marker (matches this doc or global project cut)
                    marker_dk = str(extra.get("doc_key") or "")
                    if not marker_dk or not doc_key or marker_dk == doc_key:
                        break
                    continue
                if m.get("role") not in ("user", "assistant"):
                    continue
                msg_dk = str(extra.get("doc_key") or "")
                if doc_key and msg_dk and msg_dk != doc_key:
                    continue
                scoped.append(
                    {
                        "role": m.get("role", "user"),
                        "content": str(m.get("content", ""))[:260],
                        "layers_touched": extra.get("layer_changes") or [],
                    }
                )
                if len(scoped) >= max_messages:
                    break
            scoped.reverse()
            return scoped

        key = doc_key or "home"
        return list(self._ad_hoc_history_by_doc.get(key, [])[-max_messages:])

    def _append_ad_hoc_memory(
        self,
        doc_key: str,
        role: str,
        content: str,
        layer_changes: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        bucket = self._ad_hoc_history_by_doc.setdefault(doc_key or "home", [])
        bucket.append(
            {
                "role": role,
                "content": str(content)[:260],
                "layers_touched": list(layer_changes or []),
            }
        )
        if len(bucket) > 16:
            self._ad_hoc_history_by_doc[doc_key or "home"] = bucket[-16:]

    def _build_project_summary_lines(
        self, project_dir: Optional[Path], brand: Optional[BrandProfile], app_info: Dict[str, Any]
    ) -> List[str]:
        if project_dir and (project_dir / "project_meta.json").exists():
            meta = self.workspace.load_meta(project_dir)
            lines = [
                f"Managed Project: {meta.name} (id={meta.project_id}, {meta.width}x{meta.height}px)",
                f"Active Brand: {brand.name} ({brand.brand_slug})" if brand else "Active Brand: None",
                f"Snapshots: {[s.get('snapshot_id') for s in meta.snapshots]}",
            ]
            for note in meta.summary_notes[-2:]:
                lines.append(f"Recent: {note}")
            return lines[:5]

        if app_info.get("documents_count", 0) > 0:
            return [
                f"Attached directly to active Photoshop document: {app_info.get('active_document')} ({app_info.get('active_path') or 'unsaved'})",
                f"Open tabs: {[d.get('name') for d in app_info.get('documents', [])]}",
                "Active Brand: None",
            ]
        return [
            "Photoshop 2024 is currently on Home Screen (0 open documents).",
            f"Saved projects on disk: {[p.get('project_id') for p in self.workspace.list_projects()[:6]]}",
            "Active Brand: None",
        ]

    def _record_memory_note(self, project_dir: Optional[Path], note: str) -> None:
        if not project_dir or not (project_dir / "project_meta.json").exists():
            return
        meta = self.workspace.load_meta(project_dir)
        meta.summary_notes.append(note[:180])
        if len(meta.summary_notes) > 12:
            meta.summary_notes = meta.summary_notes[-12:]
        self.workspace.save_meta(project_dir, meta)

    # ------------------------------------------------------------------
    # Item 2 (V4.2.1): System-Wide Anti-Stacking Non-Destructive Guard
    # ------------------------------------------------------------------
    def _deduplicate_adjustment_ops(
        self,
        ops: List[Dict[str, Any]],
        fp_before: Optional[Dict[str, Any]],
        locked_layer_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Convert duplicate global Adjustment Layer creations into in-place `~ SỬA` updates.

        Applies universally across all design genres so repeated adjustments of the same
        Photoshop LayerKind (`Curves`, `Exposure`, `Levels`, `Color Balance`, `Hue/Saturation`,
        `Photo Filter`) never stack on top of each other and crush shadows or blow highlights.
        """
        existing_layers = (fp_before or {}).get("layers", []) if isinstance(fp_before, dict) else []
        if not existing_layers:
            return ops

        # Index existing unclipped global adjustment layers by LayerKind
        # (NOTE: Photoshop automatically attaches a default white Layer Mask to every
        # new Adjustment Layer, so we ONLY skip clipped layers `grouped=True`).
        existing_by_kind: Dict[str, List[Dict[str, Any]]] = {}
        for lyr in existing_layers:
            kind = str(lyr.get("kind") or "")
            if kind in ADJUSTMENT_OP_TO_PS_KIND.values():
                if lyr.get("grouped"):
                    continue
                existing_by_kind.setdefault(kind, []).append(lyr)

        converted: List[Dict[str, Any]] = []
        used_existing_ids: set[int] = set()
        for raw_op in ops:
            op = dict(raw_op)
            kind = str(op.get("op") or "")
            ps_kind = ADJUSTMENT_OP_TO_PS_KIND.get(kind)
            is_global_create = (
                ps_kind is not None
                and not bool(op.get("clipping_mask"))
                and op.get("target_layer_id") is None
                and op.get("target_ref") is None
            )
            if is_global_create and ps_kind in existing_by_kind:
                candidates = existing_by_kind[ps_kind]
                target = None
                if locked_layer_id is not None:
                    for c in candidates:
                        if int(c.get("id", -1)) == int(locked_layer_id):
                            target = c
                            break
                if target is None:
                    for c in candidates:
                        if int(c.get("id", -1)) not in used_existing_ids:
                            target = c
                            break
                if target is not None:
                    tid = int(target["id"])
                    used_existing_ids.add(tid)
                    update_op: Dict[str, Any] = {
                        "op": "update_layer_color_or_adjustment",
                        "layer_id": tid,
                        "adjustment_type": kind,
                    }
                    for copy_key in (
                        "points",
                        "channel",
                        "hue",
                        "saturation",
                        "lightness",
                        "colorize",
                        "shadows",
                        "midtones",
                        "highlights",
                        "exposure",
                        "offset",
                        "gamma_correction",
                        "shadow_in",
                        "gamma",
                        "highlight_in",
                        "hex_color",
                        "density",
                        "opacity",
                        "blend_mode",
                        "visible",
                    ):
                        if copy_key in op and op[copy_key] is not None:
                            update_op[copy_key] = op[copy_key]
                    converted.append(update_op)
                    continue
            converted.append(op)
        return converted

    # ------------------------------------------------------------------
    # Item 4: Universal QC Audit Evidence Vault (Managed Projects + Ad-Hoc)
    # ------------------------------------------------------------------
    def _next_qc_turn_id(self, qc_dir: Path) -> str:
        qc_dir.mkdir(parents=True, exist_ok=True)
        max_num = 0
        for p in qc_dir.glob("turn_*.json"):
            stem = p.stem
            parts = stem.split("_")
            if len(parts) >= 2 and parts[1].isdigit():
                max_num = max(max_num, int(parts[1]))
        return f"{max_num + 1:03d}"

    def _write_qc_audit_bundle(
        self,
        project_dir: Optional[Path],
        before_jpg: Optional[Path],
        after_jpg: Optional[Path],
        payload: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """Persist `turn_XXX_before.jpg`, `turn_XXX_after.jpg`, and `turn_XXX.json`.

        Writes to `projects/<Project>/qc_audit/` for managed projects, OR
        `projects/_adhoc_qc_audit/` for external ad-hoc images opened directly in Photoshop.
        """
        if project_dir and project_dir.exists():
            qc_dir = project_dir / "qc_audit"
            scope = "project"
            rel_prefix = "qc_audit"
        else:
            qc_dir = self.workspace_root / "projects" / "_adhoc_qc_audit"
            scope = "adhoc"
            rel_prefix = "_adhoc_qc_audit"

        turn_id = self._next_qc_turn_id(qc_dir)

        dst_before = qc_dir / f"turn_{turn_id}_before.jpg"
        dst_after = qc_dir / f"turn_{turn_id}_after.jpg"
        dst_json = qc_dir / f"turn_{turn_id}.json"

        before_saved = False
        after_saved = False
        if before_jpg and before_jpg.exists():
            shutil.copy2(before_jpg, dst_before)
            before_saved = True
        if after_jpg and after_jpg.exists():
            shutil.copy2(after_jpg, dst_after)
            after_saved = True
        elif before_saved:
            # For answer/tutorial turns where canvas didn't change, mirror before -> after cleanly
            shutil.copy2(dst_before, dst_after)
            after_saved = True

        record = dict(payload)
        record["turn_id"] = turn_id
        record["scope"] = scope
        record["timestamp"] = datetime.now().isoformat(timespec="seconds")
        record["before_image"] = f"{rel_prefix}/{dst_before.name}" if before_saved else None
        record["after_image"] = f"{rel_prefix}/{dst_after.name}" if after_saved else None

        dst_json.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        return {
            "turn_id": turn_id,
            "scope": scope,
            "dir": str(qc_dir),
            "json_path": str(dst_json),
            "before_jpg": str(dst_before) if before_saved else None,
            "after_jpg": str(dst_after) if after_saved else None,
        }

    # ------------------------------------------------------------------
    # Item 2: Strict Visual Self-QC Loop (Mandatory 2nd Visual Verification + Auto-Rollback)
    # ------------------------------------------------------------------
    def _build_rollback_tutorial_steps(self, qc_data: Dict[str, Any], default_issue: str) -> List[Dict[str, Any]]:
        steps = self._normalize_tutorial_steps(qc_data.get("tutorial_steps"))
        if steps:
            return steps
        issue_txt = str(qc_data.get("issues_vi") or default_issue).strip()
        return self._normalize_tutorial_steps(
            [
                {
                    "step": 1,
                    "title": "Tinh chỉnh thủ công trên Photoshop 2024",
                    "instruction": f"{issue_txt} — Hãy dùng công cụ Photoshop (Remove Tool [J] / Brush trên Layer Mask [B] / Type Tool [T]) để hoàn thiện chính xác vùng này.",
                    "shortcut": "J",
                    "ui_region": "toolbar_left",
                }
            ]
        )

    def _run_visual_self_qc(
        self,
        bridge: PS2024Bridge,
        before_jpg: Optional[Path],
        after_jpg: Optional[Path],
        user_prompt: str,
        locked_layer_context: Optional[Dict[str, Any]],
        ops_executed: List[Dict[str, Any]],
        layer_changes: List[Dict[str, Any]],
        history_name: str,
        fp_before: Dict[str, Any],
        out_dir: Path,
        progress_cb: Optional[ProgressCallback],
        execution_mode: str = "execute",
        tutorial_steps: Optional[List[Dict[str, Any]]] = None,
    ) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]], Dict[str, Any], Optional[Path], Optional[str]]:
        """Compare Before vs After 1024px via AI Brain; NEVER blind-pass retries.

        Guarantees:
        1. If Round 1 returns `PASS` -> returns `"PASS"`.
        2. If Round 1 returns `RETRY` with valid `fix_operations` -> `undo(1)` -> execute refined ops
           -> capture fresh `After #2` -> MUST run Round 2 Visual Verification on `[Before, After #2]`.
        3. Returns `"PASS_AFTER_RETRY"` ONLY IF Round 2 genuinely returns `verdict == "PASS"`.
        4. If Round 2 still FAILS (or Round 1 fails with no auto-fix, or retry errors) ->
           AUTOMATICALLY `bridge.undo(1)` back to clean pre-turn canvas state, return
           `"ROLLED_BACK_FAIL"`, report honest reason, and supply Tutorial Highlight steps!
        """
        if not self.enable_self_qc or not before_jpg or not after_jpg or not after_jpg.exists():
            return "SKIPPED", {}, layer_changes, {}, after_jpg, None

        self._emit_progress(progress_cb, "self_qc", "Đang tự kiểm tra ảnh kết quả (Vòng 1)...")
        if execution_mode == "hybrid":
            step_titles = [str(s.get("instruction") or s.get("title") or "") for s in (tutorial_steps or [])[:5]]
            mode_info = (
                "HYBRID — AI CHỈ làm tự động phần chuẩn bị layer/màu/cấu trúc trong `operations[]`; "
                "phần thao tác thủ công (tô Brush/Mask, Remove/Spot Healing, Liquify, v.v.) giao cho người dùng làm tiếp theo Tutorial Highlight "
                f"({step_titles}). CHỈ chấm chất lượng phần AI đã thực thi tự động, TUYỆT ĐỐI KHÔNG chấm lỗi thiếu phần thủ công dành cho người dùng!"
            )
        else:
            mode_info = "EXECUTE — AI thực thi tự động toàn bộ yêu cầu."

        locked_str = json.dumps(locked_layer_context, ensure_ascii=False) if locked_layer_context else "Không khóa (toàn ảnh)"
        qc_prompt_r1 = SELF_QC_PROMPT_TEMPLATE.format(
            execution_mode_info=mode_info,
            user_prompt=user_prompt,
            locked_info=locked_str,
            ops_json=json.dumps(ops_executed, ensure_ascii=False),
            changes_json=json.dumps(layer_changes, ensure_ascii=False),
        )
        qc_resp = self.brain.generate_visual_qc(before_jpg, after_jpg, qc_prompt_r1)
        if not qc_resp.ok or not isinstance(qc_resp.parsed_json, dict):
            return "WARN", {"error": qc_resp.error or "Self-QC parse failed"}, layer_changes, {}, after_jpg, None

        qc_data = dict(qc_resp.parsed_json)
        verdict = str(qc_data.get("verdict") or "PASS").strip().upper()
        if verdict == "PASS":
            return "PASS", qc_data, layer_changes, {}, after_jpg, None

        # Round 1 rejected (`RETRY` or `FAIL`)
        fix_ops_raw = list(qc_data.get("fix_operations") or [])
        fix_ops = [op for op in fix_ops_raw if isinstance(op, dict) and op.get("op") in SUPPORTED_BATCH_OPS]
        locked_id = int(locked_layer_context["id"]) if isinstance(locked_layer_context, dict) and locked_layer_context.get("id") is not None else None
        fix_ops = self._deduplicate_adjustment_ops(fix_ops, fp_before, locked_layer_id=locked_id)

        if verdict == "FAIL" or not fix_ops:
            # Cannot safely auto-fix -> rollback Pass 1 immediately so no broken canvas remains!
            self._emit_progress(progress_cb, "self_qc_rollback", "Self-QC phát hiện lỗi không thể tự sửa chắc chắn — đang hoàn tác về trạng thái sạch...")
            try:
                bridge.undo(1)
            except Exception as u_exc:
                qc_data["rollback_error"] = str(u_exc)
            qc_data["rolled_back"] = True
            qc_data["needs_manual_followup"] = True
            qc_data["tutorial_steps"] = self._build_rollback_tutorial_steps(
                qc_data,
                "Kết quả tự động chưa đạt chuẩn thị giác nên hệ thống đã hoàn tác về trạng thái sạch ban đầu.",
            )
            return "ROLLED_BACK_FAIL", qc_data, [], {}, before_jpg, None

        # Execute 1 refined retry pass: Undo Pass 1 -> apply refined ops -> export fresh After #2
        self._emit_progress(progress_cb, "self_qc_retry", "Self-QC phát hiện điểm cần tinh chỉnh, đang chạy vòng sửa lại...")
        retry_committed = False
        try:
            bridge.undo(1)
            retry_exec = bridge.execute_batch(f"{history_name} (Refined)", fix_ops)
            retry_committed = True
            fp_refined = bridge.get_layer_tree_fingerprint()
            new_changes = _compute_layer_change_badges(fp_before, fp_refined, fix_ops)
            raw_after2 = out_dir / "_ctx_after_refined_1024.png"
            bridge.export_png(raw_after2, max_dim=1024)
            new_after_jpg = resize_image_for_context_diet(raw_after2, max_dim=1024, out_dir=out_dir)
        except Exception as exc:
            # Note: bridge.undo(1) already reverted Pass 1 before execute_batch failed, so canvas is clean!
            if retry_committed:
                try:
                    bridge.undo(1)
                except Exception:
                    pass
            qc_data["retried"] = True
            qc_data["retry_error"] = str(exc)
            qc_data["rolled_back"] = True
            qc_data["needs_manual_followup"] = True
            qc_data["tutorial_steps"] = self._build_rollback_tutorial_steps(
                qc_data,
                f"Vòng tinh chỉnh gặp lỗi kỹ thuật ({exc}); đã hoàn tác canvas về trạng thái sạch.",
            )
            return "ROLLED_BACK_FAIL", qc_data, [], {}, before_jpg, None

        # MANDATORY Round 2 Visual Verification on `[Before, After #2]` — ZERO BLIND PASS!
        self._emit_progress(progress_cb, "self_qc_verify2", "Đang soi kiểm tra thị giác lần 2 trên ảnh sau tinh chỉnh...")
        qc_prompt_r2 = SELF_QC_PROMPT_TEMPLATE.format(
            execution_mode_info=(
                f"{mode_info} (ĐÂY LÀ VÒNG KIỂM TRA LẦN 2 SAU KHI ĐÃ RETRY — "
                "chỉ trả `PASS` nếu ảnh After mới thực sự sạch lỗi; nếu vẫn còn chồng đè, lỗi chữ, CAF nhân bản rác hoặc méo chủ thể thì BẮT BUỘC trả `FAIL` kèm `tutorial_steps` để hệ thống hoàn tác sạch!)"
            ),
            user_prompt=user_prompt,
            locked_info=locked_str,
            ops_json=json.dumps(fix_ops, ensure_ascii=False),
            changes_json=json.dumps(new_changes, ensure_ascii=False),
        )
        qc2_resp = self.brain.generate_visual_qc(before_jpg, new_after_jpg, qc_prompt_r2)
        qc2_data = dict(qc2_resp.parsed_json) if (qc2_resp.ok and isinstance(qc2_resp.parsed_json, dict)) else {"error": qc2_resp.error or "Round 2 Self-QC failed"}
        qc2_verdict = str(qc2_data.get("verdict") or "FAIL").strip().upper() if (qc2_resp.ok and isinstance(qc2_resp.parsed_json, dict)) else "FAIL"

        qc_data["retried"] = True
        qc_data["fix_operations_count"] = len(fix_ops)
        qc_data["round2_verdict"] = qc2_verdict
        qc_data["round2_detail"] = qc2_data

        if qc2_verdict == "PASS":
            qc_data["round2_verified"] = True
            qc_data["issues_vi"] = str(qc2_data.get("issues_vi") or qc_data.get("issues_vi") or "").strip()
            fix_reply = str(qc_data.get("fix_reply_vi") or "").strip() or None
            return "PASS_AFTER_RETRY", qc_data, new_changes, retry_exec, new_after_jpg, fix_reply

        # Round 2 STILL FAILED -> MANDATORY ROLLBACK via undo(1) so ZERO broken artifact stays on canvas!
        self._emit_progress(progress_cb, "self_qc_rollback", "Kiểm tra lần 2 vẫn chưa đạt — đang hoàn tác về trạng thái sạch ban đầu...")
        try:
            bridge.undo(1)
        except Exception as u_exc:
            qc_data["rollback_error"] = str(u_exc)
        qc_data["round2_verified"] = False
        qc_data["rolled_back"] = True
        qc_data["needs_manual_followup"] = True
        merged_issue = str(qc2_data.get("issues_vi") or qc_data.get("issues_vi") or "Ảnh sau tinh chỉnh vẫn còn lỗi thị giác.").strip()
        qc_data["issues_vi"] = merged_issue
        qc_data["tutorial_steps"] = self._build_rollback_tutorial_steps(
            qc2_data if qc2_data.get("tutorial_steps") else qc_data,
            merged_issue,
        )
        return "ROLLED_BACK_FAIL", qc_data, [], {}, before_jpg, None

    # ------------------------------------------------------------------
    # Main Real-AI Turn Execution
    # ------------------------------------------------------------------
    def handle_prompt(
        self,
        bridge: PS2024Bridge,
        project_dir: Optional[Path | str],
        prompt: str,
        attachments: Optional[Sequence[Path | str]] = None,
        progress_cb: Optional[ProgressCallback] = None,
        locked_layer_id: Optional[int] = None,
        force_multistage: bool = False,
    ) -> PlannerTurnResult:
        """Process a natural-language user prompt (auto-routes large briefs to MultiStageOrchestrator)."""
        t0 = time.time()
        pdir = Path(project_dir) if project_dir else None
        att_paths = [Path(a) for a in (attachments or []) if Path(a).exists()]

        # 0. Pre-scan READ-ONLY asset folders mentioned in prompt & check Dynamic Multi-Stage trigger
        folder_scan = self.folder_scanner.scan_prompt(prompt)
        if locked_layer_id is None and (
            force_multistage or self.orchestrator.should_use_multistage(prompt, folder_scan, att_paths)
        ):
            return self.orchestrator.run(
                bridge=bridge,
                project_dir=pdir,
                prompt=prompt,
                att_paths=att_paths,
                folder_scan=folder_scan,
                progress_cb=progress_cb,
                t0=t0,
            )

        # 1. Scan live Photoshop 2024 state & Human Edit Diff
        self._emit_progress(progress_cb, "sync", "Đang đọc trạng thái & chụp ảnh canvas Photoshop 2024...")
        app_info = bridge.get_app_info()
        has_doc = int(app_info.get("documents_count", 0)) > 0

        if pdir is None and has_doc and app_info.get("active_path"):
            pdir = self.workspace.find_project_for_document_path(app_info["active_path"])
        elif pdir is not None and has_doc and app_info.get("active_path"):
            # If user switched Photoshop tab to an external file NOT belonging to `pdir`,
            # automatically detach `pdir` for this turn so old Project context never leaks!
            matched_pdir = self.workspace.find_project_for_document_path(app_info["active_path"])
            if matched_pdir is None:
                pdir = None
            elif matched_pdir.resolve() != pdir.resolve():
                pdir = matched_pdir

        doc_key = self.resolve_doc_session_key(pdir, app_info)

        fp_before = bridge.get_layer_tree_fingerprint() if has_doc else {"has_document": False, "layers": []}
        watcher = PSStateWatcher(pdir) if (pdir and (pdir / "project_meta.json").exists()) else None
        human_diff: Optional[HumanEditDiff] = None
        if watcher and has_doc:
            human_diff = watcher.scan_human_edits(bridge, update_baseline=True)
        elif has_doc and doc_key in self._ad_hoc_baselines_by_doc:
            human_diff = PSStateWatcher.compute_diff(self._ad_hoc_baselines_by_doc[doc_key], fp_before)
            self._ad_hoc_baselines_by_doc[doc_key] = fp_before
        elif has_doc:
            self._ad_hoc_baselines_by_doc[doc_key] = fp_before

        diff_summary = human_diff.summary_vi if (human_diff and human_diff.has_changes) else None
        active_brand = self.brand_mgr.get_project_active_brand(pdir) if (pdir and (pdir / "project_meta.json").exists()) else None

        # Resolve locked_layer_context if Active-Layer Lock is enabled
        locked_layer_ctx: Optional[Dict[str, Any]] = None
        if locked_layer_id is not None and has_doc:
            for lyr in fp_before.get("layers", []):
                if int(lyr.get("id", -1)) == int(locked_layer_id):
                    locked_layer_ctx = {
                        "id": lyr["id"],
                        "name": lyr.get("name"),
                        "kind": lyr.get("kind"),
                        "parent": lyr.get("parent_name"),
                        "visible": lyr.get("visible"),
                        "opacity": lyr.get("opacity"),
                        "blend_mode": lyr.get("blend_mode"),
                        "is_smart_object": lyr.get("is_smart_object"),
                    }
                    break

        # Load recent 6–8 conversation turns scoped strictly to THIS document & active session
        recent_history = self._load_recent_conversation(pdir, doc_key=doc_key, max_messages=8)
        history_turns_sent = len(recent_history)

        if pdir and (pdir / "project_meta.json").exists():
            self.workspace.append_chat_message(
                pdir,
                role="user",
                content=prompt,
                attachments=[str(p) for p in att_paths],
                extra={"human_diff": diff_summary, "locked_layer_id": locked_layer_id, "doc_key": doc_key},
            )
        else:
            self._append_ad_hoc_memory(doc_key, "user", prompt)

        # 2. Export real 1024px BEFORE canvas preview for Multimodal AI & QC Audit
        ctx_dir = (pdir / "autosave") if (pdir and pdir.exists()) else self._tmp_ctx_dir
        ctx_dir.mkdir(parents=True, exist_ok=True)
        canvas_preview: Optional[Path] = None
        if has_doc:
            try:
                raw_prev = ctx_dir / "_ctx_before_1024.png"
                bridge.export_png(raw_prev, max_dim=1024)
                canvas_preview = resize_image_for_context_diet(raw_prev, max_dim=1024, out_dir=ctx_dir)
            except Exception:
                canvas_preview = None

        # 3. Context-Diet Knowledge Routing (2–3 relevant skills) + READ-ONLY Reference Folder Scan
        skill_bundle = self.knowledge.select_skills(
            prompt=prompt,
            intent="design",
            has_human_diff=bool(human_diff and human_diff.has_changes),
            attachment_count=len(att_paths),
            max_skills=3,
        )
        ref_assets_ctx = AssetFolderScanner.format_prompt_context(folder_scan)

        packet = ContextDietPacket(
            prompt=prompt,
            canvas_preview_path=canvas_preview,
            attachment_paths=att_paths,
            layer_tree_slim=compact_layer_tree(fp_before),
            human_edit_diff=human_diff.to_ai_context_dict() if human_diff else None,
            brand_context=self.brand_mgr.format_brand_prompt_context(active_brand),
            project_summary_lines=self._build_project_summary_lines(pdir, active_brand, app_info),
            conversation_history=recent_history,
            locked_layer_context=locked_layer_ctx,
            reference_assets_context=ref_assets_ctx,
            skills_context=skill_bundle["context_text"],
            system_instruction=V42_SYSTEM_PROMPT,
        )

        # 4. Call REAL AI Brain (Pass 1). ZERO ROBOT FALLBACK!
        self._emit_progress(progress_cb, "thinking", "AI đang phân tích ảnh thật & lập kế hoạch...")
        resp = self.brain.generate(packet)

        if not resp.ok or not isinstance(resp.parsed_json, dict):
            err_detail = resp.error or "AI trả về định dạng không phải JSON hợp lệ."
            err_msg = f"Không thể nhận kế hoạch từ AI Brain ({resp.provider}): {err_detail}\nPhotoshop 2024 **chưa bị thay đổi**."
            if pdir and (pdir / "project_meta.json").exists():
                self.workspace.append_chat_message(pdir, role="assistant", content=err_msg, extra={"error": err_detail})
            return PlannerTurnResult(
                ok=False,
                mode="error",
                reply_vi=err_msg,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=resp.provider,
                human_diff_summary=diff_summary,
                selected_skills=skill_bundle["selected_skill_ids"],
                history_turns_sent=history_turns_sent,
                locked_layer_id=locked_layer_id,
                locked_layer_name=locked_layer_ctx["name"] if locked_layer_ctx else None,
                elapsed_sec=round(time.time() - t0, 2),
                error=err_detail,
            )

        plan = resp.parsed_json
        mode = str(plan.get("mode") or "answer").strip().lower()
        if mode not in ("execute", "hybrid", "tutorial", "project_action", "answer"):
            mode = "execute" if plan.get("operations") else "answer"

        thinking_vi = str(plan.get("thinking_vi") or "").strip()
        reply_vi = str(plan.get("reply_vi") or "").strip()
        tutorial_steps = self._normalize_tutorial_steps(plan.get("tutorial_steps"))

        # --- MODE: ANSWER ---
        if mode == "answer":
            if not reply_vi:
                reply_vi = thinking_vi or "Đã phân tích xong ảnh hiện tại."
            elapsed = round(time.time() - t0, 2)
            qc_bundle = self._write_qc_audit_bundle(
                pdir,
                canvas_preview,
                canvas_preview,
                {
                    "user_prompt": prompt,
                    "locked_layer_id": locked_layer_id,
                    "locked_layer_name": locked_layer_ctx["name"] if locked_layer_ctx else None,
                    "history_turns_sent": history_turns_sent,
                    "mode": "answer",
                    "provider_used": resp.provider,
                    "thinking_vi": thinking_vi,
                    "operations": [],
                    "layer_changes": [],
                    "self_qc_verdict": "SKIPPED",
                    "elapsed_sec": elapsed,
                },
            )
            if pdir and (pdir / "project_meta.json").exists():
                self.workspace.append_chat_message(pdir, role="assistant", content=reply_vi, extra={"mode": "answer", "thinking_vi": thinking_vi, "doc_key": doc_key})
            else:
                self._append_ad_hoc_memory(doc_key, "assistant", reply_vi)
            self._emit_progress(progress_cb, "done", "Hoàn tất.")
            return PlannerTurnResult(
                ok=True,
                mode="answer",
                reply_vi=reply_vi,
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=resp.provider,
                human_diff_summary=diff_summary,
                selected_skills=skill_bundle["selected_skill_ids"],
                plan_json=plan,
                self_qc_verdict="SKIPPED",
                qc_audit=qc_bundle,
                history_turns_sent=history_turns_sent,
                locked_layer_id=locked_layer_id,
                locked_layer_name=locked_layer_ctx["name"] if locked_layer_ctx else None,
                elapsed_sec=elapsed,
            )

        # --- MODE: TUTORIAL ---
        if mode == "tutorial":
            if not reply_vi:
                reply_vi = f"Đã bật hướng dẫn **{len(tutorial_steps)} bước** kèm khung Highlight xuyên chuột trên Photoshop 2024."
            elapsed = round(time.time() - t0, 2)
            qc_bundle = self._write_qc_audit_bundle(
                pdir,
                canvas_preview,
                canvas_preview,
                {
                    "user_prompt": prompt,
                    "locked_layer_id": locked_layer_id,
                    "locked_layer_name": locked_layer_ctx["name"] if locked_layer_ctx else None,
                    "history_turns_sent": history_turns_sent,
                    "mode": "tutorial",
                    "provider_used": resp.provider,
                    "thinking_vi": thinking_vi,
                    "operations": [],
                    "layer_changes": [],
                    "self_qc_verdict": "SKIPPED",
                    "elapsed_sec": elapsed,
                },
            )
            if pdir and (pdir / "project_meta.json").exists():
                self.workspace.append_chat_message(pdir, role="assistant", content=reply_vi, extra={"mode": "tutorial", "doc_key": doc_key})
            else:
                self._append_ad_hoc_memory(doc_key, "assistant", reply_vi)
            self._emit_progress(progress_cb, "done", "Đã bật hướng dẫn Highlight.")
            return PlannerTurnResult(
                ok=True,
                mode="tutorial",
                reply_vi=reply_vi,
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=resp.provider,
                human_diff_summary=diff_summary,
                selected_skills=skill_bundle["selected_skill_ids"],
                tutorial_steps=tutorial_steps,
                plan_json=plan,
                self_qc_verdict="SKIPPED",
                qc_audit=qc_bundle,
                history_turns_sent=history_turns_sent,
                locked_layer_id=locked_layer_id,
                locked_layer_name=locked_layer_ctx["name"] if locked_layer_ctx else None,
                elapsed_sec=elapsed,
            )

        # --- MODE: PROJECT_ACTION ---
        if mode == "project_action":
            return self._execute_project_action(
                bridge=bridge,
                pdir=pdir,
                user_prompt=prompt,
                plan=plan,
                thinking_vi=thinking_vi,
                reply_vi=reply_vi,
                att_paths=att_paths,
                active_brand=active_brand,
                provider=resp.provider,
                diff_summary=diff_summary,
                selected_skills=skill_bundle["selected_skill_ids"],
                progress_cb=progress_cb,
                history_turns_sent=history_turns_sent,
                t0=t0,
            )

        # --- MODE: EXECUTE / HYBRID ---
        raw_ops = list(plan.get("operations") or [])
        valid_ops = [op for op in raw_ops if isinstance(op, dict) and op.get("op") in SUPPORTED_BATCH_OPS]
        valid_ops = self._deduplicate_adjustment_ops(valid_ops, fp_before, locked_layer_id=locked_layer_id)
        # Ensure `export_deliverables` ALWAYS targets the active project inside `projects/` (never external folders!)
        for op in valid_ops:
            if op.get("op") == "export_deliverables":
                op["project_dir"] = str(pdir) if pdir else None

        if not valid_ops and mode == "execute":
            if pdir and (pdir / "project_meta.json").exists():
                self.workspace.append_chat_message(pdir, role="assistant", content=reply_vi or thinking_vi, extra={"doc_key": doc_key})
            else:
                self._append_ad_hoc_memory(doc_key, "assistant", reply_vi or thinking_vi)
            return PlannerTurnResult(
                ok=True,
                mode="answer",
                reply_vi=reply_vi or thinking_vi or "AI không cần thêm thao tác nào trên Photoshop.",
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=resp.provider,
                human_diff_summary=diff_summary,
                selected_skills=skill_bundle["selected_skill_ids"],
                plan_json=plan,
                history_turns_sent=history_turns_sent,
                elapsed_sec=round(time.time() - t0, 2),
            )

        if not has_doc and att_paths:
            self._emit_progress(progress_cb, "executing", f"Đang mở ảnh {att_paths[0].name} vào Photoshop 2024...")
            bridge.open_document(att_paths[0])
            has_doc = True
            fp_before = bridge.get_layer_tree_fingerprint()
            try:
                raw_prev = ctx_dir / "_ctx_before_1024.png"
                bridge.export_png(raw_prev, max_dim=1024)
                canvas_preview = resize_image_for_context_diet(raw_prev, max_dim=1024, out_dir=ctx_dir)
            except Exception:
                pass

        if not has_doc:
            return PlannerTurnResult(
                ok=False,
                mode="error",
                reply_vi="Photoshop 2024 hiện chưa mở ảnh hoặc Project nào. Hãy mở ảnh, dán ảnh (`Ctrl+V`) hoặc yêu cầu tạo Project mới trước.",
                thinking_vi=thinking_vi,
                provider_used=resp.provider,
                history_turns_sent=history_turns_sent,
                elapsed_sec=round(time.time() - t0, 2),
                error="No active document in Photoshop 2024",
            )

        snap_id: Optional[str] = None
        if pdir and (pdir / "project_meta.json").exists():
            try:
                snap = self.workspace.create_snapshot(pdir, bridge, label="pre_ai", save_psd=True)
                snap_id = snap.snapshot_id
            except Exception:
                snap_id = None

        exec_res: Dict[str, Any] = {}
        hist_name = str(plan.get("history_name") or f"AI: {prompt[:38]}")
        if valid_ops:
            has_remove = any(op.get("op") in ("remove_regions", "inpaint_regions") for op in valid_ops)
            has_subject = any(op.get("op") in ("select_subject_mask", "remove_background") for op in valid_ops)
            if has_remove:
                self._emit_progress(
                    progress_cb,
                    "executing",
                    "Đang chạy Content-Aware Fill (Native Photoshop 2024) xóa vật thể Non-Destructive...",
                )
            elif has_subject:
                self._emit_progress(
                    progress_cb,
                    "executing",
                    "Đang chạy Select Subject + Layer Mask (Native Photoshop 2024)...",
                )
            else:
                self._emit_progress(
                    progress_cb,
                    "executing",
                    f"Đang thực thi {len(valid_ops)} thao tác Non-Destructive trên Photoshop 2024...",
                )
            exec_ops = list(valid_ops)
            if any(op.get("op") in ("add_text", "update_text") for op in exec_ops) and not any(
                op.get("op") == "enforce_text_line_spacing" for op in exec_ops
            ):
                exec_ops.append({"op": "enforce_text_line_spacing", "min_gap_ratio": 0.18, "min_gap_px": 8.0})
            exec_res = bridge.execute_batch(hist_name, exec_ops)

        fp_after = bridge.get_layer_tree_fingerprint()
        layer_changes = _compute_layer_change_badges(fp_before, fp_after, valid_ops)

        # Export AFTER 1024px preview for Visual Self-QC & QC Audit
        after_jpg: Optional[Path] = None
        try:
            raw_after = ctx_dir / "_ctx_after_1024.png"
            bridge.export_png(raw_after, max_dim=1024)
            after_jpg = resize_image_for_context_diet(raw_after, max_dim=1024, out_dir=ctx_dir)
        except Exception:
            after_jpg = None

        # Pass 2: Visual Self-QC Loop (Before vs After 1024px; max 1 silent retry)
        self_qc_verdict = "SKIPPED"
        self_qc_detail: Dict[str, Any] = {}
        if valid_ops:
            self_qc_verdict, self_qc_detail, layer_changes, retry_exec, after_jpg, fix_reply = self._run_visual_self_qc(
                bridge=bridge,
                before_jpg=canvas_preview,
                after_jpg=after_jpg,
                user_prompt=prompt,
                locked_layer_context=locked_layer_ctx,
                ops_executed=valid_ops,
                layer_changes=layer_changes,
                history_name=hist_name,
                fp_before=fp_before,
                out_dir=ctx_dir,
                progress_cb=progress_cb,
                execution_mode=mode,
                tutorial_steps=tutorial_steps,
            )
            if retry_exec:
                exec_res = retry_exec
                fp_after = bridge.get_layer_tree_fingerprint()
            if fix_reply:
                reply_vi = fix_reply
            if self_qc_verdict == "ROLLED_BACK_FAIL":
                fp_after = bridge.get_layer_tree_fingerprint()
                issues_txt = str((self_qc_detail or {}).get("issues_vi") or "Kết quả sau kiểm tra thị giác chưa đạt chuẩn.").strip()
                reply_vi = (
                    f"**Self-QC đã hoàn tác tự động về trạng thái sạch ban đầu** vì kết quả chưa đạt chuẩn thị giác:\n"
                    f"- **Lý do:** {issues_txt}\n"
                    f"- **Hành động:** Canvas Photoshop 2024 đã được khôi phục nguyên trạng (`Ctrl+Z`). "
                    f"Đã bật **Tutorial Highlight** để bạn chủ động can thiệp tay chính xác hơn."
                )
                extra_steps = self._normalize_tutorial_steps((self_qc_detail or {}).get("tutorial_steps"))
                if extra_steps:
                    tutorial_steps = extra_steps
                    mode = "tutorial"
            elif self_qc_verdict == "WARN" and isinstance(self_qc_detail, dict) and self_qc_detail.get("needs_manual_followup"):
                issues_txt = str(self_qc_detail.get("issues_vi") or "").strip()
                if issues_txt:
                    reply_vi = (reply_vi + f"\n\n**Lưu ý Self-QC:** {issues_txt}").strip()
                extra_steps = self._normalize_tutorial_steps(self_qc_detail.get("tutorial_steps"))
                if extra_steps and not tutorial_steps:
                    tutorial_steps = extra_steps
                    mode = "hybrid"

        if watcher:
            watcher.record_ai_checkpoint(bridge, label=f"ai_{mode}", snapshot=fp_after)
            try:
                self.workspace.save_autosave(pdir, bridge)
            except Exception:
                pass
            self._record_memory_note(pdir, f"[{mode}] {prompt[:90]}")
        else:
            self._ad_hoc_baselines_by_doc[doc_key] = fp_after

        if not reply_vi:
            reply_vi = f"Đã hoàn tất **{len(valid_ops)} thao tác** Non-Destructive trên Photoshop 2024 (1 bước `Ctrl+Z`)."

        elapsed = round(time.time() - t0, 2)
        qc_bundle = self._write_qc_audit_bundle(
            pdir,
            canvas_preview,
            after_jpg,
            {
                "document_name": app_info.get("active_document") or "",
                "user_prompt": prompt,
                "locked_layer_id": locked_layer_id,
                "locked_layer_name": locked_layer_ctx["name"] if locked_layer_ctx else None,
                "history_turns_sent": history_turns_sent,
                "mode": mode,
                "provider_used": resp.provider,
                "thinking_vi": thinking_vi,
                "operations": valid_ops,
                "layer_changes": layer_changes,
                "self_qc_verdict": self_qc_verdict,
                "self_qc_detail": self_qc_detail,
                "elapsed_sec": elapsed,
            },
        )

        if pdir and (pdir / "project_meta.json").exists():
            self.workspace.append_chat_message(
                pdir,
                role="assistant",
                content=reply_vi,
                extra={
                    "mode": mode,
                    "thinking_vi": thinking_vi,
                    "layer_changes": layer_changes,
                    "self_qc_verdict": self_qc_verdict,
                    "qc_turn_id": qc_bundle["turn_id"] if qc_bundle else None,
                    "doc_key": doc_key,
                },
            )
        else:
            self._append_ad_hoc_memory(doc_key, "assistant", reply_vi, layer_changes=layer_changes)

        self._emit_progress(progress_cb, "done", "Hoàn tất.")
        return PlannerTurnResult(
            ok=True,
            mode=mode,
            reply_vi=reply_vi,
            thinking_vi=thinking_vi,
            active_brand=active_brand.brand_slug if active_brand else None,
            provider_used=resp.provider,
            human_diff_summary=diff_summary,
            selected_skills=skill_bundle["selected_skill_ids"],
            snapshot_id=snap_id,
            layer_changes=layer_changes,
            tutorial_steps=tutorial_steps if mode in ("hybrid", "tutorial") else [],
            plan_json=plan,
            execution_result=exec_res,
            self_qc_verdict=self_qc_verdict,
            self_qc_detail=self_qc_detail,
            qc_audit=qc_bundle,
            history_turns_sent=history_turns_sent,
            locked_layer_id=locked_layer_id,
            locked_layer_name=locked_layer_ctx["name"] if locked_layer_ctx else None,
            elapsed_sec=elapsed,
        )

    # ------------------------------------------------------------------
    # Project & Session Action Executor (100% Chat-Driven + Auto-Chain)
    # ------------------------------------------------------------------
    def _execute_project_action(
        self,
        bridge: PS2024Bridge,
        pdir: Optional[Path],
        user_prompt: str,
        plan: Dict[str, Any],
        thinking_vi: str,
        reply_vi: str,
        att_paths: List[Path],
        active_brand: Optional[BrandProfile],
        provider: str,
        diff_summary: Optional[str],
        selected_skills: List[str],
        progress_cb: Optional[ProgressCallback],
        history_turns_sent: int = 0,
        t0: float = 0.0,
    ) -> PlannerTurnResult:
        pa = plan.get("project_action") or {}
        action = str(pa.get("action") or "").strip().lower()
        params = pa.get("params") or {}
        self._emit_progress(progress_cb, "executing", f"Đang thực hiện thao tác Project: {action}...")

        if action == "create_project":
            name = str(params.get("name") or "New_Design")
            preset = params.get("preset")
            w = params.get("width")
            h = params.get("height")
            res_dpi = params.get("resolution")
            new_dir, meta = self.workspace.create_project(
                name=name,
                preset=preset if (not w or not h) else None,
                width=int(w) if w else None,
                height=int(h) if h else None,
                resolution=float(res_dpi) if res_dpi else None,
                bridge=bridge,
                active_brand=None,  # Brand Iron Rule: ALWAYS None by default!
                init_standard_groups=True,
            )
            ingested_paths: List[Path] = []
            for ap in att_paths:
                try:
                    ingested_paths.append(self.workspace.ingest_input_file(new_dir, ap))
                except Exception:
                    pass

            # Only bind a brand if user explicitly named an existing brand in prompt/params
            req_brand_name = str(params.get("brand") or params.get("active_brand") or "").strip()
            bound_brand: Optional[BrandProfile] = None
            if req_brand_name:
                found = self.brand_mgr.get_brand(req_brand_name) or self.brand_mgr.find_brand_in_prompt(req_brand_name)
                if found:
                    self.brand_mgr.bind_brand_to_project(new_dir, found.brand_slug)
                    bound_brand = found
            else:
                mentioned = self.brand_mgr.find_brand_in_prompt(user_prompt)
                if mentioned:
                    self.brand_mgr.bind_brand_to_project(new_dir, mentioned.brand_slug)
                    bound_brand = mentioned

            PSStateWatcher(new_dir).record_ai_checkpoint(bridge, label="chat_create_project")
            created_event = {"action": "created", "project_dir": str(new_dir), "meta": meta.to_dict()}

            low_prompt = user_prompt.lower()
            has_design_intent = bool(ingested_paths) and any(
                k in low_prompt
                for k in ("thiết kế", "thiet ke", "design", "retouch", "chỉnh", "chinh", "làm lại", "lam lai", "ghép", "ghep", "đổi", "doi", "poster", "banner")
            )
            if has_design_intent:
                self._emit_progress(progress_cb, "executing", f"Đã tạo Project '{meta.name}'. Đang đưa ảnh vào Photoshop & thiết kế tiếp...")
                place_ops: List[Dict[str, Any]] = []
                for idx_img, img_p in enumerate(ingested_paths):
                    place_ops.append(
                        {
                            "op": "place_smart_object",
                            "file_path": str(img_p),
                            "name": f"Input_Image_{idx_img + 1}",
                            "group_name": STANDARD_GROUPS[2],
                            "x": 0,
                            "y": 0,
                            "width": int(meta.width * 0.85),
                        }
                    )
                if place_ops:
                    bridge.execute_batch("AI: Đưa ảnh nguồn vào Project", place_ops)
                    PSStateWatcher(new_dir).record_ai_checkpoint(bridge, label="placed_initial_inputs")

                chained_prompt = (
                    f"[Project '{meta.name}' đã được tạo xong và ảnh nguồn đã đặt sẵn lên Canvas — "
                    f"KHÔNG tạo project mới nữa, hãy dùng mode='execute' hoặc 'hybrid' để thực thi trực tiếp yêu cầu thiết kế sau]: {user_prompt}"
                )
                chained_res = self.handle_prompt(
                    bridge=bridge,
                    project_dir=new_dir,
                    prompt=chained_prompt,
                    attachments=[],
                    progress_cb=progress_cb,
                )
                chained_res.project_event = created_event
                return chained_res

            msg = reply_vi or f"Đã tạo xong Project **{meta.name}** (`{meta.width}×{meta.height}px`) và mở `{meta.psd_file}` trên Photoshop 2024."
            self.workspace.append_chat_message(new_dir, role="assistant", content=msg)
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                active_brand=bound_brand.brand_slug if bound_brand else None,
                provider_used=provider,
                human_diff_summary=diff_summary,
                selected_skills=selected_skills,
                project_event=created_event,
                plan_json=plan,
                history_turns_sent=history_turns_sent,
                elapsed_sec=round(time.time() - t0, 2) if t0 else 0.0,
            )

        if action == "open_project":
            query = str(params.get("project_dir") or params.get("name") or "").lower()
            chosen: Optional[str] = None
            for p in self.workspace.list_projects():
                if query and (query in p["project_id"].lower() or query in p["name"].lower() or query == p["project_dir"].lower()):
                    chosen = p["project_dir"]
                    break
            if not chosen:
                return PlannerTurnResult(
                    ok=False,
                    mode="error",
                    reply_vi=f"Không tìm thấy Project khớp với `{query}` trong thư mục `projects/`.",
                    thinking_vi=thinking_vi,
                    provider_used=provider,
                    error="Project not found",
                )
            opened_dir, meta = self.workspace.open_project(chosen, bridge=bridge)
            PSStateWatcher(opened_dir).record_ai_checkpoint(bridge, label="chat_open_project")
            msg = reply_vi or f"Đã mở Project **{meta.name}** (`{meta.psd_file}`) trên Photoshop 2024."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                active_brand=meta.active_brand,
                provider_used=provider,
                project_event={"action": "opened", "project_dir": str(opened_dir), "meta": meta.to_dict()},
                plan_json=plan,
            )

        if action == "delete_project":
            target_dir = pdir
            query = str(params.get("project_dir") or params.get("name") or "").lower()
            if query:
                for p in self.workspace.list_projects():
                    if query in p["project_id"].lower() or query in p["name"].lower():
                        target_dir = Path(p["project_dir"])
                        break
            if not target_dir or not target_dir.exists():
                return PlannerTurnResult(
                    ok=False,
                    mode="error",
                    reply_vi="Không có Project nào đang mở hoặc khớp tên để xóa.",
                    thinking_vi=thinking_vi,
                    provider_used=provider,
                    error="No target project to delete",
                )
            del_res = self.workspace.delete_project(target_dir, bridge=bridge)
            msg = reply_vi or f"Đã đóng tab và xóa sạch Project `{del_res['project_id']}` khỏi `projects/`."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                active_brand=None,
                provider_used=provider,
                project_event={"action": "deleted", "project_id": del_res["project_id"]},
                plan_json=plan,
            )

        if action == "close_document":
            close_all = bool(params.get("all", False))
            res = bridge.close_all_documents(save_changes=False) if close_all else bridge.close_document(save_changes=False)
            msg = reply_vi or "Đã đóng tài liệu hiện tại trên Photoshop 2024."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                provider_used=provider,
                project_event={"action": "closed_document", "result": res},
                plan_json=plan,
            )

        if action == "switch_document":
            target = params.get("name") if params.get("name") is not None else params.get("index", 0)
            res = bridge.switch_document(target)
            msg = reply_vi or f"Đã chuyển sang tab **{res['name']}** trên Photoshop 2024."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                provider_used=provider,
                project_event={"action": "switched_document", "document": res},
                plan_json=plan,
            )

        if action == "restore_snapshot":
            if not pdir:
                return PlannerTurnResult(ok=False, mode="error", reply_vi="Chưa có Project quản lý Snapshot để khôi phục.", provider_used=provider)
            sid = str(params.get("snapshot_id") or "v00")
            restored = self.workspace.restore_snapshot(pdir, bridge, sid)
            PSStateWatcher(pdir).record_ai_checkpoint(bridge, label=f"restore_{sid}")
            msg = reply_vi or f"Đã khôi phục mốc Snapshot **{sid}** về `{restored.name}`."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=provider,
                plan_json=plan,
            )

        if action == "export_final":
            fmt = str(params.get("fmt") or "png")
            if pdir:
                out = self.workspace.export_final(pdir, bridge, fmt=fmt)
            else:
                out = self.workspace_root / "projects" / f"export_final.{fmt}"
                bridge.export_jpg(out) if fmt.lower() in ("jpg", "jpeg") else bridge.export_png(out)
            msg = reply_vi or f"Đã xuất thành phẩm: `{out.name}`."
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=msg,
                thinking_vi=thinking_vi,
                provider_used=provider,
                execution_result={"exported_path": str(out)},
                plan_json=plan,
            )

        if action == "before_after":
            curr_png = (pdir / "autosave" / "_compare_current.png") if pdir else (self._tmp_ctx_dir / "_compare_current.png")
            bridge.export_png(curr_png)
            before_png = ""
            before_label = "v00"
            if pdir and (pdir / "project_meta.json").exists():
                snaps = self.workspace.load_meta(pdir).snapshots
                wanted = str(params.get("snapshot_id") or "")
                chosen_snap = next((s for s in snaps if s.get("snapshot_id") == wanted), None) if wanted else (snaps[0] if snaps else None)
                if chosen_snap:
                    before_png = str(pdir / chosen_snap["png_file"])
                    before_label = chosen_snap["snapshot_id"]
            pair = {"before_png": before_png, "before_label": before_label, "after_png": str(curr_png), "after_label": "Hiện tại"}
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=reply_vi or f"Đã bật khung so sánh **Trước ({before_label}) / Sau (Hiện tại)**.",
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=provider,
                before_after_pair=pair,
                plan_json=plan,
            )

        if action == "undo":
            steps = int(params.get("steps", 1))
            res = bridge.undo(steps)
            if pdir and (pdir / "project_meta.json").exists():
                PSStateWatcher(pdir).record_ai_checkpoint(bridge, label="chat_undo")
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=reply_vi or f"Đã hoàn tác **{steps} bước** về `{res.get('active_history_name')}`.",
                thinking_vi=thinking_vi,
                provider_used=provider,
                execution_result=res,
                plan_json=plan,
            )

        if action == "brand_register":
            bname = str(params.get("brand_name") or params.get("name") or "Custom Brand")
            g_img = att_paths[0] if att_paths else None
            prof = self.brand_mgr.register_brand_from_guideline(
                name=bname,
                guideline_image_path=g_img,
                color_palette=params.get("color_palette"),
                font_family=str(params.get("font_family") or ""),
            )
            if pdir and (pdir / "project_meta.json").exists():
                self.brand_mgr.bind_brand_to_project(pdir, prof.brand_slug)
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=reply_vi or f"Đã lưu Brand Guideline **{prof.name}** vào `brands/{prof.brand_slug}/` và gắn cho Project hiện tại.",
                thinking_vi=thinking_vi,
                active_brand=prof.brand_slug,
                provider_used=provider,
                plan_json=plan,
            )

        if action == "brand_bind":
            slug = str(params.get("brand_slug") or params.get("name") or "")
            prof = self.brand_mgr.get_brand(slug) or self.brand_mgr.find_brand_in_prompt(slug)
            if not prof:
                return PlannerTurnResult(ok=False, mode="error", reply_vi=f"Không tìm thấy Brand `{slug}` trong `brands/`.", provider_used=provider)
            if pdir and (pdir / "project_meta.json").exists():
                self.brand_mgr.bind_brand_to_project(pdir, prof.brand_slug)
            return PlannerTurnResult(
                ok=True,
                mode="project_action",
                reply_vi=reply_vi or f"Đã gắn Brand **{prof.name}** (`{prof.brand_slug}`) cho Project hiện tại.",
                thinking_vi=thinking_vi,
                active_brand=prof.brand_slug,
                provider_used=provider,
                plan_json=plan,
            )

        if action == "compose_attachments" and att_paths:
            if not pdir:
                pdir, _ = self.workspace.create_project(name=str(params.get("name") or "Composite_Design"), bridge=bridge, init_standard_groups=True)
            specs = [AssetSpec(path=p) for p in att_paths]
            comp = self.compositor.compose_multi_assets(
                bridge=bridge,
                project_dir=pdir,
                asset_specs=specs,
                headline=params.get("headline"),
                subheadline=params.get("subheadline"),
                cta_text=params.get("cta_text"),
                brand=active_brand,
            )
            PSStateWatcher(pdir).record_ai_checkpoint(bridge, label="chat_compose")
            return PlannerTurnResult(
                ok=comp.ok,
                mode="execute",
                reply_vi=reply_vi or f"Đã ghép **{len(specs)} ảnh** vào 6 tầng Layer chuẩn trên Photoshop 2024.",
                thinking_vi=thinking_vi,
                active_brand=active_brand.brand_slug if active_brand else None,
                provider_used=provider,
                execution_result={"steps_count": comp.steps_count, "placed_subjects": comp.placed_subjects},
                plan_json=plan,
            )

        return PlannerTurnResult(
            ok=False,
            mode="error",
            reply_vi=f"Hành động Project chưa hỗ trợ: `{action}`.",
            thinking_vi=thinking_vi,
            provider_used=provider,
            error=f"Unsupported project_action: {action}",
        )
