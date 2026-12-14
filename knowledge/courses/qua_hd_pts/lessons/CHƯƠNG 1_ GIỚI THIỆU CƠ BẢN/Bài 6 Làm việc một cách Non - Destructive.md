# Bài 6 Làm việc một cách Non - Destructive

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu rõ khái niệm và tầm quan trọng của phương pháp làm việc không phá hủy (`Non-Destructive`) trong Photoshop, giúp bảo toàn trạng thái gốc của hình ảnh và dễ dàng chỉnh sửa lại bất cứ lúc nào mà không bị phụ thuộc vào lệnh `Ctrl + Z`.
- **Kỹ thuật cốt lõi**:
  - So sánh giữa thao tác Destructive (dùng công cụ Eraser xóa trực tiếp pixel trên layer) và Non-Destructive (sử dụng **Layer Mask** kết hợp Brush).
  - So sánh trực tiếp thao tác áp dụng Filter trực tiếp lên layer thông thường và áp dụng qua **Smart Object** (`Convert to Smart Object` + `Smart Filters`).
  - Nắm vững 3 tiêu chí cốt lõi của Non-Destructive:
    1. Luôn giữ được trạng thái góc ban đầu của bất kì yếu tố nào trong thiết kế.
    2. Có thể thay đổi thuộc tính bất cứ lúc nào trong quá trình thiết kế.
    3. Không bị phụ thuộc vào lệnh `Ctrl + Z`.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Nội dung**: Giới thiệu về phong cách làm việc `Non-Destructive` (Không mang tính phá hủy) – một workflow cực kỳ quan trọng và bắt buộc phải biết khi làm việc với Photoshop.

- **`[00:25]` — Phân tích khái niệm Destructive (Mang tính phá hủy)**:
  - **Công cụ / Menu**: Eraser Tool (`E`)
  - **Thao tác**: Dùng cục tẩy xóa trực tiếp trên layer chứa pixel ảnh gốc.
  - **Ghi chú từ giảng viên**: Khi dùng công cụ Eraser xóa, các ô pixel tại vùng bị xóa sẽ mất vĩnh viễn (biến thành trong suốt), không thể khôi phục lại trừ khi bấm `Ctrl + Z` ngay lúc đó. Nếu tiếp tục làm các bước khác hàng trăm bước rồi mới phát hiện muốn lấy lại phần đã xóa thì không thể khôi phục được nữa.

- **`[01:21]` — Giới thiệu giải pháp Non-Destructive với Layer Mask**:
  - **Công cụ / Menu**: Layer Mask (`Add layer mask` ở đáy bảng Layers) kết hợp Brush Tool (`B`).
  - **Thao tác**: Thay vì dùng Eraser xóa trực tiếp, ta dùng Layer Mask. Sơn màu đen (`#000000`) trên mặt nạ để ẩn pixel, sơn màu trắng (`#FFFFFF`) để hiển thị lại pixel.
  - **Ghi chú từ giảng viên**: 
    - Không làm thay đổi trực tiếp pixel của layer gốc.
    - Có thể quay lại chỉnh sửa (tô thêm hoặc xóa bớt phần ẩn/hiện) bất cứ lúc nào trong quá trình thiết kế.

- **`[02:38]` — Ví dụ thứ hai về Non-Destructive với Smart Object**:
  - **Công cụ / Menu**: 
    - `Filter` -> `Blur` -> `Gaussian Blur`
    - Chuột phải vào Layer -> `Convert to Smart Object`
  - **Thông số chính xác**: Điều chỉnh độ mờ (`Radius`) tùy ý trong hộp thoại Gaussian Blur.
  - **Ghi chú từ giảng viên**: 
    - Nếu áp dụng Gaussian Blur trực tiếp lên layer thường (`Layer 0`), hiệu ứng sẽ được bake chết vào layer, không thể sửa lại độ mờ hay tắt hiệu ứng sau khi làm các bước tiếp theo.
    - Khi chuyển layer thành **Smart Object**, Photoshop tạo ra một **Smart Filters** riêng biệt trên bảng Layers. Ta có thể double-click vào `Gaussian Blur` trong Smart Filters bất cứ lúc nào để chỉnh lại thông số `Radius` hoặc ẩn/hiện hiệu ứng mà không làm hỏng file gốc.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Dấu hiệu nhận biết làm sai**:
  - Làm việc trực tiếp trên layer Raster (chưa convert Smart Object) khi áp dụng các lệnh Filter hoặc Adjustment dài hạn.
  - Dùng công cụ xóa trực tiếp (Eraser, Quick Selection cắt bỏ phần thừa thay vì dùng Mask).
