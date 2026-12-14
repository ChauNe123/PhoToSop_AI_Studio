Dưới đây là tài liệu chi tiết chuẩn kỹ thuật cho **Bài 13: Mở file đúng cách**, được tổng hợp dựa trên thao tác hình ảnh và giải thích của giảng viên trong video.

---

# BÀI 13: MỞ FILE ĐÚNG CÁCH

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Giúp người học nắm vững và phân biệt 3 cách mở/đưa file ảnh vào Photoshop sao cho phù hợp với từng mục đích thiết kế (mở độc lập tab mới, mở kéo thả sang tab mới, hoặc import trực tiếp vào project hiện tại).
- **Kỹ thuật cốt lõi**: Quản lý Tab/Window, thao tác kéo thả (Drag & Drop), thiết lập `Always Create Smart Objects when Placing` trong Preferences (`Ctrl + K`), phân biệt Layer Thường (`Background`/`Normal Layer`) và Smart Object để bảo toàn chất lượng hình ảnh khi co giãn (`Transform - Ctrl + T`).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:12]` — Cách 1: Mở file truyền thống bằng menu Open**
  - **Công cụ / Menu**: `File > Open` trên thanh menu chính.
  - **Phím tắt**: `Ctrl + O` (Windows) / `Cmd + O` (macOS).
  - **Cấu trúc & Thứ tự Layer**: Mở file ảnh trực tiếp; mặc định layer đầu tiên ở trạng thái **`Background` bị khóa (Lock icon)**.
  - **Thông số chính xác**: 
    - Kích thước ảnh giữ nguyên gốc.
  - **Ghi chú từ giảng viên**: 
    - Hình ảnh mở ra sẽ nằm trên một **Tab riêng biệt** trên thanh Title bar.
    - Muốn mang ảnh sang project khác, cần mở bảng Layer (`F7`), bấm vào biểu tượng khóa (Unlock) để chuyển `Background` thành `Layer 0`. Sau đó dùng `Ctrl + C` và `Ctrl + V` sang tab project cần ghép.

- **`[01:30]` — Cách 2: Kéo thả file trực tiếp vào thanh Title bar (Tạo Tab mới)**
  - **Công cụ / Menu**: Thao tác từ thư mục hệ điều hành (File Explorer / Finder) kéo thả vào Photoshop.
  - **Phím tắt**: Không có.
  - **Cấu trúc & Thứ tự Layer**: Tạo ra một Tab mới độc lập chứa ảnh được kéo vào.
  - **Ghi chú từ giảng viên**: 
    - Cách này nhanh gọn hơn cách 1. Cầm file ảnh từ thư mục máy tính, kéo và thả lên thanh **Title bar** (khu vực chứa các tên tab file đang mở) rồi thả tay ra để Photoshop tự động mở ảnh trên tab riêng.

- **`[02:21]` — Cách 3: Kéo thả file trực tiếp vào Artboard/Project hiện tại**
  - **Công cụ / Menu**: Kéo thả trực tiếp từ thư mục máy tính vào vùng làm việc (Artboard / Document đang mở).
  - **Phím tắt**: `Ctrl + K` (mở bảng Preferences).
  - **Cấu trúc & Thứ tự Layer**: 
    - Ảnh tự động được thêm vào bảng Layer của project hiện tại.
    - **Tự động convert thành Smart Object** (ký hiệu biểu tượng tờ giấy góc phải thumbnail layer).
  - **Thông số chính xác**: 
    - Thiết lập Preferences: Tích chọn `Always Create Smart Objects when Placing` tại mục `Edit > Preferences > General`.
  - **Ghi chú từ giảng viên**: 
    - Đây là cách tối ưu nhất khi muốn đưa nhanh ảnh vào thiết kế mà không cần mở tab mới.
    - Cần bật sẵn thiết lập `Always Create Smart Objects when Placing` để mọi ảnh kéo vào đều tự động là Smart Object. Nếu phóng to/thu nhỏ (`Ctrl + T`) nhiều lần, ảnh **không bị mất chất lượng (vỡ hạt)**.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / vỡ hạt khi scale ảnh**: 
  - *Nguyên nhân*: Kéo ảnh vào project nhưng layer ở dạng Raster thông thường (không phải Smart Object), sau đó phóng to (`Ctrl + T`) quá kích thước gốc dẫn đến mất dữ liệu điểm ảnh.
  - *Khắc phục*: Luôn kiểm tra thiết lập `Always Create Smart Objects when Placing` trong `Ctrl + K` hoặc chuột phải vào Layer chọn `Convert to Smart Object` trước khi Transform.
- **Checklist trước khi chốt file**:
  - Kiểm tra xem các ảnh ghép vào project đã là Smart Object chưa (tránh tình trạng khách hàng phóng to bị vỡ hình).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### A. Đọc/Ghi cấu trúc PSD & Xử lý Layer (`ag-psd`)
Thư viện `ag-psd` cho phép đọc và ghi file PSD, quản lý cấu trúc layer, blend mode và mask:
```python
from ag_psd import read_psd, write_psd
from PIL import Image
import numpy as np

