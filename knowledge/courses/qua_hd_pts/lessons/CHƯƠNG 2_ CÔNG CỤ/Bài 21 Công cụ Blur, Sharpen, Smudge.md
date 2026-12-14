# Bài 21: Công cụ Blur, Sharpen, Smudge

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu bản chất và hạn chế của các công cụ chỉnh sửa thủ công trực tiếp (`Blur Tool`, `Sharpen Tool`, `Smudge Tool`) trên Photoshop, đồng thời nắm vững các giải pháp nâng cao/tối ưu chuyên nghiệp thay thế (như **Field Blur**, **Smart Sharpen**, **Liquify** kết hợp **Layer Mask** và **Sample All Layers**).
- **Kỹ thuật cốt lõi**:
  - Không phá hủy ảnh gốc (Non-destructive editing) bằng cách tạo Layer mới hoặc **Smart Object** trước khi áp dụng bộ lọc (Filter).
  - Sử dụng tùy chọn **Sample All Layers** để hút dữ liệu từ layer dưới mà không làm hỏng layer trống bên trên.
  - Kiểm soát các thông số Blur (`Field Blur`), Sharpen (`Amount`, `Radius`, `Reduce Noise`, `Remove Lens Blur`) và Smudge kết hợp Layer Mask tách nền.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu tổng quan 3 công cụ chính**:
  - **Blur Tool**: Công cụ làm mờ cục bộ.
  - **Sharpen Tool**: Công cụ làm nét cục bộ.
  - **Smudge Tool**: Công cụ làm nhè hoặc kéo giãn vùng ảnh.
  - **Lưu ý từ giảng viên**: Hạn chế dùng trực tiếp trên layer gốc do mang tính phá hủy ảnh (destructive) và khó điều chỉnh lại cường độ; Photoshop cung cấp các giải pháp tối ưu và chuyên nghiệp hơn.

- **`[01:02]` — Thao tác với Blur Tool (Cách làm truyền thống)**:
  - **Công cụ / Menu**: `Blur Tool` (Phím tắt: `R` hoặc nằm chung nhóm với Sharpen/Smudge).
  - **Thao tác**: Tô trực tiếp lên vùng cần làm mờ (ví dụ lỗ tai mẫu).
  - **Nhược điểm**: Tô trực tiếp vào ảnh gốc `Background` sẽ không thể điều chỉnh lại độ mạnh nhẹ hoặc xóa đi nếu vẽ lỗi (trừ khi dùng `Ctrl+Z` giới hạn bước). Nếu tạo Layer mới trống và tô lên sẽ **không có tác dụng** vì layer trống không có pixel mẫu.

- **`[03:00]` — Khắc phục Blur Tool bằng tùy chọn Sample All Layers**:
  - **Thao tác**: Tạo Layer mới (`Layer 1`).
  - **Thanh Options**: Tích chọn `Sample All Layers`.
  - **Thông số chính xác**: 
    - `Strength`: `50%` (có thể giảm xuống `20-30%` để mờ nhẹ nhàng, tự nhiên hơn).
  - **Ghi chú**: Giúp lấy mẫu pixel từ layer bên dưới (`Background`) để làm mờ lên Layer mới, giúp thao tác không phá hủy ảnh gốc.

- **`[04:09]` — Giải pháp tối ưu thay thế Blur Tool (Field Blur Gallery)**:
  - **Chuẩn bị**: Chuột phải vào Layer ảnh chọn `Convert to Smart Object`.
  - **Menu**: `Filter` -> `Blur Gallery` -> `Field Blur`.
  - **Thao tác**: 
    - Kéo thả các điểm neo (Pin) để định vị vùng cần mờ.
    - Thanh điều chỉnh cường độ (`Blur`: tăng giảm bán kính pixel mờ, ví dụ `15px` đến `120px`).
    - Chấm nhiều điểm pin khác nhau và đặt cường độ mờ về `0` cho các vùng cần giữ nét sắc (ví dụ: mắt, mũi, miệng), đặt cường độ cao hơn cho nền hoặc phụ kiện (tóc, tai, vai).
  - **Ghi chú**: Cho phép chỉnh sửa lại thông số bất cứ lúc nào bằng cách double-click vào `Smart Filters` -> `Blur Gallery` trong bảng Layers.

