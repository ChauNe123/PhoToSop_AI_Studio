# Bài 39: Retouch Mắt

## 1. Mục tiêu & Tổng quan kỹ thuật
- Tóm tắt kết quả đầu ra: Khôi phục và làm nổi bật chi tiết cho đôi mắt (Highlight, Kicker Light, vân mắt), tăng chiều sâu và độ sống động cho chân dung.
- Kỹ thuật cốt lõi: Sử dụng Brush vẽ trên Layer mới (Blend Mode `Overlay`), Adjustment Layer `Curves` tăng sáng tổng thể kết hợp Mask đảo ngược (`Ctrl + I`), và kỹ thuật Blend If / Blur tool để tinh chỉnh chi tiết mắt.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:41]` — Phân tích cấu trúc ánh sáng của mắt**:
  - **Mô tả**: Giảng viên giải thích về nguồn sáng phản chiếu trên mắt (Highlight) và vùng sáng đối diện (Kicker Light), đây là 2 yếu tố cốt lõi tạo nên chiều sâu cho đôi mắt.

- **`[03:04]` — Tạo Kicker Light cho mắt trái**:
  - **Công cụ / Menu**: Brush Tool (`B`)
  - **Phím tắt**: `B`
  - **Cấu trúc & Thứ tự Layer**: Tạo Layer mới (`Layer 1`) nằm trên Background.
  - **Blend Mode & Opacity/Fill**: Blend Mode: `Overlay`, Opacity: ~60% - 100%.
  - **Thông số chính xác**: Hardness: `0%` (Soft Round), Flow: mặc định, Màu sắc: Trắng `#FFFFFF`.
  - **Ghi chú từ giảng viên**: Tô màu trắng vào vị trí đối diện với Highlight (Kicker Light), sau đó đổi Blend Mode thành `Overlay` để hòa trộn tự nhiên với màu mắt gốc.

- **`[04:50]` — Tạo Kicker Light cho mắt phải**:
  - **Công cụ / Menu**: Brush Tool (`B`), Eraser Tool (`E`)
  - **Cấu trúc & Thứ tự Layer**: Tạo Layer mới (`Layer 2`), Blend Mode: `Overlay`.
  - **Thông số chính xác**: Opacity Brush và Eraser tinh chỉnh theo từng vùng nhỏ.
  - **Ghi chú từ giảng viên**: Lặp lại thao tác tương tự cho mắt phải, nhóm cả 2 layer vào Group tên `Kicker Light`.

- **`[06:36]` — Tăng sáng tổng thể mắt bằng Curves (Curves + Layer Mask)**:
  - **Công cụ / Menu**: Adjustment Layer -> `Curves`
  - **Cấu trúc & Thứ tự Layer**: Tạo Adjustment Layer `Curves` nằm trong group hoặc phía trên.
  - **Thông số chính xác**: Kéo điểm sáng trên đường Curves sang trái để tăng sáng tổng thể mắt.
  - **Ghi chú từ giảng viên**: Nhấn `Ctrl + I` để đảo ngược Layer Mask từ trắng thành đen (che toàn bộ), sau đó dùng Brush trắng tô lên tròng mắt để chỉ làm sáng vùng mắt mẫu.

- **`[07:14]` — Đảo ngược Mask & Tô màu tăng chi tiết**:
  - **Phím tắt**: `Ctrl + I` (Invert Mask)
  - **Công cụ / Menu**: Brush Tool (`B`) màu trắng.
  - **Ghi chú từ giảng viên**: Dùng Brush vẽ tinh chỉnh trên Layer Mask để làm nổi bật chi tiết vân mắt, giảm Opacity xuống 50% - 70% nếu quá gắt.

- **`[12:30]` — Tinh chỉnh Blend If cho vùng tối của mắt**:
  - **Công cụ / Menu**: Layer Style (Double click vào Layer)
  - **Thông số chính xác**: Thanh `Underlying Layer` kéo trượt để tách và làm mượt vùng tối (shadow).
  - **Ghi chú từ giảng viên**: Dùng `Blend If` giúp hiệu ứng hòa trộn vào các vùng tối của vân mắt chân thực hơn.