# Đọc file PSD hiện tại
psd = read_psd('path/to/project.psd')

# Thêm một ảnh mới vào PSD dưới dạng Smart Object / Layer thông thường
# (Trong Python, thay vì Smart Object gốc của Photoshop, ta load ảnh bằng PIL/OpenCV và nhúng vào cấu trúc layer của ag-psd)
img_pil = Image.open('path/to/image.jpg').convert("RGBA")

# Tạo cấu trúc layer mới cho ag-psd
new_layer = {
    'name': 'image_layer',
    'visible': True,
    'opacity': 255, # 0-255 tương ứng 0-100%
    'blendMode': 'norm', # Normal blend mode
    'top': 0,
    'left': 0,
    'bottom': img_pil.height,
    'right': img_pil.width,
    'canvas': img_pil
}

# Chèn layer vào danh sách layer của PSD
psd.layers.insert(0, new_layer)

# Lưu lại file PSD
write_psd('path/to/output.psd', psd)
```

### B. Xử lý ảnh tương ứng trong Python (`OpenCV / NumPy / PIL`)
Thao tác tương đương với việc mở file, kiểm tra kích thước và co giãn (Transform / Resize) bảo toàn chất lượng:
```python
import cv2

def place_and_resize_image(canvas_path, image_path, target_width, target_height):
    # Đọc canvas chính và ảnh cần ghép
    canvas = cv2.imread(canvas_path)
    img = cv2.imread(image_path)
    
    # Resize ảnh bảo toàn tỷ lệ (mô phỏng tính năng Smart Object / Free Transform)
    h, w = img.shape[:2]
    aspect_ratio = w / h
    
    if w > h:
        new_w = target_width
        new_h = int(target_width / aspect_ratio)
    else:
        new_h = target_height
        new_w = int(target_height * aspect_ratio)
        
    # Sử dụng INTER_LANCZOS4 hoặc INTER_CUBIC để tránh mất chất lượng khi scale (tương đương Smart Object)
    resized_img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
    
    # Ghép ảnh vào canvas (Alpha Blending / Overlay)
    # Ví dụ đặt ở góc tọa độ (x, y)
    x, y = 100, 100
    canvas[y:y+new_h, x:x+new_w] = resized_img
    
    return canvas

# Thực thi pipeline
# result_canvas = place_and_resize_image('canvas.jpg', 'plane.jpg', 800, 800)
```

### C. Giới hạn khi tự động hóa so với Photoshop:
- **Smart Object gốc**: `ag-psd` có hỗ trợ đọc/ghi dữ liệu nhúng (placed layers), tuy nhiên việc tạo Smart Object vector/định dạng thông minh nội bộ của Photoshop qua code Python đôi khi bị giới hạn và chỉ lưu dưới dạng layer pixel thông thường (`canvas`). Cần lưu ý giữ nguyên file gốc độ phân giải cao khi resize bằng thuật toán nội suy (`INTER_LANCZOS4`) để không bị giảm chất lượng ảnh.
