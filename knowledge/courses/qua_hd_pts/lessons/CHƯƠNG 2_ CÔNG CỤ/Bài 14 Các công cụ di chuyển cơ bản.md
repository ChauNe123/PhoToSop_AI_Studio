Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật cho bài học **"Bài 14: Các thao tác di chuyển cơ bản"**:

---

# Bài 14: Các thao tác di chuyển cơ bản

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu:** Nắm vững và thành thạo 4 nhóm công cụ điều hướng, dịch chuyển cơ bản trong Photoshop: **Move Tool (`V`)**, **Hand Tool (`H` / `Spacebar`)**, **Zoom Tool (`Z`)**, và **Rotate Tool (`R`)**.
- **Kỹ thuật cốt lõi:** Quản lý Layer/Group khi di chuyển, phím tắt điều hướng nhanh trong không gian làm việc (Workspace), tùy biến bản hiển thị (Transform Controls), sắp xếp nhiều cửa sổ (Arrange Windows) phục vụ so sánh và xử lý ảnh hiệu quả.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:24]` — Giới thiệu 4 công cụ cơ bản**:
  - **Công cụ / Menu**: Move Tool, Hand Tool, Zoom Tool, Rotate Tool.
  - **Ghi chú từ giảng viên**: Đây là các thao tác cốt lõi xuất hiện thường xuyên nhất trong mọi quy trình thiết kế, chỉnh sửa ảnh.

- **`[00:35]` — Sử dụng Move Tool (`V`) để dịch chuyển Layer / Element**:
  - **Công cụ / Menu**: Thanh công cụ bên trái (top-left) hoặc phím `V`.
  - **Phím tắt**: `V`
  - **Cấu trúc & Thứ tự Layer**: Chọn đúng Layer chứa đối tượng cần di chuyển trong bảng Layers (`F7`).
  - **Ghi chú từ giảng viên**: Khi đang ở công cụ khác (như Text `T`), bấm `V` để nhanh chóng chuyển về Move Tool để dịch chuyển đối tượng. Thói quen bấm `V` sau khi hoàn thành thao tác giúp tránh vô tình nhập text hoặc vẽ bậy lên canvas.

- **`[01:38]` — Tùy chọn Option Bar của Move Tool (Show Transform Controls & Group/Layer Select)**:
  - **Công cụ / Menu**: `Auto-Select` (Layer / Group) và `Show Transform Controls` trên Option Bar.
  - **Phím tắt**: `Ctrl + T` (Free Transform khi không bật Show Transform Controls).
  - **Ghi chú từ giảng viên**: 
    - Nếu bật **Show Transform Controls**, khi click chọn layer sẽ hiển thị khung bao bounding box để scale/rotate ngay lập tức. Nếu tắt, cần bấm `Ctrl + T`.
    - Dropdown **Layer / Group** trên Option Bar quyết định khi click chọn đối tượng: chọn riêng lẻ từng Layer độc lập hay di chuyển toàn bộ Group chứa nó.

- **`[02:45]` — Gom nhóm Layer (Group) và thao tác chọn nhiều Layer**:
  - **Công cụ / Menu**: Bảng Layers (`F7`).
  - **Phím tắt**: `Shift + Click` (chọn nhiều layer), `Ctrl + G` (Group Layers).
  - **Cấu trúc & Thứ tự Layer**: Các layer liên quan được đặt chung một Group.

- **`[04:09]` — Sử dụng Hand Tool (`H` / `Spacebar`) để dịch chuyển khung nhìn (Pan)**:
  - **Công cụ / Menu**: Hand Tool trên thanh công cụ hoặc giữ phím `Spacebar`.
  - **Phím tắt**: `H` hoặc giữ `Spacebar` (khi đang ở bất kỳ công cụ nào).
  - **Ghi chú từ giảng viên**: Kết hợp `Ctrl + Alt + Lăn chuột` (Zoom) và giữ `Spacebar` (Pan) giúp di chuyển đến vùng chi tiết cực kỳ nhanh chóng mà không cần dùng thanh cuộn (scroll bar) rườm rà. Bấm phím `H` và click-drag để chọn nhanh vùng cần zoom tới.

- **`[07:13]` — Các phím tắt fit màn hình & định dạng hiển thị**:
  - **Phím tắt**: 
    - `Ctrl + 0`: Fit Screen (vừa khít màn hình).
    - `100%`: Hiển thị tỷ lệ thực pixel 1:1.
    - `Fill Screen`: Tràn đầy chiều ngang/dọc màn hình.
  - **Ghi chú từ giảng viên**: `Ctrl + 0` là phím tắt cứu cánh khi bị lạc khung nhìn hoặc zoom quá sâu vào chi tiết.

- **`[09:22]` — Sử dụng Zoom Tool (`Z`) và tùy chọn Scrubby Zoom**:
  - **Công cụ / Menu**: Zoom Tool trên thanh công cụ (`Z`), Option Bar: `Scrubby Zoom`.
  - **Phím tắt**: `Z`, giữ `Ctrl + Spacebar` (Zoom in), giữ `Alt + Spacebar` (Zoom out).
  - **Ghi chú từ giảng viên**: Bật **Scrubby Zoom** cho phép click và kéo chuột sang phải (Zoom in) hoặc sang trái (Zoom out) rất mượt mà.

- **`[11:20]` — Sắp xếp và so sánh nhiều cửa sổ (Arrange Windows / Match All)**:
  - **Công cụ / Menu**: `Window` > `Arrange` > `2-Up Vertical`, `Zoom All Windows`, `Scroll All Windows`.
  - **Ghi chú từ giảng viên**: Cực kỳ hữu ích khi cần so sánh ảnh gốc và ảnh sau khi chỉnh sửa màu sắc (Color Grading). Bật đồng thời `Zoom All Windows` và `Scroll All Windows` giúp đồng bộ hóa góc nhìn giữa các tab ảnh.

- **`[13:26]` — Sử dụng Rotate Tool (`R`) để xoay góc nhìn Workspace**:
  - **Công cụ / Menu**: Rotate Tool (`R`), nút `Reset View` trên Option Bar.
  - **Phím tắt**: `R`
  - **Ghi chú từ giảng viên**: Công cụ này **chỉ xoay góc nhìn (view)** của màn hình làm việc để thuận tay khi vẽ/tô (ví dụ vẽ lông mày, nét cọ), **không làm xoay hay thay đổi file ảnh gốc**. Bấm `Reset View` hoặc `Esc` để trả về góc nhìn chuẩn.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi nhầm lẫn công cụ:** Đang dùng Brush hoặc Text nhưng quên chuyển về Move Tool (`V`), dẫn đến việc vô tình vẽ lên ảnh hoặc tạo text box mới. *Khắc phục:* Hình thành phản xạ bấm `V` ngay sau khi thao tác xong.
- **Lỗi Move Tool chỉ di chuyển 1 layer thay vì cả cụm:** Do trên Option Bar đang để chế độ **Layer** thay vì **Group**. *Khắc phục:* Kiểm tra dropdown menu trên cùng bên trái của Option Bar.
- **Lỗi Rotate Tool bị nhầm với Image Rotation:** Cần ghi nhớ Rotate Tool (`R`) chỉ xoay góc nhìn tạm thời trên màn hình, không phải lệnh xoay toàn bộ bức ảnh (`Image > Image Rotation`).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD (`ag-psd`)
- Thư viện `ag-psd` hỗ trợ đọc cây thư mục layer, trạng thái group, visibility, opacity và blend mode:
```python
import numpy as np
from ag_psd import read_psd, write_psd

