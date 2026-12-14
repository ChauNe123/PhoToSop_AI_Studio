# Skill 04: Non-Destructive Retouch, Frequency Separation & Dodge & Burn

- **Phạm vi áp dụng**: Xử lý khuyết điểm da/sản phẩm (mụn, vết xước, bụi, nếp nhăn), tách tần số Frequency Separation (`LF`/`HF`), tạo khối 3D bằng Dodge & Burn (`Soft Light` hoặc `Curves`), xóa vật thể thừa (`Inpainting` / `Seamless Clone`) mà vẫn giữ nguyên kết cấu bề mặt tự nhiên trong `AI_Design_Studio_V2`.
- **Bài học nguồn**: `Bài 6 Non-Destructive`, `Bài 22 Nhóm công cụ Healing`, `Bài 37 Retouch Da mặt`, `Bài 38 Dodge và Burn`, `Bài 39 Retouch Mắt`, `Bài 40 Retouch Răng`, `Bài 41 Frequency Separation`.

---

## (a) Quy trình chuẩn từng bước (Standard Operating Pipeline)

1. **Thiết lập tầng quan sát khuyết điểm (Visual Inspection Guide — Không xuất ra final)**:
   - Thêm tạm `Black & White` Adjustment Layer trên cùng để triệt màu, tăng độ tương phản giữa khuyết điểm đỏ/thâm và vùng da/bề mặt lành.
2. **Dọn khuyết điểm thô không phá hủy (Blemish & Dust Removal)**:
   - Tạo **Layer trống** phía trên gốc (bật `Sample All Layers`) cho Spot Healing/Healing Brush, hoặc làm trên bản sao tách biệt (`Background copy`).
   - Chọn đúng **Mode cục bộ**: dùng `Lighten` khi xóa đốm tối/mụn thâm trên nền sáng; dùng `Darken` khi xóa đốm sáng/mụn đầu trắng/bụi sáng trên nền tối.
   - Với nếp nhăn/quầng mắt hoặc chi tiết giữ lại một phần tự nhiên: áp dụng `Fade` (`Opacity 50%–60%`) thay vì xóa sạch 100%.
3. **Tách tần số Frequency Separation (`FS` Group)**:
   - Tách ảnh thành **Low Frequency (`LF`)** (chứa mảng màu & ánh sáng mịn bằng `Gaussian Blur`) và **High Frequency (`HF`)** (chứa lỗ chân lông, sợi vải, texture sắc nét qua `Subtract` + `Linear Light`).
   - Làm sạch chi tiết nhỏ trên `HF` (không làm biến màu nền) và làm đều mảng loang màu trên `LF` (không làm mất lỗ chân lông).
4. **Điêu khắc khối 3D bằng Dodge & Burn (D&B)**:
   - **Cách chuẩn chuyên nghiệp**: Dùng 2 lớp `Curves` có Mask đen (`Ctrl + I`) — lớp `Burn` kéo tối, lớp `Dodge` kéo sáng — tô mask bằng Brush cực mềm (`Hardness 0%`, `Flow 2%–10%`).
   - **Khử ám đỏ khi Burn**: Kẹp thêm `Hue/Saturation` (Clipping Mask vào `Burn`) giảm bão hòa kênh `Reds` (`-30`) để vùng bóng da không bị xỉn cam/đỏ.
5. **QC độ thật bề mặt (Chống "da nhựa")**:
   - Soi ở zoom `100%` (kiểm tra lỗ chân lông/texture) và zoom `25%` (kiểm tra khối tổng thể), bật/tắt Group `FS` + `D&B`.

---

## (b) Bảng thông số thực chiến trích từ khóa học

| Kỹ thuật | Công cụ / Thiết lập | Thông số chuẩn trong khóa | Nguồn bài |
|---|---|---|---|
| **Check Layer soi mụn** | `Black & White` Adjustment | `Reds: -154`, `Yellows: +133` (tắt mắt khi xuất) | Bài 37, 41 |
| **Fade vùng vá nếp nhăn/bọng mắt** | `Edit > Fade Patch Selection` (`Shift+Ctrl+F`) | `Opacity: 50%–60%`, `Mode: Normal` | Bài 37 |
| **Healing có chọn lọc sáng/tối** | `Healing` / `Spot Healing` Options | `Mode: Lighten` (đốm đen), `Mode: Darken` (đốm trắng) | Bài 37 |
| **Frequency Separation — LF** | `Gaussian Blur` trên bản sao | `Radius: 5 px` (tùy độ phân giải; đủ mất mụn nhỏ) | Bài 41 |
| **Frequency Separation — HF** | `Image > Apply Image` + `Blend Mode` | `Subtract`, `Scale: 2`, `Offset: 128` + Blend **`Linear Light`** | Bài 41 |
| **Patch Tool trên HF** | `Patch Tool (J)` | `Mode: Normal`, `Diffusion: 4`, tắt `Sample All Layers` | Bài 41 |
| **D&B Phương pháp 1 (Soft Light)** | Layer trống `Soft Light` + Brush `B` | `Hardness: 0%`, `Flow: 5%–10%`, `Opacity layer: 50%–80%` | Bài 38 |
| **D&B Phương pháp 2 (Curves)** | `Curves` Burn + Dodge + Invert Mask | Burn `(Input ~183, Output ~81)`, `Flow: 2%–8%`, `Opacity: 80%` | Bài 38, 41 |
| **Khử ám đỏ vùng Burn** | `Hue/Saturation` (Clipping Mask vào `Burn`) | Kênh `Reds`: `Saturation -30` | Bài 38 |

