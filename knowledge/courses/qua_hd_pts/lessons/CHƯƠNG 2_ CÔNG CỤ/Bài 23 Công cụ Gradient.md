Dưới đây là tài liệu chi tiết chuẩn kỹ thuật cho bài học **"Bài 23: Công cụ Gradient"**:

---

# BÀI 23: CÔNG CỤ GRADIENT

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu:** Hiểu và nắm vững cách sử dụng công cụ **Gradient Tool** trong Adobe Photoshop, phân biệt sự khác biệt giữa phiên bản Gradient mới và *Classic Gradient*.
- **Kỹ thuật cốt lõi:**
  - Sử dụng các kiểu Gradient phổ biến: **Linear Gradient** (chuyển màu tuyến tính) và **Radial Gradient** (chuyển màu hình tròn/tỏa tròn).
  - Tùy chỉnh màu sắc trên thanh Gradient Slider (thêm điểm màu, thay đổi điểm chuyển đổi/midpoint, dịch chuyển thanh gradient trực tiếp trên màn hình).
  - Ứng dụng Gradient kết hợp với **Layer Mask**, **Adjustment Layers (Curves)** và **Blend Modes (`Multiply`, `Screen`)** để tạo hiệu ứng ánh sáng, làm tối bầu trời hoặc thêm ánh sáng giả lập cho ảnh phong cách/chân dung.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:15]` — Giới thiệu công cụ Gradient Tool**:
  - **Công cụ / Menu**: Gradient Tool trên thanh công cụ bên trái.
  - **Phím tắt**: Phím `G`.
  - **Ghi chú từ giảng viên**: Công cụ Gradient ở các phiên bản Photoshop mới đã được cập nhật giao diện trực quan và tiện lợi hơn rất nhiều so với bản Classic.

- **`[00:43]` — Khảo sát Options Bar của Gradient Tool**:
  - **Tùy chọn**:
    - Chọn loại Gradient: `Gradient` (mới) hoặc `Classic Gradient`.
    - Thanh Preset màu (Basic, Blues, Purples, Oranges, v.v.).
    - Phương thức chuyển màu (Method): *Perceptual*, *Linear*, *Classic*.
    - Các kiểu chuyển màu (Gradient Types): *Linear*, *Radial*, *Angle*, *Reflected*, *Diamond*.
    - Các tùy chọn nâng cao: `Reverse` (đảo ngược màu), `Dither`.

- **`[01:23]` — Sử dụng Linear Gradient (Chuyển màu tuyến tính)**:
  - **Công cụ / Menu**: Chọn **Linear Gradient** trên Options Bar.
  - **Thao tác**: Click chuột trái từ điểm A kéo sang điểm B trên canvas.
  - **Ghi chú từ giảng viên**: Phương thức Linear tạo dải màu chuyển đổi thẳng giữa hai điểm, có thể di chuyển thanh anchor, điểm kim cương giữa hai điểm để điều chỉnh tỷ lệ pha trộn màu, hoặc kéo dịch toàn bộ thanh gradient. Bấm `Reverse` trên Options Bar để đảo ngược vị trí màu.

- **`[03:24]` — Sử dụng Radial Gradient (Chuyển màu tỏa tròn)**:
  - **Công cụ / Menu**: Chọn **Radial Gradient** trên Options Bar.
  - **Thao tác**: Click chọn tâm điểm và kéo ra ngoài để tạo vùng chuyển màu hình tròn lan tỏa từ trong ra ngoài.
  - **Ghi chú từ giảng viên**: Thường dùng để tạo hiệu ứng ánh sáng mặt trời, điểm sáng rực rỡ hoặc vignetting (làm tối/sáng góc). Có thể kéo dịch điểm tâm hoặc co giãn đường kính hình tròn dễ dàng trực tiếp trên màn hình.

- **`[05:16]` — Ứng dụng 1: Tạo hiệu ứng tối góc / bầu trời kịch tính cho ảnh phong cách**:
  - **Cấu trúc & Thứ tự Layer**:
    - Layer 0: Ảnh gốc phong cảnh (`Background`).
    - Layer trên: `Curves Adjustment Layer` (để kéo tối ảnh).
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Multiply`.
    - Opacity: `70%`.
  - **Layer Mask**:
    - Nhấn `Ctrl + I` để đảo ngược Mask từ trắng sang đen (che hoàn toàn hiệu ứng tối).
  - **Thao tác Gradient**:
    - Chọn Gradient Tool (màu mặc định Trắng/Đen trong mục Basic).
    - Kiểu: **Linear Gradient**.
    - Kéo từ trên xuống dưới trên Layer Mask để làm tối phần bầu trời mây dần xuống dưới.

- **`[08:00]` — Thêm hiệu ứng tối ở phần tiền cảnh (foreground)**:
  - **Cấu trúc & Thứ tự Layer**: Thêm một `Curves Adjustment Layer` mới.
  - **Blend Mode**: `Multiply`.
  - **Layer Mask**: Đảo ngược mask (`Ctrl + I`) thành màu đen.
  - **Thao tác**: Dùng **Linear Gradient** kéo từ dưới lên trên trên Layer Mask để làm tối vùng đất phía dưới.

