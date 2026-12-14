Dưới đây là tài liệu chi tiết cấu trúc kỹ thuật cho bài học **"Bài 38: Kĩ thuật Dodge & Burn"**, được biên soạn chuẩn xác từ video hướng dẫn Photoshop kết hợp định hướng tự động hóa Python/OpenCV.

---

# Bài 38: Kĩ thuật Dodge & Burn

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu bản chất và ứng dụng kỹ thuật **Dodge & Burn** (Làm sáng & Làm tối) để tạo chiều sâu 3D, khắc phục khối dẹt, tạo khối sống mũi, má, và tinh chỉnh ánh sáng chân dung mượt mà.
- **Kỹ thuật cốt lõi**: 
  - Phương pháp 1 (Cơ bản): Dùng Layer trống (Blend Mode `Soft Light`) kết hợp Brush Trắng/Đen.
  - Phương pháp 2 (Chuyên nghiệp): Sử dụng Adjustment Layer `Curves` kết hợp Layer Mask, Clipping Mask, tối ưu hóa độ chuyển (Blending Options -> Underlying Layer) và tinh chỉnh sắc độ bằng `Hue/Saturation`.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:10]` — Giải thích bản chất Dodge & Burn qua hình cầu 2D**:
  - **Mô tả**: Dùng khối tròn 2D thêm lớp sáng (Dodge) vào vùng ánh sáng chiếu tới và lớp tối (Burn) vào vùng khuất sáng để tạo cảm giác khối cầu 3D có chiều sâu.
  - **Quy tắc**: Vùng lồi ra / hướng sáng -> Làm sáng (Dodge); Vùng lõm vào / khuất sáng -> Làm tối (Burn).

- **`[02:49]` — Phương pháp 1: Dodge & Burn bằng Layer trống (Soft Light)**:
  - **`[03:55]` — Tạo Layer Burn**:
    - **Thao tác**: Tạo Layer mới (`Ctrl + Shift + N` hoặc click biểu tượng `Create a new layer`), đặt tên `Burn`.
    - **Blend Mode**: `Soft Light`
    - **Brush**: Soft Round (`Hardness: 0%`)
    - **Thông số**: `Flow: 5% - 10%` (điều chỉnh nhẹ nhàng, tránh bị bệt).
    - **Màu Brush**: `Black` (#000000) để tô vùng tối (hốc mắt, cạnh mũi, dưới môi, xương quai hàm).
  - **`[08:06]` — Tạo Layer Dodge**:
    - **Thao tác**: Tạo Layer mới, đặt tên `Dodge`.
    - **Blend Mode**: `Soft Light`
    - **Màu Brush**: `White` (#FFFFFF) để tô vùng sáng (trán, sống mũi, đỉnh cằm, gò má).
  - **`[07:16]` — Tinh chỉnh ranh giới chuyển màu (Blend If)**:
    - **Thao tác**: Double-click vào layer `Burn` / `Dodge` mở hộp thoại **Layer Style**.
    - **Mục Blend If (Underlying Layer)**: Kéo thanh trượt màu trắng tách đôi (giữ phím `Alt` kéo một nửa mũi tên) để làm mượt vùng chuyển giao giữa layer D&B với da mặt.
    - **Opacity layer**: Giảm Opacity layer xuống khoảng `50% - 80%` để độ sáng/tối tự nhiên hơn.

- **`[11:55]` — Phương pháp 2 (Chuyên nghiệp): Dodge & Burn bằng Curves & Layer Mask**:
  - **`[11:56]` — Tạo Adjustment Layer Curves (Burn)**:
    - **Menu**: Thêm Adjustment Layer -> `Curves`.
    - **Thông số Curves**: Kéo điểm giữa của đường curve xuống dưới (Input: ~183, Output: ~81) để làm tối. Đặt tên layer là `Burn`.
  - **`[12:17]` — Đảo ngược mặt nạ (Invert Mask)**:
    - **Phím tắt**: `Ctrl + I` trên Layer Mask của `Curves` để chuyển mask từ trắng sang đen (che toàn bộ hiệu ứng).
  - **`[12:22]` — Tô vẽ vùng tối thủ công**:
    - **Công cụ**: `Brush` màu `White` (`Opacity: 100%`, `Flow: ~8%`).
    - **Thao tác**: Click chọn từng điểm hoặc di chuột nhẹ nhàng tại các vùng hốc mắt, cạnh mũi, tạo khối mặt. Giảm Opacity layer `Burn` xuống `80%`.
  - **`[14:27]` — Tạo Adjustment Layer Curves (Dodge)**:
    - **Menu**: Thêm Adjustment Layer -> `Curves`.
    - **Thông số Curves**: Kéo điểm giữa của đường curve lên trên để làm sáng. Đặt tên layer là `Dodge`.
  - **`[14:36]` — Đảo ngược mặt nạ & Tô vùng sáng**:
    - **Phím tắt**: `Ctrl + I` (Invert Mask).
    - **Thao tác**: Dùng `Brush` màu `White` tô lên trán, sống mũi, gò má. Giảm Opacity layer `Dodge` xuống `80%`.

- **`[15:43]` — Khử sắc tố đỏ (Redness Correction) bằng Hue/Saturation**:
  - **Menu**: Thêm Adjustment Layer -> `Hue/Saturation`.
  - **Clipping Mask**: Giữ phím `Alt` và click vào đường ranh giới giữa layer `Hue/Saturation` và layer `Burn` bên dưới (để hiệu ứng chỉ tác động riêng lên layer Burn).
  - **Thông số**: Chọn kênh màu `Reds`, giảm `Saturation: -30` để khử sắc tố đỏ, thâm do quá trình Burn gây ra.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Dấu hiệu làm sai**: Da bị bệt, xuất hiện các vết đốm đen/trắng lộ liễu, ranh giới khối bị gắt cứng (Hard Edge).
- **Checklist trước khi chốt file**:
  - Luôn kiểm tra ở mức phóng to (`100% - 200%`) và thu nhỏ (`25% - 50%`) để đánh giá tổng thể khối 3D.
  - Sử dụng `Flow` thấp (`5% - 10%`) và chồng nhiều lớp nét cọ thay vì dùng `Flow` 100% gây quá tay.
  - Tận dụng `Blend If` (Underlying Layer) để giữ lại chi tiết lỗ chân lông và texture da tự nhiên.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc và phân tích cấu trúc PSD với `ag-psd`
Sử dụng thư viện `ag-psd` để đọc file PSD, trích xuất thông tin layer, blend mode, opacity và layer mask:
```python
import numpy as np
import cv2
from ag_psd import read_psd

