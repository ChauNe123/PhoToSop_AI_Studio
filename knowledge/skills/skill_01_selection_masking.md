# Skill 01: Selection, Masking & Halo Removal (Tách nền & Layer Mask không phá hủy)

- **Phạm vi áp dụng**: Tách nền sản phẩm/chủ thể, xử lý biên tóc/lông thú, khử viền màu nền cũ (Color Fringing / Halo), quản lý Layer Mask không phá hủy (`non-destructive`) trong `AI_Design_Studio_V2` (100% CPU/RAM).
- **Bài học nguồn**: `Bài 11 Layer Mask`, `Bài 16.1–16.3 Selection`, `Bài 24.1–24.3 Pen Tool`, `Bài 43 Mask Nâng Cao`, `Bài 44 Tách tóc Nâng Cao`.

---

## (a) Quy trình chuẩn từng bước (Standard Operating Pipeline)

1. **Phân loại biên đối tượng trước khi tách**:
   - **Vật thể cạnh cứng/sản phẩm** (táo, tô mì, hộp sản phẩm, xe): ưu tiên đường biên sắc nét + Global Refinements (`Smooth`, `Feather` nhỏ, `Contrast` cao) hoặc vector path (`Pen Tool`).
   - **Tóc tơ / lông thú / vải tua rua**: bắt buộc dùng alpha matte mềm (giữ bán trong suốt ở vùng biên), tuyệt đối không threshold cứng.
2. **Tạo Mask thô (Initial Matte)**:
   - Sinh alpha mask xám `0..255` (`255` = giữ/hiện, `0` = che/trong suốt), **không xóa trực tiếp pixel gốc** mà lưu vào kênh Alpha hoặc `layer.mask`.
3. **Tinh chỉnh hình thái biên (Edge Refinement)**:
   - Vật thể cứng: làm trơn biên (`Smooth`), co nhẹ biên vào trong (`Shift Edge` âm) để cắt viền rác, làm sạch pixel lửng (`Contrast`), rồi feather nhẹ `1–2 px`.
   - Tóc/lông thú: chỉ làm mịn vùng chuyển và giữ dải xám trung gian của alpha matte.
4. **Khử viền màu nền cũ (Color Decontamination / Halo Removal)**:
   - Thực hiện **trước hoặc song song khi ghép nền mới**: thay thế màu RGB tại các pixel bán trong suốt (`0 < alpha < 255`) bằng màu nội suy từ vùng bên trong chủ thể (`alpha == 255`), hoặc gắn Adjustment Layer `Hue/Saturation` (Clipping Mask) triệt sắc nền cũ (ví dụ kênh `Blues` cho nền xanh/trời).
5. **QC đối chứng trên 2 nền cực đoan**:
   - Đặt tạm `Solid Color` đen thuần (`#000000`) và trắng thuần (`#FFFFFF`) bên dưới để soi viền sáng/tối trước khi xuất.

---

## (b) Bảng thông số thực chiến trích từ khóa học

| Tình huống / Kỹ thuật | Tham số Photoshop trong khóa học | Giá trị thực chiến | Nguồn bài |
|---|---|---|---|
| Tạo Mask đen toàn bộ | `Alt + Add Layer Mask` / `Ctrl + I` | `defaultColor = 0` | Bài 11 |
| Chuyển biên mềm Brush | `Hardness`, `Flow` | `Hardness 0%–20%`, `Flow` thấp | Bài 11, 43 |
| Vật thể cạnh cứng (quả táo) | `Smooth` / `Feather` / `Contrast` / `Shift Edge` | `Smooth 5–9`, `Feather 1–2 px`, `Contrast 70%`, `Shift Edge -5% → -10%` (hoặc `0..+2%` tùy biên) | Bài 43, 45 |
| Tách tóc có viền trắng/xám | `Decontaminate Colors` | `Enabled`, `Amount: 100%` | Bài 44 |
| Khử ám xanh nền cũ trên tóc/áo | `Hue/Saturation` (Clipping Mask) | Kênh `Blues`: `Saturation -100`, `Lightness +15` | Bài 43 |
| Tạo hiệu ứng chuyển ánh sáng mềm bằng Mask | `Properties > Mask Feather` | `Feather` lớn (`184.4 px` cho Spotlight chân dung) | Bài 36 |
| Xem kiểm tra Mask | `Alt + Click` thumbnail / `On Black (K)` / `On White (W)` | Kiểm tra lốm đốm xám & halo | Bài 11, 43 |

---

## (c) Bảng ánh xạ sang Python/OpenCV/Pillow & `ag-psd`

