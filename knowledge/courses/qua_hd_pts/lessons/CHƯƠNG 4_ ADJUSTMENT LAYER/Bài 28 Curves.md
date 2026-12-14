Dưới đây là tài liệu chi tiết cho **Bài 28: Curves** trong chương trình Photoshop Adjustment Layer:

---

# Bài 28: Curves

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Nắm vững bản chất và cách sử dụng công cụ mạnh mẽ nhất trong Photoshop – **Curves**, dùng để điều chỉnh độ sáng tối (đơn kênh RGB) và cân chỉnh màu sắc (từng kênh Red, Green, Blue riêng biệt).
- **Kỹ thuật cốt lõi**: 
  - Hiểu biểu đồ Curves (trục **Input** ngang: độ sáng gốc từ Đen `0` đến Trắng `255`; trục **Output** dọc: kết quả đầu ra).
  - Sử dụng công cụ trỏ chuột (Sample) trên hình ảnh để xác định chính xác điểm trên curve cần kéo sáng hoặc tối.
  - Ứng dụng **Blend Mode: Luminosity** khi dùng Curves chỉnh sáng/tối để không làm thay đổi độ bão hòa màu sắc (Saturation).
  - Sử dụng quy tắc **Màu đối lập trong Curves (RGB)** để cân chỉnh màu sắc:
    - **Red** đối lập với **Cyan** (Xanh lục lam)
    - **Green** đối lập với **Magenta** (Hồng/Tím)
    - **Blue** đối lập với **Yellow** (Vàng)
  - Sử dụng **Layer Mask**, phím tắt `Ctrl + I` (Invert Mask) và Brush trắng mềm để khoanh vùng ánh sáng/màu sắc chính xác trên đối tượng.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:48]` — Mở công cụ Curves**:
  - **Công cụ / Menu**: Layer panel $\rightarrow$ Nhấp icon `Create new fill or adjustment layer` $\rightarrow$ Chọn **Curves...**
  - **Cấu trúc & Thứ tự Layer**: Tạo một `Curves 1` nằm phía trên layer gốc (`Background`).

- **`[01:36]` — Giải thích bản chất biểu đồ Curves**:
  - Trục ngang (`Input`): Đại diện cho giá trị điểm ảnh gốc của ảnh. Góc dưới bên trái là **Đen thuần (`0` - Đen 100%)**, góc dưới bên phải là **Trắng thuần (`255` - Trắng 100%)**.
  - Trục dọc (`Output`): Đại diện cho giá trị kết quả trả về sau khi kéo.
  - Đường chéo mặc định thể hiện trạng thái 1:1 (giữ nguyên không thay đổi).

- **`[03:32]` — Ví dụ 1: Chỉnh sáng/tối phong cảnh**:
  - **`[05:24]`**: Nhấp trực tiếp điểm trên đường curve hoặc dùng biểu tượng trỏ tay (On-image adjustment tool) nhấp vào vùng mây/núi sáng trên ảnh để Photoshop tự động đánh dấu vị trí tương ứng trên đường Curve.
  - **`[07:12]`**: Kéo điểm trên curve **xuống dưới** để làm tối vùng sáng (hoặc **lên trên** để làm sáng vùng tối).
  - **Lưu ý**: Khi kéo 1 điểm trên curve, toàn bộ dải lân cận sẽ bị uốn cong theo. Cần xác định đúng vị trí Input (vùng tối, vùng trung gian Midtones, hoặc vùng sáng Highlights).

- **`[13:42]` — Sử dụng công cụ Sample trỏ điểm chính xác**:
  - **Công cụ / Menu**: Trong bảng Properties của Curves, chọn biểu tượng ngón tay có mũi tên (On-image adjustment tool).
  - **Thao tác**: Rê chuột lên vùng cần chỉnh (ví dụ: bầu trời, ngọn núi, thân cây), Photoshop sẽ hiển thị chính xác giá trị `Input` (ví dụ `204`, `231`) trên thanh thông số.

- **`[18:56]` — Ví dụ 2: Local Adjustment (Chỉnh sửa cục bộ trên chân dung)**:
  - **Mục tiêu**: Giảm độ sáng áo mẫu để tập trung ánh sáng vào khuôn mặt (tăng độ tương phản thị giác / Drama).
  - **`[20:26]` — Thêm Layer Curves mới**: Tạo layer Curves chỉnh tối áo.
  - **`[22:52]` — Đảo ngược Layer Mask**: 
    - Phím tắt: `Ctrl + I` (đổi mask từ trắng sang đen hoàn toàn để che phủ toàn bộ hiệu ứng).
    - **`[23:02]`**: Chọn công cụ **Brush (`B`)**, chọn màu trắng, `Hardness: 0%` (Brush mềm), tô trực tiếp lên vùng áo mẫu để hiện hiệu ứng tối trên áo.
  - **`[24:23]` — Thiết lập Blend Mode nâng cao (Blend If / Underlying Layer)**:
    - **Công cụ / Menu**: Double-click vào vùng trống của layer Curves mở bảng **Layer Style**.
    - **Thao tác**: Ở phần `Underlying Layer`, giữ phím `Alt` và kéo tách thanh trượt màu trắng để hòa trộn vùng sáng mượt mà, tránh bị gắt viền.

- **`[28:30]` — Khóa kênh màu bằng Blend Mode Luminosity**:
  - **Blend Mode**: Chuyển Blend Mode của layer Curves từ `Normal` thành **`Luminosity`**.
  - **Ý nghĩa**: Chỉ tác động đến độ sáng tối (Lightness), tuyệt đối không làm thay đổi độ bão hòa hay sắc độ màu của vùng da/quần áo.

- **`[33:30]` — Ví dụ 3: Color Grading / Color Correction bằng Curves từng kênh màu (RGB Channels)**:
  - **`[34:05]` — Menu kênh màu**: Trong bảng Properties của Curves, chuyển kênh từ `RGB` sang `Red`, `Green`, hoặc `Blue`.
  - **`[38:10]` — Quy tắc đối lập màu (Cực kỳ quan trọng)**:
    - Kênh **Red**: Kéo lên $\rightarrow$ Thêm Đỏ (Red); Kéo xuống $\rightarrow$ Thêm **Cyan** (Xanh lục lam).
    - Kênh **Green**: Kéo lên $\rightarrow$ Thêm Xanh lá (Green); Kéo xuống $\rightarrow$ Thêm **Magenta** (Hồng/Tím).
    - Kênh **Blue**: Kéo lên $\rightarrow$ Thêm Xanh dương (Blue); Kéo xuống $\rightarrow$ Thêm **Yellow** (Vàng).
  - **`[44:18]` — Phối hợp Adjustment Layer bổ trợ**: Kết hợp thêm **Hue/Saturation** (`[44:18]`) để giảm nhẹ tổng thể Saturation (`-15%`) giúp bức ảnh có màu vintage/điện ảnh tự nhiên hơn.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / mất chi tiết (Clipping)**: Kéo điểm quá sâu về góc trên cùng bên trái (mức `0`) hoặc góc dưới bên phải (mức `255`) làm mất hoàn toàn chi tiết vùng Highlight và Shadow.
- **Lỗi ám màu da khi chỉnh sáng**: Khi kéo sáng kênh RGB tổng, màu da có thể bị bợt trắng hoặc ngả vàng. Cần chuyển Blend Mode sang `Luminosity` hoặc tinh chỉnh riêng kênh màu (`Red`/`Blue`).
- **Checklist trước khi chốt file**:
  - Kiểm tra nút Bật/Tắt mắt (Preview) của layer Curves để so sánh Before/After.
  - Đảm bảo Layer Mask không bị lem lấm bằng cách kiểm tra hiển thị thumbnail mask (nhấn giữ `Alt` + click vào mask để xem dạng trắng đen).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD với `ag-psd`
```python
from ag_psd import read_psd, write_psd