- **Checklist kiểm tra trước khi chốt file**:
  - Tất cả các layer quan trọng đã được `Convert to Smart Object` chưa?
  - Các thao tác cắt ghép, che khuất đã sử dụng **Layer Mask** hoặc **Vector Mask** chưa?
  - Có thể thay đổi thông số hiệu ứng (Blur, Color Adjustment) ngay lúc này mà không cần Undo lại từ đầu không?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc và ghi cấu trúc PSD bằng `ag-psd`
Để giữ vững tính chất Non-Destructive khi code tự động hóa bằng Python, cần thao tác chính xác với cấu trúc file PSD:
- **Smart Object**: `ag-psd` lưu trữ Smart Object dưới dạng embedded file (dữ liệu ảnh nhúng). Khi code tự động hóa, nếu cần áp dụng filter có thể thao tác trực tiếp trên mảng numpy của layer hoặc tạo layer điều chỉnh (Adjustment Layer / Smart Filter equivalent).
- **Layer Mask**: Lưu trữ dưới dạng trường `mask` trong cấu trúc layer của `ag-psd` (chứa `left`, `top`, `right`, `bottom`, và mảng `data` grayscale biểu diễn độ trong suốt từ `0` đến `255`).

### 4.2. Xử lý ảnh tương đương bằng Python (`cv2`, `numpy`, `PIL`)

#### Tái tạo thao tác Layer Mask (Alpha Masking / Composite)
Trong Python, thao tác che mặt nạ (Masking) không phá hủy pixel gốc được thực hiện bằng cách áp dụng mảng alpha (hoặc mask 1 kênh) lên ảnh gốc:
```python
import cv2
import numpy as np

# Đọc ảnh gốc (BGR)
img = cv2.imread('cat_pixel.png', cv2.IMREAD_UNCHANGED)

# Tạo mask trắng/đen (255: giữ nguyên, 0: ẩn) tương ứng với Layer Mask trong Photoshop
# Kích thước mask trùng với kích thước ảnh
mask = np.ones(img.shape[:2], dtype=np.uint8) * 255
# Ví dụ khoét một vùng trên mask (tương đương sơn đen bằng Brush)
cv2.circle(mask, (100, 100), 50, 0, -1)

# Chuyển mask về dạng float [0, 1]
mask_float = mask.astype(float) / 255.0

# Nếu ảnh có kênh Alpha, kết hợp mask gốc với mask mới
if img.shape[2] == 4:
  b, g, r, a = cv2.split(img)
  a_new = (a.astype(float) / 255.0 * mask_float * 255).astype(np.uint8)
  img_masked = cv2.merge([b, g, r, a_new])
else:
  # Thêm kênh Alpha nếu ảnh gốc chỉ có BGR
  b, g, r = cv2.split(img)
  a_new = (mask_float * 255).astype(np.uint8)
  img_masked = cv2.merge([b, g, r, a_new])

cv2.imwrite('non_destructive_masked.png', img_masked)
```

#### Tái tạo thao tác Smart Filter (Gaussian Blur giữ nguyên gốc)
```python
# Đọc ảnh gốc và lưu giữ bản sao để không bị mất dữ liệu pixel gốc
original_img = cv2.imread('bear.jpg')

# Áp dụng Gaussian Blur (tương đương Smart Filter) với bán kính tùy chỉnh (ví dụ ksize = 31)
# Việc giữ nguyên original_img giúp ta luôn có thể thay đổi kernel size hoặc bỏ qua bước blur bất cứ lúc nào
blurred_img = cv2.GaussianBlur(original_img, (31, 31), 0)

# Lưu kết quả
cv2.imwrite('smart_filter_gaussian.jpg', blurred_img)
```

### 4.3. Lưu ý quan trọng khi tự động hóa
- **Lưu file định dạng `.psd`**: Khi lưu file bằng các thư viện Python, luôn giữ nguyên cấu trúc phân tầng layer và mảng mask thay vì flatten (`cv2.imwrite`) để đảm bảo tính Non-Destructive cho người dùng Photoshop chỉnh sửa tiếp theo.