| Kỹ thuật Photoshop | Công thức Python (`cv2` / `numpy` / `PIL`) | Thuộc tính `ag-psd` (Node.js) |
|---|---|---|
| **Layer Mask** (Trắng hiện, Đen che) | `alpha = mask.astype(np.float32) / 255.0`<br>`out = fg * alpha[..., None] + bg * (1.0 - alpha[..., None])` | `layer.mask = { top, left, bottom, right, defaultColor: 255, disabled: false, imageData: { width, height, data } }` (data RGBA/Gray) |
| **Invert Mask (`Ctrl + I`)** | `mask = 255 - mask` | Đảo pixel `mask.imageData.data` hoặc `defaultColor: 0` cho mask đen |
| **Shift Edge âm (`-1..-3 px`)** | `k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))`<br>`mask = cv2.erode(mask, k, iterations=1)` | Ghi mask đã co vào `layer.mask.imageData` (hoặc dùng `userMaskFeather` nếu feather live) |
| **Smooth + Contrast biên** | `m = cv2.GaussianBlur(mask, (5, 5), 0)`<br>`m = np.clip((m.astype(np.float32) - 128) * 1.7 + 128, 0, 255).astype(np.uint8)` | Lưu trực tiếp vào `layer.mask.imageData` |
| **Mask Feather (`px`)** | `k = max(3, int(round(feather_px * 2)) | 1)`<br>`mask = cv2.GaussianBlur(mask, (k, k), feather_px)` | `layer.mask.userMaskFeather = feather_px` (giữ live feather trong PSD) |
| **Decontaminate Colors (Khử Halo RGB biên)** | Lấy vùng lõi chắc chắn `core = mask > 240`, dilate màu RGB lõi ra biên:<br>`edge = (mask > 0) & (mask < 240)`<br>`bleed = cv2.inpaint(bgr, (mask < 240).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)`<br>`bgr[edge] = bleed[edge]` | Áp dụng lên `layer.imageData` (RGB) trước khi gọi `writePsd(...)`; giữ `layer.mask` nguyên vẹn (non-destructive) |
| **Clipping Mask (`Hue/Sat` khử ám viền)** | Chuyển vùng biên sang HSV, giảm `S` tại dải Hue nền cũ | `adjLayer.clipping = true`, `adjLayer.adjustment = { type: 'hue/saturation', ... }` |

### Snippet chuẩn hóa chạy offline (CPU/RAM)
```python
import cv2
import numpy as np


def refine_and_decontaminate_mask(
    fg_bgr: np.ndarray,
    alpha_u8: np.ndarray,
    erode_px: int = 1,
    feather_px: float = 1.2,
    contrast_gain: float = 1.4,
    decontaminate: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Tinh chinh bien mask (Shift Edge, Contrast, Feather) va khu halo mau nen cu."""
    mask = alpha_u8.copy()

    if erode_px > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (erode_px * 2 + 1, erode_px * 2 + 1))
        mask = cv2.erode(mask, k, iterations=1)

    if contrast_gain != 1.0:
        m_f = (mask.astype(np.float32) - 127.5) * contrast_gain + 127.5
        mask = np.clip(m_f, 0, 255).astype(np.uint8)

    if feather_px > 0:
        k_blur = max(3, int(round(feather_px * 3)) | 1)
        mask = cv2.GaussianBlur(mask, (k_blur, k_blur), feather_px)

    clean_bgr = fg_bgr.copy()
    if decontaminate:
        # Thay mau RGB tai vung ban trong suot bang mau noi suy tu loi chu the
        uncertain = (mask < 235).astype(np.uint8) * 255
        if np.any(uncertain) and np.any(mask >= 235):
            bleed = cv2.inpaint(fg_bgr, uncertain, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
            edge_band = (mask > 0) & (mask < 235)
            clean_bgr[edge_band] = bleed[edge_band]

    return clean_bgr, mask
```

---

## (d) Checklist QC bắt lỗi viền & Mask

- [ ] **Soi nền đen (`#000000`) & trắng (`#FFFFFF`)**: Không có viền hào quang sáng (white halo) trên nền tối và không có viền xám/đen bẩn trên nền sáng.
- [ ] **Kiểm tra Mask dạng grayscale**: Vùng lõi chủ thể phải đạt thuần trắng (`255`), vùng nền ngoài đạt thuần đen (`0`), không bị lốm đốm xám làm đục/mờ vật thể (trừ vùng tóc tơi).
- [ ] **Không bị lẹm cạnh cứng**: Vật thể cứng (chai, hộp, tô đồ ăn) giữ được độ cong mịn, không răng cưa (`jagged edges`).
- [ ] **Bảo toàn non-destructive**: Khi xuất `.psd` bằng `ag-psd`, RGB gốc nằm ở `layer.imageData`, mặt nạ nằm riêng ở `layer.mask` để designer mở lại vẫn chỉnh tay được.
