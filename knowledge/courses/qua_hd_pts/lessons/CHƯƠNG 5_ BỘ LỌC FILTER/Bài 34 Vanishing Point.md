Dưới đây là tài liệu hướng dẫn chi tiết và chuẩn kỹ thuật cho bài học **Bài 34: Vanishing Point**, được thiết kế chuyên biệt cho việc học tập, kiểm soát chất lượng (QC) và chuyển đổi sang pipeline tự động hóa bằng Python.

---

# BÀI 34: VANISHING POINT

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Làm chủ bộ lọc **Vanishing Point** trong Adobe Photoshop để dán nội dung (đường vạch kẻ đường, text, texture/pattern mockup) phối cảnh theo góc không gian 3D của ảnh gốc mà không cần phải transform thủ công từng đối tượng.
- **Kỹ thuật cốt lõi**: 
  - Tạo lưới phối cảnh (Perspective Plane) bằng công cụ `Vanishing Point Grid Tool`.
  - Dán và căn chỉnh đối tượng (`Ctrl + V`, di chuyển marquee selection trong lưới phẳng).
  - Xử lý hòa trộn vật thể với nền thực tế bằng **Blend If** (Underlying Layer) kết hợp phím `Alt` để tách mũi tên mượt mà.
  - Mockup 3D thủ công trên vật thể dạng hộp (Box mockup) sử dụng Path, Clipping Mask và Multiply/Blend If.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Mục tiêu**: Giới thiệu khái niệm *Vanishing Point* (Điểm tụ) và ứng dụng tiện lợi của filter trong việc tự động bắt góc phối cảnh.

- **`[01:07]` — Tạo layer và vẽ vạch kẻ đường thô**:
  - **Công cụ / Menu**: `Rectangle Tool` (U), `Layer > New > Layer`.
  - **Phím tắt**: `Ctrl + E` (Merge Layers xuống 1 layer duy nhất).
  - **Ghi chú từ giảng viên**: Tạo các hình chữ nhật trắng ban đầu dạng thẳng đứng (không theo phối cảnh), sau đó gộp chung thành một layer duy nhất để dễ tạo vùng chọn thao tác.

- **`[02:07]` — Tạo vùng chọn và copy đối tượng**:
  - **Phím tắt**: `Ctrl + Click` vào thumbnail layer vạch kẻ đường (tạo vùng chọn), `Ctrl + C` (Copy), `Ctrl + D` (Bỏ vùng chọn).
  - **Cấu trúc Layer**: Tạo `Layer 1` trống nằm phía trên layer gốc để chuẩn bị chạy Filter.

- **`[02:51]` — Sử dụng Vanishing Point Filter**:
  - **Công cụ / Menu**: `Filter > Vanishing Point`.
  - **Phím tắt**: `Alt + Ctrl + V`.
  - **Thao tác**: Dùng `Create Plane Tool` (`C`) click 4 điểm góc của mặt đường theo đúng góc phối cảnh để tạo ra lưới xanh (Grid). Khi lưới chuyển sang màu xanh dương/lưới hợp lệ, dán nội dung bằng `Ctrl + V`.
  - **Ghi chú từ giảng viên**: Kéo thả đoạn text/vạch kẻ vào lưới phối cảnh, hệ thống tự động bẻ góc theo không gian 3D. Nhấn `OK` để áp dụng.

- **`[04:22]` — Hòa trộn mặt đường với Blend If (Blending Options)**:
  - **Công cụ / Menu**: Double click vào khoảng trống của `Layer 1` để mở bảng `Layer Style`.
  - **Thông số chính xác**: 
    - Phần `Underlying Layer`: Kéo mũi tên bên tối sang phải (khoảng `55` đến `65`), giữ `Alt` để tách đôi mũi tên kéo rộng biên độ mượt mà (`smooth transition`).
  - **Ghi chú từ giảng viên**: Giúp vạch kẻ đường ăn nhập tự động vào các vết nứt, độ sần sùi và vùng tối của mặt đường gốc.

- **`[05:36]` — Thêm Text (STOP) và áp dụng Vanishing Point tương tự**:
  - **Công cụ / Menu**: `Horizontal Type Tool` (T), gõ chữ `STOP`, tạo `Layer 1` mới.
  - **Thao tác**: Copy vùng chọn text, mở `Filter > Vanishing Point` (`Alt + Ctrl + V`), dán `Ctrl + V`, kéo xuống mặt đường. Dùng `Ctrl + T` (giữ `Shift` để scale tỷ lệ) nếu chữ quá nhỏ.