- **`[13:38]` — Tạo vân mắt chi tiết (Brush đen/Curves)**:
  - **Công cụ / Menu**: Adjustment Layer -> `Curves` kết hợp Brush trắng.
  - **Cấu trúc & Thứ tự Layer**: `Curves 2` với Layer Mask đảo đen (`Ctrl + I`).
  - **Thông số chính xác**: Kéo Curves xuống để tạo vùng tối (Shadow/Vân đen), Brush size nhỏ (~6-8px), Flow thấp (~8%).
  - **Ghi chú từ giảng viên**: Tô các đường vân đen xen kẽ vân sáng để tăng độ sâu và chi tiết cho vân mắt.

- **`[16:28]` — Xử lý làm mờ (Blur) mắt bị out-focus (Mắt phải)**:
  - **Công cụ / Menu**: Blur Tool
  - **Cấu trúc & Thứ tự Layer**: Layer mới trắng kết hợp Blur Tool trên vùng mắt.
  - **Ghi chú từ giảng viên**: Đối với mắt bị out-focus, dùng Blur Tool hoặc giảm độ nét để đồng bộ với độ mờ tự nhiên của ảnh gốc.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Dấu hiệu làm sai/làm gắt**: Tròng mắt quá sáng (như đèn pin), viền tô bị lem ra ngoài tròng trắng (sclera), vân mắt đen/trắng quá sắc nét trông giả tạo.
- **Checklist kiểm tra trước khi chốt file**:
  - Đã bật/tắt mắt (Group Preview) để so sánh trước/sau (`Before/After`).
  - Opacity của các layer Kicker Light và Curves đã được giảm vừa đủ (khoảng 50% - 70%) để giữ độ chân thực.
  - Vùng Highlight và Kicker Light nằm đúng vị trí đối xứng qua đồng tử.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Đọc và ghi cấu trúc PSD bằng `ag-psd`
```python
import agpsd
import cv2
import numpy as np

# Đọc file PSD
psd = agpsd.read('eye_retouch.psd')

# Duyệt qua các layer để tìm layer 'Kicker Light' hoặc 'Curves'
for layer in psd.layers:
    print(layer.name, layer.blendMode)
```

### Xử lý hình ảnh tương ứng bằng Python (`cv2`, `numpy`, `PIL`)
1. **Tạo Kicker Light (Blend Mode Overlay)**:
```python
def blend_overlay(base, layer, opacity=1.0):
    # Công thức Overlay Blend Mode trong OpenCV/NumPy
    base_f = base.astype(np.float32) / 255.0
    layer_f = layer.astype(np.float32) / 255.0

    blend = np.where(base_f < 0.5,
                     2.0 * base_f * layer_f,
                     1.0 - 2.0 * (1.0 - base_f) * (1.0 - layer_f))
    
    out = (base_f * (1.0 - opacity) + blend * opacity) * 255.0
    return np.clip(out, 0, 255).astype(np.uint8)
```

2. **Tăng sáng bằng Curves (Mapping Table)**:
```python
def apply_curves(image, points):
    # points: list of (x, y) control points
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    
    # Tạo LUT (Look-Up Table) bằng nội suy Cubic/Linear
    f = np.interp(np.arange(256), x, y)
    lut = np.clip(f, 0, 255).astype(np.uint8)
    
    return cv2.LUT(image, lut)
```

3. **Áp dụng Layer Mask (Alpha Compositing)**:
```python
def apply_mask(base_image, effect_image, mask):
    # mask: ảnh grayscale 0-255
    mask_f = mask.astype(np.float32) / 255.0
    mask_f = np.expand_dims(mask_f, axis=-1)
    
    output = base_image * (1.0 - mask_f) + effect_image * mask_f
    return np.clip(output, 0, 255).astype(np.uint8)
```

### Giới hạn tự động hóa so với Photoshop:
- Việc xác định tọa độ chính xác của tròng mắt (đồng tử, mống mắt) cần tích hợp thêm mô hình Computer Vision (như MediaPipe Face Mesh hoặc Dlib) để tự động định vị vị trí vẽ Kicker Light và tạo Mask thay vì thao tác thủ công bằng tay.
