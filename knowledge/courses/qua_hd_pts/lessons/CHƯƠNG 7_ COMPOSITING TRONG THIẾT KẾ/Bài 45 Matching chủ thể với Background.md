# Bài 45: Matching chủ thể với Background

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Thực hiện matching (đồng bộ màu sắc, ánh sáng, độ tương phản Curves, Hue/Saturation, hướng sáng) giữa chủ thể (mẫu) và background mới trong quy trình Compositing Photoshop.
- **Kỹ thuật cốt lõi**:
  - Tạo Layer kiểm tra ánh sáng (`Solid Color` màu xám trung tính 50% + Blend Mode `Color`).
  - Sử dụng Adjustment Layer `Curves` (Clipping Mask vào chủ thể) để điều chỉnh Highlights/Shadows và độ tương phản khớp với background.
  - Sử dụng Adjustment Layer `Hue/Saturation` để tinh chỉnh kênh màu (`Reds`, `Greens`) nhằm khử ám màu da (tránh bị vàng gắt hoặc đỏ rực).
  - Tạo ánh sáng biên (`Rim Light`) và ánh sáng môi trường (`Sunshine Gradient`) bằng cọ vẽ (`Brush`) với Blend Mode (`Screen` / `Linear Dodge`) kết hợp `Blend If` (Underlying Layer) để tạo sự hòa quyện tự nhiên giữa chủ thể và hậu cảnh.
  - Khử viền gắt bằng cách tăng `Feather` trong bảng `Properties` của Layer Mask hoặc tinh chỉnh `Select and Mask`.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:07]` — Giới thiệu tổng quan bài học**:
  - Giới thiệu nội dung: Thực hành 3 ví dụ nâng cao vềmatching chủ thể với background (xử lý da người, ánh sáng, độ tương phản, màu sắc).

- **`[00:55]` — Ví dụ 1: Matching cặp đôi (Vợ chồng cưới)**:
  - **Mục tiêu**: So sánh ánh sáng và màu sắc giữa ảnh gốc khách gửi và ảnh mẫu.
  - **Phân tích**: Ảnh bên phải (khách gửi) có highlights bệt, tông màu xám/phai; ảnh bên trái (mẫu) có độ tương phản cao, áo chú rể đen sâu, bầu trời sáng.

- **`[02:48]` — Bước 1: Tạo Layer Check Lighting (Kiểm tra ánh sáng)**:
  - **Công cụ / Menu**: `Layer` > `New Fill Layer` > `Solid Color...` (hoặc icon nửa đen nửa trắng ở bảng Layers).
  - **Thông số chính xác**: Màu xám trung tính (Brightness = 50%).
  - **Blend Mode**: `Color` (để khử toàn bộ màu sắc, chỉ giữ lại độ sáng Luminosity giúp tập trung so sánh ánh sáng/độ tương phản giữa 2 hình).

- **`[03:49]` — Bước 2: Dùng Curves điều chỉnh ánh sáng & Contrast**:
  - **Công cụ / Menu**: Tạo Adjustment Layer `Curves`.
  - **Thao tác**: Nhấn giữ `Alt` (hoặc `Option`) và click vào giữa layer Curves và layer ảnh để tạo **Clipping Mask** (áp dụng riêng cho ảnh chủ thể).
  - **Thông số chính xác**: 
    - Dùng công cụ Point Sample (ngón tay) chọn vùng bầu trời (Highlights) và áo chú rể/váy cưới (Shadows) để kéo đường cong Curves đồng bộ với ảnh mẫu bên cạnh.
    - Kéo điểm Highlights lên nhẹ để tăng độ sáng bầu trời, kéo điểm Shadows xuống nhẹ để tăng độ sâu/tương phản.

- **`[06:28]` — Bước 3: Thêm Hue/Saturation khử ám màu da**:
  - **Công cụ / Menu**: Tạo Adjustment Layer `Hue/Saturation` (Clipping Mask vào chủ thể).
  - **Thao tác**: Chọn kênh màu `Reds` (vì da và môi, tai mẫu bị ám đỏ/hồng quá mức so với background).
  - **Thông số chính xác**: Giảm `Saturation` kênh `Reds` xuống khoảng `-20` đến `-40` (tùy vùng da) để da mẫu bớt đỏ gắt, tự nhiên hơn với hậu cảnh.

- **`[09:22]` — Bước 4: Tinh chỉnh màu lá cây (Green channel)**:
  - **Công cụ / Menu**: Chọn lại Adjustment Layer `Hue/Saturation`, chuyển sang kênh `Greens`.
  - **Thông số chính xác**: Tăng `Saturation` và điều chỉnh thanh `Hue` sang sắc vàng/xanh ấm để đồng bộ với màu lá cây bên ảnh mẫu.

- **`[13:59]` — Ví dụ 2: Matching chân dung nữ ngoài phố cổ (Chiều tà)**:
  - **Mục tiêu**: Ghép mẫu nữ vào nền phố cổ chiều hoàng hôn (ánh sáng ấm, tối góc).
  - **Thao tác tách nền**: Sử dụng `Select Subject` kết hợp `Select and Mask` để tạo Layer Mask cho mẫu.
  - **Convert to Smart Object**: Click chuột phải vào layer mẫu > `Convert to Smart Object` để bảo vệ chất lượng ảnh khi resize (`Ctrl + T` thu nhỏ khoảng 1/3 khung hình).

- **`[17:21]` — Bước 5: Tạo Curves tối góc & đồng bộ hướng sáng**:
  - **Công cụ / Menu**: Tạo Adjustment Layer `Curves` (Clipping Mask vào layer mẫu).
  - **Thao tác**: Đảo ngược mặt nạ (`Ctrl + I`), dùng `Brush` mềm (`Hardness 0%`, `Flow` vừa phải) tô màu trắng lên phần thân, ngực, vai mẫu ở phía khuất sáng (phải) để tạo độ tối, đồng bộ với hướng sáng từ bên trái sang phải của background phố cổ.

- **`[23:35]` — Bước 6: Tạo ánh nắng hắt (Sunshine Gradient) & Rim Light cho tóc**:
  - **Công cụ / Menu**: Tạo Layer mới (`Ctrl + Shift + N`), chọn công cụ `Gradient Tool` (chọn kiểu Radial, chuyển từ màu cam/vàng sang trong suốt).
  - **Blend Mode**: `Screen`.
  - **Thao tác**: Kéo nhẹ hiệu ứng ánh sáng từ góc trên bên trái (nơi có nguồn sáng hoàng hôn trên background).
  - **Rim Light (Ánh sáng biên)**: Tạo thêm một layer mới (Clipping Mask vào mẫu), dùng `Brush` mềm quét nhẹ màu cam vàng dọc theo đường viền tóc, vai bên trái của mẫu để tạo hiệu ứng ngược sáng chân thực.
  - **Blend If**: Double-click layer Rim Light > mở `Layer Style` > giữ phím `Alt` kéo thanh trượt `Underlying Layer` (bên phải sang trái) để tách ánh sáng khỏi các vùng tối trên áo/tóc mẫu.

- **`[33:35]` — Ví dụ 3: Matching mẫu bãi biển hoàng hôn**:
  - **Mục tiêu**: Ghép mẫu nữ bikini vào nền bãi biển hoàng hôn rực rỡ.
  - **Auto Color Correction trong Curves**:
    - Mở bảng `Curves` > click icon Settings > chọn `Auto Options...`
    - Tích chọn `Find Dark & Light Colors`, đồng thời click vào ô màu `Shadows` (chọn màu tối nhất của cát biển) và `Highlights` (chọn màu sáng nhất của mây trời hoàng hôn) để Photoshop tự động cân bằng màu sắc Curves khớp với background.

- **`[43:01]` — Bước 7: Thêm Color Lookup đồng bộ toàn bộ bức ảnh**:
  - **Công cụ / Menu**: Tạo Adjustment Layer `Color Lookup` trên cùng (áp dụng chung cho cả background và chủ thể).
  - **Thông số chính xác**: Chọn file 3LUT `Crisp_Warm.look`, giảm `Opacity` xuống khoảng `30% - 40%`.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi viền gắt / viền trắng**: Do dùng `Select Subject` mặc định để lại pixel thừa. *Cách khắc phục*: Vào `Select and Mask`, tăng `Shift Edge` âm (`-5%` đến `-10%`) hoặc dùng cọ đen xử lý lại viền tóc.
- **Lỗi bệt màu da**: Tăng Curves quá đà làm mất chi tiết vùng sáng (highlights clipping). *Cách kiểm tra*: Bật layer Check Lighting (xám 50%) để soi độ sáng giữa mặt mẫu và nền.
- **Lỗi ánh sáng vô lý (Chủ thể sáng rực trong nền tối)**: Bắt buộc phải tạo lớp Curves tối góc cho mẫu phía ngược nguồn sáng và thêm Rim Light viền biên.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Đọc và phân tích file PSD bằng `ag-psd`:
```python
from ag_psd import PSDImage