psd = read_psd('example.psd', decode_layers=True)

# Duyệt qua các layer để tìm layer Dodge, Burn và đọc Layer Mask
for layer in psd.layers:
    print(layer.name, layer.blend_mode, layer.opacity)
    if layer.icad:  # Layer mask data
        mask = layer.icad
```

### 4.2. Tái tạo công thức Blend Mode `Soft Light` trong OpenCV
Công thức toán học của Blend Mode `Soft Light` (Photoshop formula):
$$\text{Result} = \begin{cases} 
2 \cdot B \cdot A + A^2 \cdot (1 - 2 \cdot B) & \text{nếu } B \le 0.5 \\
2 \cdot A \cdot (1 - B) + \sqrt{A} \cdot (2 \cdot B - 1) & \text{nếu } B > 0.5 
\end{cases}$$
*(Trong đó $A$ là Base image, $B$ là Blend layer).*

```python
def soft_light_blend(base: np.ndarray, blend: np.ndarray) -> np.ndarray:
    base_f = base.astype(np.float32) / 255.0
    blend_f = blend.astype(np.float32) / 255.0
    
    result = np.where(
        blend_f <= 0.5,
        2 * base_f * blend_f + base_f**2 * (1 - 2 * blend_f),
        2 * base_f * (1 - blend_f) + np.sqrt(base_f) * (2 * blend_f - 1)
    )
    return np.clip(result * 255.0, 0, 255).astype(np.uint8)
```

### 4.3. Mô phỏng Curves & Khử đỏ (Hue/Saturation)
- **Curves**: Áp dụng Look-Up Table (LUT) 1 chiều dựa trên các điểm control points của Curves.
- **Khử sắc đỏ (Red Reduction)**: Chuyển ảnh sang không gian màu HSV, giới hạn dải Hue của màu đỏ (`H: 0-10` và `170-180`), sau đó giảm kênh `Saturation` tại các vùng mặt nạ tương ứng.

```python
def reduce_redness(image_bgr: np.ndarray, mask: np.ndarray, sat_decrease: int = 30) -> np.ndarray:
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    # Xác định dải màu đỏ
    lower_red1 = np.array([0, 50, 50])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 50, 50])
    upper_red2 = np.array([180, 255, 255])
    
    red_mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    red_mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(red_mask1, red_mask2)
    
    # Kết hợp với mask của Dodge/Burn
    combined_mask = cv2.bitwise_and(red_mask, mask)
    
    # Giảm saturation tại vùng đỏ
    hsv[:, :, 1] = np.where(
        combined_mask > 0,
        np.clip(hsv[:, :, 1] - sat_decrease, 0, 255),
        hsv[:, :, 1]
    )
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
```

### 4.4. Lưu ý khi tự động hóa
- Thao tác thủ công trong Photoshop dựa trên cảm1 nhận thẩm mỹ của artist khi tô Brush theo từng cấu trúc khuôn mặt cụ thể. Khi tự động hóa pipeline, cần kết hợp các mô hình Computer Vision (như **Facial Landmark Detection / MediaPipe**) để tự động định vị vùng hốc mắt, sống mũi, gò má trước khi áp dụng thuật toán Dodge & Burn cục bộ.
