Dưới đây là tài liệu chi tiết chuẩn kỹ thuật Photoshop và Computer Vision được biên soạn từ nội dung bài học **Bài 40: Retouch Răng**:

---

# Bài 40: Retouch Răng

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Xử lý làm trắng và đều màu răng cho mẫu ảnh chân dung, khắc phục răng ố vàng hoặc màu sắc không đồng đều mà vẫn giữ được độ tự nhiên, không ảnh hưởng đến vùng da xung quanh.
- **Kỹ thuật cốt lõi**: 
  - Sử dụng Adjustment Layer `Hue/Saturation` nhắm vào kênh màu vàng (`Yellows`), kết hợp với Layer Mask đảo ngược (`Ctrl + I`) và dùng cọ `Brush` trắng để tô cục bộ lên răng.
  - Kỹ thuật `Dodge and Burn` (tạo Layer mới blend mode `Soft Light`, dùng cọ trắng với `Flow` nhỏ) để cân bằng độ sáng tối, làm đều màu các vùng răng có mảng tối/sáng bất thường.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:48]` — Bước 1: Xác định vùng răng và tạo Adjustment Layer Hue/Saturation**
  - **Công cụ / Menu**: Panel Layers -> Click icon Create new fill or adjustment layer -> Chọn `Hue/Saturation`.
  - **Thao tác**: Chọn biểu tượng Sample Image (bàn tay có ngón trỏ) trong bảng Properties của Hue/Saturation, click vào vùng răng bị ố vàng. Photoshop sẽ tự nhận diện khoảng màu (thường là `Yellows`).
  - **Mẹo giảng viên**: Kéo `Hue` và `Saturation` lên mức tối đa (`+180`) và thu hẹp/mở rộng thanh trượt phạm vi màu (Range) ở dưới để xác định chính xác vùng răng được khoanh vùng (hiển thị màu xanh/vàng chói). Sau khi xác định xong, trả `Hue` và `Saturation` về `0`.

- **`[02:07]` — Bước 2: Giảm Saturation và tinh chỉnh độ sáng (Lightness)**
  - **Thông số chính xác**: 
    - `Hue`: `0`
    - `Saturation`: Kéo giảm xuống (ví dụ `-45` đến `-70` tùy mức độ ố vàng).
    - `Lightness`: Tăng nhẹ (ví dụ `+15` đến `+30`) nếu muốn răng sáng hơn nữa.
  - **Ghi chú từ giảng viên**: Thao tác này sẽ làm mất màu vàng (khử sắc vàng) và làm trắng răng trực tiếp trên toàn bộ ảnh.

- **`[03:45]` — Bước 3: Đảo ngược Layer Mask và tô cục bộ bằng Brush**
  - **Phím tắt**: `Ctrl + I` (trên Layer Mask của Hue/Saturation để chuyển mask từ trắng sang đen, ẩn toàn bộ hiệu ứng).
  - **Công cụ / Menu**: Cọ vẽ `Brush` (`B`).
  - **Thông số chính xác**: 
    - Màu cọ: Trắng (`#FFFFFF`).
    - `Hardness`: `0%` (cọ mềm).
    - `Opacity`: `100%`.
    - `Flow`: `45%` - `50%`.
  - **Thao tác**: Dùng `Brush` trắng tô trực tiếp lên bề mặt răng trên khung hình để hiển thị hiệu ứng làm trắng. Nếu tô lẹm ra nướu hoặc môi, đổi cọ sang màu đen (`#000000`) để xóa bớt.