psd = PSDImage.open("composite_project.psd")
for layer in psd.layers:
  print(layer.name, layer.blend_mode, layer.opacity)
```

### Xử lý Matching màu sắc & Ánh sáng bằng Python (`OpenCV` + `NumPy`):
```python
import cv2
import numpy as np


def apply_curves(image, points):
  """Áp dụng bản đồ Curves tương đương Photoshop bằng cv2.LUT"""
  # points là danh sách các điểm điều khiển (x, y) từ 0 đến 255
  all_x = np.arange(0, 256)
  lut = np.interp(
      all_x, [p[0] for p in points], [p[1] for p in points]
  ).astype(np.uint8)
  return cv2.LUT(image, lut)


# Ví dụ chỉnh độ sáng chủ thể khớp background
model_img = cv2.imread("model.png", cv2.IMREAD_UNCHANGED)  # có kênh Alpha
bg_img = cv2.imread("background.jpg")

# 1. Điều chỉnh Curves mô phỏng
curve_points = [(0, 0), (64, 45), (192, 210), (255, 255)]
rgb_channels = cv2.split(model_img[:, :, :3])
adjusted_channels = [apply_curves(ch, curve_points) for ch in rgb_channels]
model_img[:, :, :3] = cv2.merge(adjusted_channels)