- **`[08:58]` — Ứng dụng 2: Giả lập ánh sáng mặt trời (Sun Flare) cho ảnh chân dung**:
  - **Cấu trúc & Thứ tự Layer**:
    - Layer 0: Ảnh gốc con mèo (`Layer 0`).
    - Layer trên: `Curves Adjustment Layer` (tăng độ sáng/vàng).
    - Layer Mask: Chọn vùng chọn của con mèo (`Select > Subject`), sau đó tạo Mask trên Curves Layer.
  - **Thao tác Mask**: 
    - Nhấn `Ctrl + I` trên Layer Mask của Adjustment Layer để đảo ngược, giúp đối tượng (con mèo) không bị ảnh hưởng bởi ánh sáng chiếu từ góc trên.
  - **Blend Mode**: Đổi Blend Mode của Adjustment Layer thành `Screen` (giúp khử màu đen, giữ lại ánh sáng vàng ấm áp).
  - **Thao tác Gradient**: 
    - Chọn **Radial Gradient**, chỉnh màu gradient từ Vàng sáng sang Đen thuần (`#000000`).
    - Vẽ Radial Gradient từ góc trên bên trái toả ra. Do dùng chế độ `Screen`, vùng màu đen bị khử hoàn toàn, chỉ giữ lại ánh sáng vàng tỏa tròn chiếu rọi vào phía sau con mèo mà không làm ảnhmàu sắc trực tiếp lên mặt mèo.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bệt màu / Chuyển màu gắt (Banding):**
  - *Nguyên nhân:* Khoảng cách kéo gradient quá ngắn hoặc không bật tính năng `Dither` trên Options Bar.
  - *Khắc phục:* Kéo dài khoảng cách giữa điểm đầu và điểm cuối của thanh Gradient, hoặc bật `Dither`.
- **Lỗi hiệu ứng ánh sáng che mất chủ thể:**
  - *Nguyên nhân:* Chưa tạo Mask hoặc đảo ngược Layer Mask (`Ctrl + I`) đúng cách trước khi áp dụng hiệu ứng `Screen`/`Multiply`.
  - *Checklist trước khi chốt file:* 
    - Kiểm tra xem Layer Mask đã khóa vùng chọn của chủ thể chính chưa (tránh ánh sáng/hiệu ứng đè lên mặt nhân vật/đối tượng chính).
    - Đảm bảo chọn đúng loại Gradient (Linear cho hiệu ứng quét ngang/dọc, Radial cho ánh sáng tỏa tròn tâm điểm).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD với `ag-psd`
```python
import agpsd
import cv2
import numpy as np

# Đọc file PSD
psd = agpsd.read_psd('path/to/file.psd')

# Duyệt qua các layer để tìm Adjustment Layer hoặc Layer Mask
for layer in psd.layers:
  if layer.name == 'Curves 1':
    # Thao tác với layer mask hoặc blend mode
    print(layer.blend_mode)
```

### 4.2. Tái tạo hiệu ứng Gradient & Blend Mode bằng Python (`OpenCV / NumPy`)
- **Tạo Linear Gradient (Mask / Map):**
```python
def create_linear_gradient(width, height, pt1, pt2, color1, color2):
  # Tạo mảng tọa độ và tính khoảng cách chiếu lên đường thẳng nối pt1-pt2
  x = np.linspace(0, width, width)
  y = np.linspace(0, height, height)
  xx, yy = np.meshgrid(x, y)
  # Tính toán vector nội suy t từ 0.0 đến 1.0
  # ... (áp dụng công thức hình học vector)
  gradient = np.zeros((height, width, 3), dtype=np.float32)
  # Trộn màu color1 và color2 dựa trên t
  return gradient
```

- **Tạo Radial Gradient (Ánh sáng tỏa tròn):**
```python
def create_radial_gradient(width, height, center, radius):
  Y, X = np.ogrid[:height, :width]
  dist_from_center = np.sqrt((X - center[0]) ** 2 + (Y - center[1]) ** 2)
  radial_mask = np.clip(1 - (dist_from_center / radius), 0, 1)
  return radial_mask
```

- **Mô phỏng Blend Modes (`Multiply` & `Screen`):**
```python
# 1. Multiply Mode: A * B / 255
def blend_multiply(base, layer):
  return np.clip((base.astype(float) * layer.astype(float)) / 255.0, 0, 255).astype(
      np.uint8
  )


# 2. Screen Mode: 255 - (255 - A) * (255 - B) / 255
def blend_screen(base, layer):
  base_f = base.astype(float)
  layer_f = layer.astype(float)
  res = 255.0 - (((255.0 - base_f) * (255.0 - layer_f)) / 255.0)
  return np.clip(res, 0, 255).astype(np.uint8)
```

### 4.3. Lưu ý khi tự động hóa so với Photoshop
- **Gradient Editor:** Photoshop cung cấp giao diện trực quan với nhiều điểm stop màu và midpoint tùy chỉnh linh hoạt; khi code bằng Python, cần xây dựng hàm nội suy màu đa điểm (multi-stop gradient interpolation) nếu dùng các preset phức tạp.
- **Auto-masking (`Select Subject`):** OpenCV không có sẵn AI chọn đối tượng mạnh mẽ như Photoshop SDK, nên cần tích hợp các mô hình Segmentation (như YOLO, DeepLab, hoặc RemBG) để tự động tạo mask tách chủ thể trước khi áp dụng hiệu ứng Gradient Mask tương tự.
