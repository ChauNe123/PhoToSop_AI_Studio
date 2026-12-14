Dưới đây là tài liệu kỹ thuật chi tiết cho **Bài 35: Liquify Filter**, được biên soạn chuẩn xác từ nội dung hình ảnh và âm thanh trong video.

---

# Bài 35: Liquify Filter

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiệu chỉnh hình thể khuôn mặt (thu nhỏ, phóng to, dịch chuyển mắt, mũi, miệng, xương hàm) một cách tự nhiên bằng bộ lọc **Liquify** kết hợp công cụ **Face-Aware Liquify** và các công cụ cọ bóp méo chuyên dụng.
- **Kỹ thuật cốt lõi**:
  - Chuyển đổi Smart Object trước khi áp dụng Filter (non-destructive workflow).
  - Sử dụng các cọ biến dạng: *Forward Warp Tool (W)*, *Reconstruct Tool (R)*, *Freeze Mask Tool (F)*, *Twirl Clockwise*, *Pucker*, *Bloat*, *Push Left*.
  - Tinh chỉnh thông số cọ: *Size*, *Density*, *Pressure*, *Pin Edges*.
  - Điều chỉnh chi tiết cấu trúc khuôn mặt bằng **Face-Aware Liquify** (Eyes, Nose, Mouth, Face Shape).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:54]` — Chuẩn bị Layer trước khi áp dụng Filter**:
  - **Công cụ / Menu**: Nhấp chuột phải vào Layer gốc > `Convert to Smart Object`.
  - **Mục đích**: Giúp filter có thể chỉnh sửa lại (Editable/Smart Filter) sau khi áp dụng.

- **`[01:06]` — Mở hộp thoại Liquify**:
  - **Menu**: `Filter` > `Liquify...`
  - **Phím tắt**: `Shift + Ctrl + X` (Windows) / `Shift + Cmd + X` (macOS).

- **`[01:34]` — Công cụ Forward Warp Tool (W)**:
  - **Phím tắt**: Nút `W` (hoặc chọn icon ngón tay chỉ ở thanh công cụ bên trái).
  - **Thông số bảng Properties (Brush Tool Options)**:
    - *Size*: Điều chỉnh nhanh bằng cách giữ `Alt + Chuột phải` và kéo sang trái/phải.
    - *Density*: Vùng ảnh hưởng bên trong cọ (Density cao ảnh hưởng mạnh toàn bộ cọ, Density thấp chỉ ảnh hưởng nhẹ ở tâm).
    - *Pressure*: Lực đẩy của cọ (100% đẩy mạnh tức thì, giá trị thấp giúp chỉnh sửa nhẹ nhàng, chi tiết).
    - *Pin Edges*: **Luôn bật** để tránh bị kéo dịch chuyển hoặc mất phần viền biên của bức ảnh.
  - **Ghi chú giảng viên**: Khi kéo dịch chuyển một bộ phận (ví dụ đầu em bé), cần xích dịch toàn bộ khung người tương ứng để tránh bị gãy hoặc méo mó hình ảnh dị thường.

- **`[04:00]` — Nút Restore All**:
  - **Thao tác**: Nhấn nút `Restore All` ở góc dưới bảng Properties để đưa hình ảnh về trạng thái ban đầu khi cần làm lại từ đầu.

- **`[06:28]` — Công cụ Reconstruct Tool (R)**:
  - **Phím tắt**: Nút `R`.
  - **Chức năng**: Tô đến đâu, các vùng đã bị bóp méo/biến dạng trước đó sẽ được khôi phục trở lại trạng thái ban đầu (đảo ngược hiệu ứng Liquify từng vùng).

- **`[07:28]` — Công cụ Freeze Mask Tool (F)**:
  - **Phím tắt**: Nút `F`.
  - **Chức năng**: Tô màu đỏ lên các vùng cần giữ nguyên (khóa cứng vùng chọn), ngăn không cho các công cụ bóp méo khác ảnh hưởng đến vùng này.

- **`[08:24]` — Công cụ Thaw Mask Tool**:
  - **Chức năng**: Xóa lớp mặt nạ (Freeze Mask) đã tô.

- **`[09:24]` — Tính năng nhận diện khuôn mặt Face-Aware Liquify**:
  - **Bảng điều khiển**: `Face-Aware Liquify` > `Select Face: Face #1`, `Face #2`,... (Photoshop tự nhận diện các khuôn mặt trong ảnh).
  - **Nhóm thông số Eyes (Mắt)**:
    - *Eye Size*, *Eye Height*, *Eye Width*, *Eye Tilt*, *Eye Distance*.
    - **Mẹo**: Nhấn vào biểu tượng **Link** ở giữa để đồng bộ điều chỉnh đều cho cả 2 mắt.
  - **Nhóm thông số Nose (Mũi)**: *Nose Height*, *Nose Width*.
  - **Nhóm thông số Mouth (Miệng)**: *Smile* (khóe cười), *Upper Lip*, *Lower Lip*, *Mouth Width*, *Mouth Height*.
  - **Nhóm thông số Face Shape (Hình dáng khuôn mặt)**: *Forehead* (trán), *Chin Height* (cằm), *Jawline* (xương hàm), *Face Width* (độ rộng mặt).
  - **Công cụ Face Tool (`A`)**: Cho phép nhấp và kéo trực tiếp các điểm neo trên khuôn mặt để điều chỉnh nhanh mắt, mũi, miệng.