# 2. Khử ám màu đỏ bằng không gian màu LAB hoặc HSV
hsv = cv2.cvtColor(model_img[:, :, :3], cv2.COLOR_BGR2HSV)
# Giảm saturation của kênh màu Đỏ (Hue gần 0 hoặc 180)
lower_red1 = np.array([0, 50, 50])
upper_red1 = np.array([10, 255, 255])
mask = cv2.inRange(hsv, lower_red1, upper_red1)
hsv[:, :, 1] = np.where(mask > 0, hsv[:, :, 1] * 0.7, hsv[:, :, 1])
model_img[:, :, :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

# 3. Alpha Compositing (Ghép mẫu lên background)
alpha = model_img[:, :, 3] / 255.0
for c in range(3):
  bg_img[:, :, c] = (
      alpha * model_img[:, :, c] + (1 - alpha) * bg_img[:, :, c]
  )

cv2.imwrite("final_output.jpg", bg_img)
```

### Lưu ý khi tự động hóa:
- **Blend Mode `Screen`**: Công thức toán học: $1 - (1 - A) \times (1 - B)$, cần chuẩn hóa mảng ảnh về `float32` trong khoảng `[0, 1]` trước khi tính toán.
- **Blend If (Underlying Layer)**: Có thể tái tạo bằng cách tạo mặt nạ dựa trên giá trị độ sáng (Luminance) của ảnh nền tại vị trí ghép.