psd = read_psd('path_to_file.psd')

# Duyệt qua các layer tìm Adjustment Layer Curves và thiết lập Blend Mode Luminosity
for layer in psd.layers:
    if layer.name == 'Curves 1':
        layer.blend_mode = 'lumi'  # Luminosity
        # Thiết lập Layer Mask nếu có (đảo ngược mask nếu dùng Ctrl + I)
        if layer.mask:
            layer.mask.data[:] = 0  # 0 tương đương màu đen (che toàn bộ)
```

### 4.2. Xử lý Curves (Tone Mapping) bằng Python/OpenCV/NumPy
Trong Photoshop, Curves thực chất là một bảng tra cứu ánh sáng (**LUT - Look-Up Table** hoặc **Tone Curve Mapping**) 256 phần tử. Ta có thể tái tạo hoàn toàn thuật toán này bằng một mảng NumPy chuyển đổi pixel:

```python
import cv2
import numpy as np


def apply_curves_channel(img_channel, points):
  """Áp dụng curves cho một kênh màu dựa trên các điểm điều khiển (Control Points).

  points: danh sách các tuple dạng [(x0, y0), (x1, y1), ...] trong khoảng [0, 255]
  """
  # Tạo đường cong nội suy Cubic Spline hoặc Linear Interpolation qua các điểm
  x = [p[0] for p in points]
  y = [p[1] for p in points]

  # Tạo bảng ánh xạ 256 giá trị (LUT)
  lookup_table = np.interp(np.arange(256), x, y).astype(np.uint8)

  # Áp dụng LUT lên kênh ảnh
  return cv2.LUT(img_channel, lookup_table)


# Ví dụ chỉnh sáng/tối tổng thể (RGB / Luminosity channel)
image = cv2.imread('image.jpg')

# Tách kênh hoặc chuyển sang không gian màu LAB để giữ nguyên màu sắc (tương đương Blend Mode Luminosity)
lab = cv2.cvtColor(image, cv2.COLOR_BGR2Lab)
l, a, b = cv2.split(lab)

# Định nghĩa các điểm uốn cong curves cho kênh L (Lightness)
# Ví dụ: Kéo nhẹ vùng sáng xuống (Shadows giữ nguyên, Highlights giảm)
control_points = [(0, 0), (128, 115), (255, 230)]
l_adjusted = apply_curves_channel(l, control_points)

# Gộp kênh và chuyển đổi ngược về BGR
lab_merged = cv2.merge((l_adjusted, a, b))
output_image = cv2.cvtColor(lab_merged, cv2.COLOR_Lab2BGR)

cv2.imwrite('output_curves.jpg', output_image)
```

### 4.3. Giới hạn khi tự động hóa so với Photoshop
- **Curve Interpolation**: Thuật toán nội suy đường cong của Photoshop sử dụng Smooth Cubic Spline độc quyền, khi chuyển sang Python (`np.interp`) cần dùng phương pháp nội suy bậc cao (`scipy.interpolate.CubicSpline`) để đạt độ mượt chính xác tuyệt đối như Photoshop.
- **Blend If / Underlying Layer**: Việc tính toán hòa trộn kênh pixel dựa trên `Underlying Layer` đòi hỏi các toán tử mặt nạ alpha phức tạp trên không gian màu nổi (`float32`), cần tối ưu hóa bằng Vectorization qua NumPy.
