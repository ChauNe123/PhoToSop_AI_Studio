Dưới đây là tài liệu chi tiết về kỹ thuật Photoshop trong bài học **Bài 29: Hue - Saturation - Lightness**, được biên soạn chuẩn xác phục vụ cho cả thiết kế thủ công lẫn phát triển pipeline tự động hóa bằng Python.

---

# BÀI 29: HUE - SATURATION - LIGHTNESS

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu bản chất và cách vận hành của ba thành phần cơ bản của màu sắc trong Photoshop: **Hue** (Màu sắc/Sắc độ), **Saturation** (Độ bão hòa/Cường độ màu) và **Lightness** (Độ sáng).
- **Kỹ thuật cốt lõi**:
  - Phân tích không gian màu HSB/HSL thông qua công cụ `Color Picker` và `Hue/Saturation Adjustment Layer`.
  - Sử dụng công cụ chọn dải màu (Targeted Adjustment Tool / Eyedropper trong bảng Hue/Sat) để khoanh vùng và biến đổi màu sắc cục bộ (khoác màu áo mới, đổi màu phụ kiện/chi tiết ảnh).
  - Kết hợp **Layer Mask** và **Curves** để tối ưu hóa độ tương phản, làm nổi bật chủ thể mà không ảnh hưởng toàn cục.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Giới thiệu tổng quan bài học**:
  - **Mục đích**: Làm quen với công cụ điều chỉnh màu sắc chuyên sâu thứ hai sau Curves (Bài 28). Giải thích lý do vì sao cần học `Hue/Saturation` dù Curves cũng có khả năng chỉnh màu.

- **`01:13` — Phân tích 3 thành phần cơ bản của màu sắc**:
  - **Công cụ / Menu**: Bật `Color Picker` bằng cách double-click vào ô Foreground/Background màu.
  - **Ghi chú từ giảng viên**: Mọi màu sắc trên thế giới đều cấu thành từ 3 giá trị:
    1. **Hue**: Định nghĩa vật thể là màu gì (Đỏ, Cam, Vàng, Xanh lá, Xanh dương, Tím...).
    2. **Saturation**: Cường độ đậm nhạt/độ tinh khiết của màu (Càng cao càng chói, giảm dần về 0 sẽ biến thành màu xám trung tính).
    3. **Lightness / Brightness**: Độ sáng tối của màu (Tăng sáng cộng thêm màu trắng, giảm tối cộng thêm màu đen).

- **`12:12` — Thao tác chỉnh Hue/Saturation thủ công trên Layer**:
  - **Công cụ / Menu**: `Image > Adjustments > Hue/Saturation` (Phím tắt: `Ctrl + U` / `Cmd + U`).
  - **Thông số chính xác**:
    - **Master / Channels**: Dùng để chỉnh toàn cục hoặc chọn kênh màu riêng biệt (`Reds`, `Yellows`, `Greens`, `Cyans`, `Blues`, `Magentas`).
    - **Hue Slider**: Trượt qua lại để đổi vòng tròn màu (`-180` đến `+180`).
    - **Saturation Slider**: Điều chỉnh cường độ màu (`-100` đến `+100`).
    - **Lightness Slider**: Điều chỉnh độ sáng tối (`-100` đến `+100`).

- **`15:57` — Ứng dụng 1: Color Grading & Tăng sức sống cho ảnh phong cảnh**:
  - **Thao tác**:
    1. Thêm Adjustment Layer: Bấm biểu tượng nửa đen nửa trắng dưới bảng Layers > `Hue/Saturation`.
    2. Tăng `Saturation` tổng thể lên khoảng `+30` để màu sắc bức ảnh tươi tắn, rực rỡ hơn.
    3. Kết hợp thêm `Curves` (`Image > Adjustments > Curves` hoặc Layer Mask) để đẩy sáng vùng **Highlight** (mây, đỉnh núi tuyết) và làm sâu vùng **Shadow** (thân cây, bụi cỏ) nhằm tăng độ tương phản (Contrast).
  - **Ghi chú**: Sử dụng `Smart Filters` hoặc thao tác trực tiếp trên Adjustment Layer kèm **Layer Mask** (phím tắt `Ctrl + I` để đảo ngược mặt nạ từ trắng sang đen, dùng cọ `Brush` màu trắng tô vùng cần tác động).

- **`25:49` — Ứng dụng 2: Đổi màu trang phục (Vest nam)**:
  - **Công cụ / Menu**: `Layer > New Adjustment Layer > Hue/Saturation`.
  - **Thao tác**:
    - Sử dụng công cụ **Hand Tool / Eyedropper có dấu cộng (+) / trừ (-)** trong bảng Hue/Sat để click chọn chính xác vùng màu áo cần đổi (ví dụ: Màu xanh dương).
    - Mở rộng thanh trượt giới hạn màu (Color Range Slider ở dưới bảng điều khiển) để bao quát hết các sắc độ đậm nhạt của vùng áo.
    - Kéo thanh `Hue` để đổi màu áo sang tím, xanh lá hoặc đỏ theo ý muốn; kéo `Saturation` và `Lightness` để cân bằng độ sáng tối.