- **`[07:18]` — Bước 4: Kỹ thuật Dodge & Burn cân bằng vùng tối trên răng (đối với răng không đều màu)**
  - **Cấu trúc & Thứ tự Layer**: Tạo Layer mới (`Layer 1`) nằm trên cùng.
  - **Blend Mode & Opacity**: Chuyển Blend Mode của `Layer 1` thành `Soft Light`, `Opacity 100%`.
  - **Thông số chính xác**: 
    - Công cụ: `Brush` (`B`), màu trắng (`#FFFFFF`).
    - `Flow`: `2%` - `5%` (rất nhẹ để kiểm soát chi tiết).
  - **Thao tác**: Tô lên các khe/kẽ răng hoặc vùng bị tối màu để làm sáng đều toàn bộ hàm răng, khắc phục tình trạng màu sắc răng không đồng nhất.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi thường gặp**: 
  - Làm răng quá trắng (trắng bệch, giống răng sứ giả) gây mất tự nhiên. Phải kiểm tra lại thanh `Lightness` hoặc giảm `Opacity` của adjustment layer.
  - Tô lẹm ra phần môi, nướu hoặc da mặt (do quên đảo ngược Mask bằng `Ctrl + I`).
- **Checklist trước khi chốt file**:
  - Bật/tắt mắt layer trước/sau (`Before / After`) để kiểm tra độ chân thực.
  - Phóng to 100-200% kiểm tra viền răng tiếp giáp với nướu xem có bị quang phổ màu xanh/vàng lạ do chọn sai dải màu trong Hue/Saturation hay không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tự động hóa quy trình làm trắng răng này bằng Python, bạn có thể kết hợp thư viện `ag-psd` để đọc/ghi file PSD và `OpenCV` + `NumPy` để xử lý không gian màu và mask:

### 4.1. Đọc/Ghi cấu trúc PSD bằng `ag-psd`
```python
import agpsd
from PIL import Image
import cv2
import numpy as np

# Đọc file PSD
psd = agpsd.read_psd('input.psd')

# Tạo Hue/Saturation Adjustment Layer (hoặc mô phỏng logic tương đương qua OpenCV)
```

### 4.2. Xử lý logic làm trắng răng bằng Python / OpenCV
```python
def whiten_teeth(image_bgr, mask, sat_decrease=0.6, lightness_increase=20):
    """
    image_bgr: Ảnh gốc BGR
    mask: Ảnh grayscale (0-255) khoanh vùng răng (được tạo thủ công hoặc qua mô hình AI segmentation như MediaPipe/Face Parsing)
    """
    # Chuyển sang không gian màu HSV để dễ chỉnh Saturation và Value (Lightness)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    
    # Chuẩn hóa mask về dải [0, 1]
    norm_mask = mask.astype(np.float32) / 255.0
    
    # Giảm Saturation (kênh S) tại vùng có mask
    hsv[:, :, 1] = hsv[:, :, 1] * (1.0 - sat_decrease * norm_mask)
    
    # Tăng Value/Lightness (kênh V) tại vùng có mask
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] + lightness_increase * norm_mask, 0, 255)
    
    # Chuyển ngược lại BGR
    result_hsv = hsv.astype(np.uint8)
    processed_bgr = cv2.cvtColor(result_hsv, cv2.COLOR_HSV2BGR)
    
    # Pha trộn kết quả dựa trên mask mềm (feathered mask)
    norm_mask_3ch = cv2.merge([norm_mask, norm_mask, norm_mask])
    final_img = (processed_bgr * norm_mask_3ch + image_bgr * (1.0 - norm_mask_3ch)).astype(np.uint8)
    
    return final_img

# Ví dụ sử dụng:
# img = cv2.imread('sample.jpg')
# teeth_mask = cv2.imread('teeth_mask.png', 0) # Mask trắng đen
# output = whiten_teeth(img, teeth_mask)
```

### 4.3. Lưu ý khi tự động hóa
- **Nhận diện vùng răng (Tooth Segmentation)**: Điểm khó nhất khi tự động hóa quy trình này là tự động tạo `mask` chính xác cho vùng răng của từng người. Cần tích hợp các mô hình Deep Learning (ví dụ: *Face Parsing Network* hoặc *MediaPipe Face Mesh*) để lấy tọa độ vùng miệng/răng trước khi áp dụng thuật toán chỉnh màu HSV.
- **Blend Mode Soft Light**: Nếu tái hiện layer `Soft Light` bằng code Python, cần áp dụng công thức toán học Overlay/Soft Light chuẩn của Photoshop lên các mảng màu RGB để đảm bảo độ mịn màng tương đương việc tô Brush thủ công.
