# Bài 22: Nhóm công cụ Healing

## 1. Mục tiêu & Tổng quan kỹ thuật
- Nắm vững và sử dụng thành thạo nhóm công cụ **Healing Tool** trong Adobe Photoshop bao gồm: *Spot Healing Brush Tool*, *Remove Tool*, *Healing Brush Tool*, và *Patch Tool*.
- Hiểu rõ nguyên lý hoạt động, cách chọn mẫu (`Sample All Layers`), quy trình làm việc phi phá hủy (`Non-destructive`) bằng Layer trống, và sức mạnh của công nghệ AI mới (`Remove Tool`).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:10]` — Giới thiệu nhóm công cụ Healing (Nhóm công cụ chắp vá)**:
  - **Công cụ / Menu**: Nhóm Healing Tool trên Toolbar (phím tắt `J`). Các công cụ gồm: *Spot Healing Brush Tool*, *Remove Tool*, *Healing Brush Tool*, *Patch Tool*, *Content-Aware Move Tool*, *Red Eye Tool*.
  - **Ghi chú từ giảng viên**: Riêng *Remove Tool* là công nghệ AI mới của Photoshop, chạy offline không cần mạng nhưng cực kỳ mạnh mẽ. Ba công cụ cơ bản được dùng nhiều nhất trước đây là *Spot Healing*, *Healing Brush*, và *Patch Tool*.

- **`[01:13]` — Sử dụng Spot Healing Brush Tool**:
  - **Công cụ / Menu**: `Spot Healing Brush Tool` (`J`)
  - **Thanh Option**: `Content-Aware`, `Create Texture`, `Proximity Match`, `Sample All Layers`.
  - **Ghi chú từ giảng viên**: Dùng để xóa các chi tiết nhỏ (tóc bay, mụn nhỏ, vệt khô trên môi). Công cụ tự động lấy vùng xung quanh đắp vào điểm tô (tự động hoàn toàn, không cần chọn thủ công). 
  - **Lỗi phổ biến (`[05:02]`)**: Thao tác trực tiếp trên layer `Background` là cách làm phá hủy (`Destructive`), không thể lấy lại chi tiết ban đầu nếu sai.

- **`[05:55]` — Quy trình Non-destructive với Spot Healing Brush**:
  - **Thao tác Layer**: Tạo Layer mới (`Create New Layer`, đặt tên tuỳ ý ở giữa hoặc trên Background).
  - **Thanh Option**: Bắt buộc tích chọn ô **`Sample All Layers`**.
  - **Ghi chú từ giảng viên**: Nếu không bật `Sample All Layers`, layer mới trống sẽ không nhận diện được ảnh ở dưới để xóa. Khi muốn hoàn tác, chỉ cần tắt hoặc xóa layer mới, ảnh gốc được bảo toàn nguyên vẹn.

- **`[06:48]` — Các chế độ Type trong Spot Healing Brush**:
  - **Thanh Option**: `Content-Aware` (tốt nhất, tự động pha trộn vùng xung quanh); `Create Texture` (tạo texture nhân tạo, thường gây bẹt/giả chân); `Proximity Match` (lấy mẫu gần nhất, dễ tạo vệt gãy khúc).

- **`[08:18]` — Sử dụng Healing Brush Tool**:
  - **Công cụ / Menu**: `Healing Brush Tool` (`J`)
  - **Phím tắt**: Giữ `Alt` + `Click chuột trái` để lấy mẫu (Source), sau đó thả `Alt` và tô lên vùng cần che.
  - **Ghi chú từ giảng viên**: Cho phép chủ động kiểm soát tuyệt đối nguồn mẫu thay vì để máy tự động chọn như *Spot Healing*. Cần lấy mẫu da có màu sắc/độ sáng tương đồng để đắp lên bọng mắt hoặc vết nhăn.

- **`[12:25]` — Kỹ thuật tách bọng mắt/mụn với Black & White Adjustment Layer**:
  - **Công cụ / Menu**: `Layer` > `New Adjustment Layer` > `Black & White`
  - **Thông số chính xác**: Kéo thanh trượt `Reds` xuống thấp nhất để làm nổi bật các vùng mụn, vết thâm đỏ trên da.
  - **Ghi chú từ giảng viên**: Tạo layer Black & White tạm thời giúp dễ nhận diện mụn/vết thâm ẩn trên da. Sau đó tạo một Layer trống phía dưới lớp B&W (hoặc giữa Background và B&W) rồi dùng Healing Brush để xử lý. Khi hoàn tất, tắt layer B&W để trả lại màu ảnh gốc.

- **`[14:38]` — Sử dụng Patch Tool**:
  - **Công cụ / Menu**: `Patch Tool` (`J`)
  - **Thanh Option**: Chế độ chọn `Normal` / `Content-Aware`, `Source` / `Destination`, `Diffusion` (thông số 1-7, mặc định 5).
  - **Thêm vùng chọn**: Giữ phím `Shift` để cộng dồn nhiều vùng mụn/lỗ chân lông cùng lúc.
  - **Ghi chú từ giảng viên**: Công cụ "vá" theo nghĩa đen. Khoanh vùng lỗi, kéo thả sang vùng da đẹp để lấy mẫu pha trộn màu sắc và kết cấu (`Blend`). Bắt buộc phải thực hiện trên bản sao layer gốc (`Ctrl + J`), không dùng được trên layer trống.

- **`[19:10]` — Sức mạnh vượt trội của Remove Tool**:
  - **Công cụ / Menu**: `Remove Tool` (`J`)
  - **Thanh Option**: `Sample all layers`, `Remove after each stroke`.
  - **Ghi chú từ giảng viên**: Tô cọ che phủ đối tượng (người đi đường, vật thể lớn), AI sẽ tự động phân tích cấu trúc không gian, kiến trúc, vỉa hè xung quanh để lấp đầy chính xác gần như 100% chỉ sau một lần tô mà không để lại vết tích. Nhanh hơn gấp nhiều lần so với cách thủ công cũ.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bệt màu / lộ viền**: Do chọn sai công cụ (ví dụ dùng `Create Texture` trong Spot Healing) hoặc lấy mẫu (`Alt + Click`) từ vùng sáng/tối quá chênh lệch với vùng cần vá.
- **Lỗi không xóa được**: Quên tích chọn **`Sample All Layers`** khi thao tác trên Layer mới.
- **Checklist QC trước khi chốt file**:
  - Kiểm tra layer làm việc có phải layer phi phá hủy (Layer trống có bật `Sample All Layers`) hay không.
  - Phóng to 100% kiểm tra độ mịn của texture da, đảm bảo các đường vân da (skin pores) không bị bôi phẳng mất tự nhiên.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD bằng `ag-psd`
```python
from ag_psd import read_psd, write_psd