- **`29:52` — Ứng dụng 3: Xử lý vùng chọn màu phức tạp trên động vật (Cá cảnh)**:
  - **Thao tác**: Chọn kênh màu cụ thể (`Yellows` hoặc `Reds`), tinh chỉnh dải thanh trượt (Color Ramp) phía dưới bằng cách kéo các mốc giới hạn (Fuzziness/Range) để tránh làm ảnh hưởng đến nền (Background) hoặc các vùng màu lân cận.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / Noise quá mức**: Kéo thanh `Saturation` quá cao (> +50) sẽ làm xuất hiện các hạt nhiễu màu (color noise) và vỡ hạt ở vùng chuyển sắc.
- **Lỗi lem màu sang vùng da/nền**: Khi chọn dải màu hẹp mà không mở rộng thanh `Color Ramp` hoặc không dùng Layer Mask che chắn kỹ, màu mới sẽ bị loang ra các vùng xung quanh.
- **Checklist trước khi chốt file**:
  - Bật/tắt mắt (Eyeball icon) của Adjustment Layer để so sánh `Before / After`.
  - Kiểm tra các vùng viền ranh giới (Edges) giữa đối tượng đổi màu và nền xem có bị lộ vệt cắt hay ám màu không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là mã nguồn Python mẫu sử dụng thư viện `ag-psd` để đọc/ghi cấu trúc file PSD và `OpenCV`/`NumPy` để thực hiện phép biến đổi màu sắc tương đương không gian HSL/HSV.

### 4.1. Đọc/Ghi cấu trúc Layer và Adjustment bằng `ag-psd`
```python
import numpy as np
from ag_psd import read_psd, write_psd

# Đọc file PSD có chứa Hue/Saturation và Curves layer
psd = read_psd("input.psd")

# Duyệt qua các layer để tìm và chỉnh sửa thông số Hue/Saturation
for layer in psd.layers:
    if layer.name == "Hue/Saturation 1":
        # ag-psd cho phép trích xuất hoặc ghi đè thông số adjustment nếu hỗ trợ, 
        # hoặc ta can thiệp trực tiếp vào pixel data thông qua layer.canvas
        pass
```

### 4.2. Xử lý màu sắc tương đương Hue/Saturation bằng OpenCV (`cv2`)
Để thay đổi Hue, Saturation và Lightness của một vùng ảnh được định nghĩa bởi một Mask trong Python:

```python
import cv2
import numpy as np


def adjust_hue_saturation_lightness(
    image_bgr, mask, hue_shift=0, sat_scale=1.0, light_scale=1.0
):
    """Chỉnh sửa Hue, Saturation, Lightness cho vùng ảnh được chỉ định bởi mask.

    :param image_bgr: Ảnh gốc định dạng BGR (OpenCV)
    :param mask: Binary mask (0 hoặc 255) xác định vùng cần đổi màu
    :param hue_shift: Độ dịch chuyển Hue (-180 đến 180 trong OpenCV)
    :param sat_scale: Hệ số nhân độ bão hòa (1.0 là giữ nguyên)
    :param light_scale: Hệ số nhân độ sáng (1.0 là giữ nguyên)
    """
    # Chuyển đổi từ BGR sang không gian màu HLS (Hue, Lightness, Saturation)
    hls = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HLS).astype(np.float32)

    h, l, s = cv2.split(hls)

    # Xử lý Hue (OpenCV lưu H từ 0-180 tương ứng 0-360 độ)
    if hue_shift != 0:
        h = (h + hue_shift / 2.0) % 180

    # Xử lý Saturation và Lightness
    s = np.clip(s * sat_scale, 0, 255)
    l = np.clip(l * light_scale, 0, 255)

    # Gộp kênh và chuyển về BGR
    adjusted_hls = cv2.merge([h, l, s])
    adjusted_bgr = cv2.cvtColor(
        adjusted_hls.astype(np.uint8), cv2.COLOR_HLS2BGR
    )

    # Áp dụng mask để chỉ thay đổi vùng chọn, giữ nguyên phần còn lại
    mask_3ch = cv2.merge([mask, mask, mask]) / 255.0
    output = (
        image_bgr * (1.0 - mask_3ch) + adjusted_bgr * mask_3ch
    ).astype(np.uint8)

    return output


# Ví dụ sử dụng:
# img = cv2.imread('wedding.jpg')
# # Tạo một mặt nạ giả lập vùng áo vest (ví dụ dựa trên ngưỡng màu xanh)
# hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
# lower_blue = np.array([90, 50, 50])
# upper_blue = np.array([130, 255, 255])
# mask = cv2.inRange(hsv, lower_blue, upper_blue)
#
# result = adjust_hue_saturation_lightness(img, mask, hue_shift=40, sat_scale=1.2, light_scale=1.0)
# cv2.imwrite('output_vest.jpg', result)
```

### 4.3. Lưu ý kỹ thuật khi tự động hóa:
- **Phạm vi giá trị Hue**: Trong Photoshop, thanh Hue tính từ `-180°` đến `+180°`. Trong OpenCV (`cv2.COLOR_BGR2HLS`), kênh Hue chỉ nằm trong khoảng `[0, 180]`, do đó cần chia đôi giá trị `hue_shift` khi áp dụng (`hue_shift / 2.0`).
- **Smooth Mask / Feathering**: Khi tạo mask tự động bằng ngưỡng màu (Color Thresholding), bắt buộc phải áp dụng bộ lọc `cv2.GaussianBlur` hoặc Feather Mask để tạo độ mềm mại cho viền, tránh hiện tượng răng cưa hoặc lộ viền cứng khi ghép ảnh.