- **`[07:34]` — Thao tác với Sharpen Tool và nhược điểm**:
  - **Công cụ / Menu**: `Sharpen Tool`.
  - **Nhược điểm**: Nếu tô trực tiếp hoặc dùng quá tay sẽ dễ xuất hiện hạt nhiễu (noise) và lộ lỗi hiển thị giả tạo (giống răng cưa/hạt ảnh bị vỡ), làm ảnh mất tự nhiên.

- **`[09:05]` — Giải pháp tối ưu thay thế Sharpen Tool (Smart Sharpen)**:
  - **Chuẩn bị**: Convert Layer thành `Smart Object`.
  - **Menu**: `Filter` -> `Sharpen` -> `Smart Sharpen`.
  - **Bảng thông số**:
    - `Amount`: Điều chỉnh cường độ nét (ví dụ: `200%` - `250%`).
    - `Radius`: Tầm ảnh hưởng vùng biên nét (ví dụ: `3.0px` - `5.0px`, tăng vừa phải để tránh giả tạo).
    - `Reduce Noise`: Khử nhiễu phát sinh do tăng độ nét (ví dụ: `18%` - `50%` tùy chất lượng ảnh).
    - `Remove`: Chọn `Lens Blur` (nếu ảnh bị mờ do quang học ống kính) hoặc `Motion Blur` (nếu ảnh bị mờ do chuyển động rung tay).
  - **Ghi chú**: Tính năng Preview giúp xem trước kết quả thời gian thực; có thể tắt/mở hộp kiểm `Preview` để so sánh Before/After.

- **`[12:35]` — Thao tác với Smudge Tool & Giải pháp thay thế Liquify**:
  - **Công cụ / Menu**: `Smudge Tool` (Dùng để kéo giãn, làm nhè, phồng các chi tiết như tóc, cơ thể).
  - **Hạn chế**: Công cụ Smudge vừa làm phồng vừa làm nhè mờ chi tiết, dẫn đến bết hình.
  - **Giải pháp chuyên nghiệp**: Sử dụng bộ lọc `Liquify` (`Filter` -> `Liquify` hoặc `Shift + Ctrl + X`) với công cụ `Forward Warp Tool` để đẩy phồng/bóp gọn biên dạng tóc hoặc cơ thể một cách tự nhiên mà không làm mờ vỡ pixel.

- **`[15:48]` — Ứng dụng kết hợp Blur/Smudge xử lý viền Mask tách nền**:
  - **Bối cảnh**: Ảnh tách nền bằng `Select Subject` tạo Layer Mask để lại viền răng cưa, sắc cạnh hoặc thô cứng ở phần cổ, áo, tóc.
  - **Thực hiện**:
    1. Tạo Layer mới nằm trên layer mask, bật `Sample All Layers`.
    2. Dùng **Blur Tool** (`Strength` ~ `30%`) tô nhẹ lên các đường viền răng cưa để làm mềm chuyển tiếp giữa chủ thể và vùng trong suốt.
    3. Dùng **Smudge Tool** (`Strength` ~ `30-50%`) đẩy các phần râu, tóc hoặc rìa áo bị lõm/lồi cho ôm sát và tự nhiên hơn.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / lộ viền**: Dùng `Blur Tool` hoặc `Sharpen Tool` với `Strength` 100% tô trực tiếp lên ảnh gốc.
  - *Khắc phục*: Luôn sử dụng `Smart Object` kết hợp `Smart Filters` hoặc tạo layer trung gian tích chọn `Sample All Layers` với cường độ (`Strength`) thấp (`20% - 40%`).