- **`[15:31]` — Công cụ Smooth Tool**:
  - **Chức năng**: Làm mượt, làm mịn các vùng pixel vừa bị bóp méo để tránh hiện tượng gồ ghề, mất tự nhiên (không phải công cụ reset).

- **`[16:24]` — Công cụ Twirl Clockwise Tool**:
  - **Chức năng**: Xoay vùng ảnh theo chiều kim đồng hồ quanh tâm cọ. Giữ `Alt` để xoay ngược chiều kim đồng hồ.

- **`[17:00]` — Công cụ Pucker Tool**:
  - **Chức năng**: Hút/làm lõm các pixel trong vùng cọ vào phía tâm.

- **`[17:29]` — Công cụ Bloat Tool**:
  - **Chức năng**: Phình/đẩy các pixel trong vùng cọ phồng to ra bên ngoài.

- **`[17:48]` — Công cụ Push Left Tool**:
  - **Chức năng**: Đẩy pixel sang trái khi kéo cọ lên/xuống (hoặc theo hướng tương ứng).

- **`[18:42]` — Hand Tool & Zoom Tool trong Liquify**:
  - *Hand Tool*: Giữ phím **Space** để di chuyển khung nhìn canvas.
  - *Zoom Tool*: Giữ `Ctrl + Alt` và lăn chuột để phóng to/thu nhỏ.

- **`[22:04]` — Revert Reconstruction**:
  - Dùng thanh trượt *Amount* để điều chỉnh mức độ phục hồi các thay đổi về cấu trúc khuôn mặt (0% là gốc, 100% là trạng thái đã chỉnh sửa tối đa).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Dấu hiệu làm sai / làm quá tay**:
  - Khuôn mặt mẫu bị biến dạng mất tỷ lệ tự nhiên, giống người khác (mất nhận diện gốc).
  - Viền ảnh bị lẹm hoặc lộ điểm đứt gãy do không bật *Pin Edges*.
- **Checklist kiểm tra trước khi chốt file (`OK`)**:
  - Bật/tắt nút **Preview** liên tục để so sánh `Before` và `After`.
  - Kiểm tra xem độ cong xương hàm và tỷ lệ mắt-mũi-miệng có giữ được đặc điểm nhận dạng của nhân vật gốc không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc cấu trúc PSD bằng `ag-psd`
```python
import ag_psd
import cv2
import numpy as np

psd = ag_psd.read_psd('path_to_file.psd')


# Duyệt qua các layer để tìm Smart Object hoặc Layer chứa ảnh gốc
def find_image_layers(layers):
  for layer in layers:
    if layer.has_children():
      find_image_layers(layer.layers)
    else:
      print(layer.name)


find_image_layers(psd.layers)
```

### 4.2. Xử lý mô phỏng hiệu ứng Liquify bằng OpenCV
Trong môi trường Python tự động hóa, các bộ lọc biến dạng lưới phức tạp như Liquify của Photoshop thường được xấp xỉ bằng **Mesh Warping (Thin Plate Splines - TPS)** hoặc **OpenCV Remap**:

```python
def apply_warp_grid(image, src_pts, dst_pts):
  # Sử dụng Thin Plate Spline (TPS) hoặc hàm remap để bóp méo vùng ảnh tương ứng Forward Warp Tool
  height, width = image.shape[:2]
  # Tạo lưới biến dạng (Grid deformation)
  src_tri = np.array(src_pts, np.float32)
  dst_tri = np.array(dst_pts, np.float32)

  # Tính toán affine transform cho từng vùng cục bộ hoặc dùng mô hình lưới
  warp_mat = cv2.getAffineTransform(src_tri[:3], dst_tri[:3])
  result = cv2.warpAffine(
    image, warp_mat, (width, height), borderMode=cv2.BORDER_REFLECT
  )
  return result
```

### 4.3. Mô phỏng Face-Aware Liquify (Computer Vision)
Để tự động tinh chỉnh mắt/mũi/miệng giống tính năng Face-Aware trong Photoshop:
1. Sử dụng thư viện **MediaPipe Face Mesh** hoặc **Dlib / OpenCV DNN Face Landmark** để xác định tọa độ các điểm mốc (landmarks) của mắt, mũi, miệng.
2. Áp dụng kỹ thuật **Local Scaling / Enlarging** tại vùng tọa độ của mắt/miệng bằng cách tạo ma trận biến đổi tọa độ cục bộ (Local ROI scaling).

### 4.4. Điểm lưu ý khi tự động hóa:
- **Smart Object**: `ag-psd` chỉ hỗ trợ đọc layer raster hoặc vector, không thể thực thi trực tiếp thuật toán biên dịch Smart Filter (Liquify) của Adobe Photoshop. Pipeline Python cần thực hiện trực tiếp trên dữ liệu pixel mảng NumPy.
- **Giới hạn**: Việc tái lập toàn bộ bộ lọc Liquify thủ công bằng code thuần rất phức tạp, thường chỉ áp dụng các biến đổi hình học cơ bản (scale, translation, local warp) dựa trên landmark nhận diện khuôn mặt.