psd = read_psd('image.psd')
for layer in psd.layers:
    print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Xử lý logic Healing / Inpainting bằng OpenCV (`cv2.inpaint`)
Các công cụ *Spot Healing* và *Remove Tool* thực chất là các thuật toán Image Inpainting dựa trên ngữ cảnh (`Content-Aware`). Trong OpenCV, tính năng này được tái tạo thông qua `cv2.inpaint`:

```python
import cv2
import numpy as np

# Đọc ảnh gốc và tạo mask vùng cần xóa (vùng tô cọ có giá trị pixel > 0)
img = cv2.imread('image.jpg')
mask = cv2.imread('mask_blemish.png', 0)

# Sử dụng thuật toán Telea hoặc NS (Navier-Stokes) để inpaint giống Spot Healing
dst_telea = cv2.inpaint(img, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
dst_ns = cv2.inpaint(img, mask, inpaintRadius=3, flags=cv2.INPAINT_NS)

cv2.imwrite('result.jpg', dst_telea)
```

### 4.3. Tái tạo Patch Tool (Copy & Blend vùng ảnh)
```python
# Lấy một patch từ tọa độ nguồn (src_x, src_y) đắp vào tọa độ đích (dst_x, dst_y)
h, w = 50, 50
patch = img[src_y : src_y + h, src_x : src_x + w]

# Dùng Seamless Cloning (Poisson Blending) để tự động hòa trộn biên độ màu như Patch Tool
center = (dst_x + w // 2, dst_y + h // 2)
output = cv2.seamlessClone(
    patch, img, np.full((h, w), 255, dtype=np.uint8), center, cv2.NORMAL_CLONE
)
```

### 4.4. Giới hạn tự động hóa so với Photoshop
- **Remove Tool (AI)** của Photoshop dựa trên mô hình Deep Learning phức tạp xử lý ngữ cảnh không gian 3D, điều này khó tái tạo chính xác bằng OpenCV thuần túy mà cần kết hợp các mô hình Inpainting dựa trên AI như LaMa (Large Mask Inpainting).