- **Lỗi tăng nét quá đà (Over-sharpening)**: Ảnh xuất hiện nhiều hạt trắng li ti (noise) vùng biên.
  - *Khắc phục*: Tăng thông số `Reduce Noise` trong bảng `Smart Sharpen` hoặc hạ thấp `Radius`.
- **Checklist kiểm tra trước khi chốt file**:
  - Đã convert Smart Object trước khi dùng Filter chưa?
  - Cường độ Blur/Sharpen đã hài hòa với tổng thể ảnh chưa (so sánh qua lại Before/After bằng biểu tượng con mắt Layer)?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Đọc cấu trúc PSD và xử lý Smart Filters / Layer Mask (`ag-psd`)
```python
import ag_psd
import cv2
import numpy as np

# Đọc file PSD
psd = ag_psd.read_psd('path_to_file.psd')

# Duyệt qua các layer để tìm layer mask hoặc layer hiệu ứng
for layer in psd.layers:
  if layer.name == 'Layer_Mask_Target':
    # Trích xuất alpha channel / layer mask
    mask = layer.mask
    image_data = layer.top_image  # Lấy pixel data của layer
```

### Xử lý kỹ thuật tương đương bằng Python (`OpenCV / NumPy`)

1. **Mô phỏng Blur Tool / Field Blur (Làm mờ cục bộ vùng chọn hoặc toàn ảnh)**:
```python
# Làm mờ toàn ảnh bằng GaussianBlur (tương đương Field Blur bán kính lớn)
blurred_image = cv2.GaussianBlur(image, (51, 51), 0)

# Nếu chỉ làm mờ cục bộ theo Mask (ví dụ: làm mềm viền tách nền)
# mask: ảnh grayscale 0-255 xác định vùng cần làm mờ
alpha = mask.astype(float) / 255.0
alpha = np.stack([alpha, alpha, alpha], axis=-1)

blended_edge = (image * (1 - alpha) + blurred_image * alpha).astype(np.uint8)
```

2. **Mô phỏng Sharpen / Smart Sharpen (Lọc tăng cường độ nét Unsharp Mask)**:
```python
# Tái tạo thuật toán Smart Sharpen / Unsharp Mask bằng OpenCV
# Công thức: Image + (Image - Blurred) * amount
gaussian = cv2.GaussianBlur(image, (0, 0), sigmaX=3.0)
sharpened = cv2.addWeighted(image, 1.5, gaussian, -0.5, 0)

# Khử nhiễu (Reduce Noise) bằng Fast Nl Means Denoising
sharpened_denoised = cv2.fastNlMeansDenoisingColored(sharpened, None, h=10, hColor=10, templateWindowSize=7, searchWindowSize=21)
```

3. **Mô phỏng Smudge Tool (Làm nhè/kéo giãn pixel)**:
```python
# Sử dụng phép biến đổi không gian (Remap / Elastic Distortion / Motion Blur định hướng cục bộ)
# Trong Python thuần, Smudge tương đương việc trộn pixel lân cận theo vector chuyển động trỏ chuột.
# Có thể xấp xỉ bằng thuật toán nội suy cục bộ hoặc Vector Field Warp (ví dụ qua thư viện scikit-image hoặc OpenCV remap).
```

### Lưu ý khi tự động hóa:
- Thao tác kéo giãn thủ công của **Smudge** hoặc **Liquify** khó tự động hóa hoàn toàn bằng code tĩnh trừ khi áp dụng AI-based Face Warping / Mesh Deformation (ví dụ: MediaPipe + Thin Plate Spline).
- Các bộ lọc `Field Blur` và `Smart Sharpen` trên Photoshop có thể tái lập tương đối chính xác bằng kết hợp `cv2.GaussianBlur`, `cv2.addWeighted` (Unsharp Mask) và thuật toán khử nhiễu ảnh trong OpenCV.