psd = read_psd("input.psd")


# Duyệt qua các layer và group tương tự như Photoshop Layers Panel
def traverse_layers(layers):
  for layer in layers:
    print(layer.name, layer.blendMode, layer.opacity)
    if hasattr(layer, "layers") and layer.layers:
      traverse_layers(layer.layers)


traverse_layers(psd.layers)
```

### 4.2. Xử lý hình ảnh tương đương (`OpenCV / NumPy`)
- **Move Tool (Dịch chuyển tọa độ Layer):** Trong Python, việc dịch chuyển một layer (ảnh RGBA) trên canvas được thực hiện bằng phép gán tọa độ (ROI - Region of Interest) kết hợp Alpha Compositing:
```python
import cv2


def move_layer(canvas, layer, x, y):
  h, w = layer.shape[:2]
  # Đảm bảo tọa độ nằm trong canvas
  canvas[y : y + h, x : x + w] = layer
  return canvas
```

- **Zoom / Pan (Crop & Resize):** Thay vì thao tác Pan/Zoom thủ công bằng tay, OpenCV xử lý bằng slicing ma trận NumPy:
```python
# Zoom vào một vùng cụ thể (ROI cropping) tương đương Hand Tool + Zoom Tool
x1, y1, x2, y2 = 100, 150, 500, 550
zoomed_region = image[y1:y2, x1:x2]

# Fit screen / Resize
resized_image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
```

- **Rotate View (`Rotate Tool`):** Xoay góc nhìn hiển thị bằng OpenCV `getRotationMatrix2D` và `warpAffine`:
```python
def rotate_view(image, angle_deg):
  h, w = image.shape[:2]
  center = (w // 2, h // 2)
  M = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
  rotated = cv2.warpAffine(image, M, (w, h))
  return rotated
```

### 4.3. Giới hạn tự động hóa so với Photoshop
- Các công cụ điều hướng như Hand Tool, Zoom Tool, Rotate Tool trong Photoshop là các công cụ **tương tác thời gian thực (interactive GUI tools)** dành cho người dùng thiết kế. 
- Trong pipeline lập trình Python tự động hóa, các bước điều hướng hình ảnh này thường được bỏ qua; thay vào đó, code thực hiện trực tiếp các phép toán ma trận (cropping, translation, affine transformation) trên dữ liệu pixel thô một cách chính xác tuyệt đối mà không cần qua giao diện hiển thị.