---

## (c) Bảng ánh xạ sang Python/OpenCV/NumPy & `ag-psd`

| Kỹ thuật Retouch | Công thức Python (`cv2` / `numpy`) | Cấu trúc `ag-psd` |
|---|---|---|
| **Tách tần số (8-bit / Float FS)** | `lf = cv2.GaussianBlur(img_f, (r*2+1, r*2+1), 0)`<br>`hf = np.clip((img_f - lf) / 2.0 + 0.5, 0.0, 1.0)` *(tương ứng Scale=2, Offset=128)* | Group `FS` chứa:<br>1. `LF` (`blendMode: 'normal'`)<br>2. `HF` (`blendMode: 'linear light'`, `imageData` chứa `hf`) |
| **Tái tạo ảnh từ `LF` + `HF` (Linear Light với Scale=2)** | `out = np.clip(lf + 2.0 * hf - 1.0, 0.0, 1.0)` | Tự động render đúng khi đặt `HF` `blendMode: 'linear light'` trên `LF` |
| **Xóa mụn / vật thể thừa (`Patch` / `Healing`)** | `cv2.inpaint(img_u8, defect_mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)` (trên `HF`) hoặc `cv2.seamlessClone(patch, img, mask, center, cv2.NORMAL_CLONE)` | Ghi vùng đã vá lên layer `Retouch` tách riêng phía trên gốc (kèm alpha chỉ chứa vùng đã sửa) |
| **Fade Opacity (`50%–60%`)** | `res = cv2.addWeighted(orig, 1.0 - fade, patched, fade, 0)` | Đặt `retouchLayer.opacity = 0.55` |
| **Healing `Lighten` / `Darken`** | `np.maximum(base, patch)` / `np.minimum(base, patch)` | `layer.blendMode = 'lighten'` hoặc `'darken'` |
| **Dodge & Burn (`Soft Light` / `Curves`)** | Áp dụng công thức `Soft Light` lên ảnh nền xám 50% hoặc LUT Curves kết hợp mặt nạ mờ (`GaussianBlur`) | 2 Adjustment Layer `Curves` (`Burn`, `Dodge`) có `mask` đen + `opacity: 0.8`, kèm `Hue/Sat` `clipping: true` |

### Snippet chuẩn hóa chạy offline (Frequency Separation + Inpaint HF + Reconstruct)
```python
import cv2
import numpy as np


def frequency_separation_retouch(
    img_bgr: np.ndarray,
    blur_radius: int = 5,
    hf_defect_mask: np.ndarray | None = None,
    lf_smooth_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tach LF/HF chuan Photoshop (Scale=2, Offset=128) va va khuyet diem tren HF."""
    img_f = img_bgr.astype(np.float32) / 255.0
    k = blur_radius * 2 + 1
    lf = cv2.GaussianBlur(img_f, (k, k), 0)

    # Apply Image: Subtract (Image - LF), Scale=2, Offset=128 -> chuan hoa [0, 1]
    hf = np.clip((img_f - lf) * 0.5 + 0.5, 0.0, 1.0)

    if hf_defect_mask is not None and np.any(hf_defect_mask):
        hf_u8 = (hf * 255.0).astype(np.uint8)
        hf_clean = cv2.inpaint(hf_u8, hf_defect_mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
        hf = hf_clean.astype(np.float32) / 255.0

    if lf_smooth_mask is not None and np.any(lf_smooth_mask):
        lf_u8 = (lf * 255.0).astype(np.uint8)
        lf_soft = cv2.bilateralFilter(lf_u8, d=9, sigmaColor=35, sigmaSpace=35).astype(np.float32) / 255.0
        m = (lf_smooth_mask.astype(np.float32) / 255.0)[..., None]
        lf = lf * (1.0 - m) + lf_soft * m

    # Reconstruct theo Linear Light: LF + 2*HF - 1
    out = np.clip(lf + 2.0 * hf - 1.0, 0.0, 1.0)
    return (out * 255.0).astype(np.uint8), (lf * 255.0).astype(np.uint8), (hf * 255.0).astype(np.uint8)
```

---

## (d) Checklist QC bắt lỗi Retouch

- [ ] **Không mất lỗ chân lông / bề mặt ("Plastic skin")**: Không kéo `Gaussian Blur` trên `LF` hoặc làm mịn quá mức khiến vùng da/vật liệu biến thành nhựa phẳng.
- [ ] **Kiểm chứng toán học FS**: Khi chưa sửa `HF`/`LF`, bật Group `FS` (`LF` + `HF` `Linear Light`) phải khớp 100% ảnh gốc.
- [ ] **Không để vệt ám cam/xám từ Dodge & Burn**: Vùng Burn phải giữ chi tiết và không bị sậm bệt màu (kiểm tra lớp khử `Reds -30`).
- [ ] **Giữ lại nét đặc trưng**: Nếp nhăn biểu cảm, khối sống mũi/gò má và ánh sáng viền sản phẩm không bị đánh phẳng.