- **`[07:44]` — Bài tập nâng cao: Mockup hộp 3D (Cardboard Box)**:
  - **Mục tiêu**: Áp dụng pattern lên bề mặt hộp carton khi không có file mockup dựng sẵn.
  - **Công cụ / Menu**: `Pen Tool` (P) vẽ chính xác từng mặt của hộp, lưu lại path tên `box`.
  - **Thao tác Pattern**: 
    - Chọn pattern (`Ctrl + A`, `Ctrl + C`).
    - Dùng `Pen Tool` tạo vùng chọn từng mặt hộp, chuột phải chọn `Make Selection` (Feather: `0px`), `Ctrl + J` tách layer, sau đó dùng `Alt + Click` tạo **Clipping Mask** áp pattern vào hình khối hộp.
    - Chỉnh `Blend Mode` thành `Multiply`, kết hợp tinh chỉnh `Blend If` (Underlying Layer) và giảm `Opacity` xuống `75%` để đạt độ chân thực cao nhất theo hướng ánh sáng.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi viền trắng/thô cứng**: Do không dùng `Alt` tách đôi mũi tên trong bảng *Blend If (Underlying Layer)*. Luôn giữ `Alt` để kéo tách thanh trượt tạo độ mờ chuyển tiếp (feather).
- **Lỗi lệch phối cảnh 3D**: Khi vẽ lưới `Vanishing Point`, 4 điểm mốc không bắt khớp chính xác vào các đường biên góc cạnh của vật thể (cạnh tường, mép đường, góc hộp).
- **Lỗi đè pixel gốc**: Quên tạo layer trống (`Layer new`) trước khi chạy Filter Vanishing Point khiến hình ảnh bị ghi đè trực tiếp lên Background gốc.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc cấu trúc PSD bằng `ag-psd`
```python
import ag_psd
import cv2
import numpy as np

psd = ag_psd.read_psd('box_mockup.psd')


# Duyệt tìm layer và lấy ảnh (canvas/channels/mask)
def get_layer_image(layer):
  # ag-psd cung cấp mảng pixel rgba trong layer.canvas
  if hasattr(layer, 'canvas') and layer.canvas is not None:
    return np.array(layer.canvas)
  return None
```

### 4.2. Xây dựng Vanishing Point Homography / Perspective Warp trong OpenCV
Để tái tạo hiệu ứng phối cảnh 3D (Vanishing Point projection) trong Python, thay vì dùng filter UI của Photoshop, ta sử dụng phép biến đổi phối cảnh `cv2.getPerspectiveTransform` và `cv2.warpPerspective`:

```python
# 1. Định nghĩa 4 điểm nguồn (hình chữ nhật phẳng của texture/pattern)
pts_src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])

# 2. Định nghĩa 4 điểm đích trên mặt phẳng 3D của ảnh gốc (ví dụ: mặt đường hoặc mặt hộp)
pts_dst = np.float32([[x1, y1], [x2, y2], [x3, y3], [x4, y4]])

# 3. Tính toán ma trận Homography
M = cv2.getPerspectiveTransform(pts_src, pts_dst)

# 4. Warp texture lên góc phối cảnh
warped = cv2.warpPerspective(pattern_img, M, (img_w, img_h))
```

### 4.3. Mô phỏng Blend Mode `Multiply` và `Blend If` (Underlying Layer)
```python
def apply_multiply_and_blend_if(base_img, overlay_img, low_thresh=55, high_thresh=255):
  # Chuẩn hóa về float [0, 1]
  base = base_img.astype(float) / 255.0
  overlay = overlay_img.astype(float) / 255.0

  # Blend Mode: Multiply
  blended = base * overlay

  # Mô phỏng Blend If (Underlying Layer trên kênh độ sáng Grayscale của base_img)
  gray_base = cv2.cvtColor(base_img, cv2.COLOR_BGR2GRAY)
  mask = (gray_base >= low_thresh) & (gray_base <= high_thresh)
  mask_3ch = np.stack([mask, mask, mask], axis=-1)

  # Giữ nguyên pixel nền ở các vùng ngoài ngưỡng blend if
  result = np.where(mask_3ch, blended * 255, base_img).astype(np.uint8)
  return result
```

### 4.4. Lưu ý kỹ thuật khi tự động hóa
- **Vanishing Point tự động**: OpenCV không có sẵn công cụ trực quan để "bắt điểm tụ" như Photoshop UI. Pipeline Python yêu cầu tọa độ điểm đích (`pts_dst`) phải được định nghĩa trước thông qua bounding box hoặc AI object detection (ví dụ: mô hình dự đoán mặt phẳng 3D/Surface Normal Estimation).
- **Clipping Mask**: Trong `ag-psd`, layer có thuộc tính `clipped = True` nghĩa là nó áp dụng Clipping Mask lên layer liền kề bên dưới. Khi render ảnh bằng Python, cần nhân ma trận alpha channel tương ứng.
