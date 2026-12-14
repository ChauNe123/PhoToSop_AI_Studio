Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật được biên soạn từ video bài học **Bài 15: Các thao tác Transform**:

---

# Bài 15: Các thao tác Transform

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Làm chủ toàn bộ hệ thống lệnh biến đổi hình học (**Transform**) trong Photoshop gồm Phóng to/Thu nhỏ (*Scale*), Xoay (*Rotate*), Nghiêng (*Skew*), Biến đổi góc độ (*Distort / Perspective*), Biến dạng uốn cong (*Warp*) và Lật đối xứng (*Flip*).
- **Kỹ thuật cốt lõi**: 
  - Mở khóa Background layer / Convert to Smart Object để bảo toàn chất lượng ảnh khi scale nhiều lần.
  - Sử dụng phím tắt bổ trợ (`Shift`, `Alt`, `Ctrl`) để điều chỉnh tâm biến đổi (*Reference Point*) và tỷ lệ.
  - Ứng dụng lệnh *Distort* kết hợp *Layer Style Blending Options (Underlying Layer)* để ghép ảnh lên tường gạch chân thực.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:16]` — Mở ảnh & Xử lý Layer Background gốc**:
  - **Công cụ / Menu**: `Layer` > `New` > `Layer from Background` hoặc click trực tiếp biểu tượng ổ khóa ở bảng Layer.
  - **Ghi chú từ giảng viên**: Ảnh mở mặc định ở dạng *Background* bị khóa, không thể dùng *Move Tool* hoặc *Transform* nếu chưa mở khóa hoặc chuyển thành *Smart Object*.

- **`[01:24]` — Tạo nền trắng bên dưới (Solid Color)**:
  - **Công cụ / Menu**: Bảng Layer > Biểu tượng *Create new fill or adjustment layer* > `Solid Color`.
  - **Thông số chính xác**: Chọn màu trắng `#FFFFFF` cho layer nền, kéo layer hình mèo xuống phía trên layer màu trắng.

- **`[01:52]` — Kích hoạt lệnh Free Transform**:
  - **Công cụ / Menu**: `Edit` > `Free Transform`
  - **Phím tắt**: `Ctrl + T` (Windows) / `Cmd + T` (macOS).
  - **Ghi chú từ giảng viên**: Hiển thị khung bounding box gồm 4 ô vuông ở góc và 4 ô vuông ở giữa các cạnh.

- **`[02:27]` — Lệnh Scale (Phóng to / Thu nhỏ)**:
  - **Thao tác**: Rê chuột vào ô vuông góc, giữ chuột và kéo để thu nhỏ/phóng to.
  - **Mẹp phím tắt**: 
    - Kéo bình thường: Giữ nguyên tỷ lệ gốc (*Proportional*).
    - Giữ `Shift` + kéo: Scale tự do (có thể làm méo tỷ lệ ảnh).
    - Giữ `Alt` + kéo từ góc: Phóng to/thu nhỏ đồng tâm (lấy tâm hiện tại làm gốc).
  - **Chấp nhận / Hủy**: Nhấn dấu tích (✓) trên thanh Options hoặc nhấn `Enter` (`Esc` để hủy).

- **`[03:31]` — Bảo toàn chất lượng ảnh bằng Smart Object**:
  - **Công cụ / Menu**: Chuột phải vào Layer hình mèo > `Convert to Smart Object`.
  - **Ghi chú từ giảng viên**: Giúp thu nhỏ rồi phóng to lại không bị mất chi tiết (mất nét).

- **`[04:02]` — Thay đổi tâm biến đổi (Reference Point)**:
  - **Thao tác**: Nhìn vào biểu tượng tâm hình tròn trong khung Transform (hoặc bật biểu tượng *Toggle reference point location* trên thanh Options). Giữ `Alt` và click chuột vào bất kỳ vị trí nào trên ảnh (ví dụ: mũi chú mèo) để đổi tâm, sau đó Scale từ góc sẽ thu phóng hướng về đúng tâm đó.

- **`[05:46]` — Lệnh Rotate (Xoay)**:
  - **Công cụ / Menu**: `Edit` > `Transform` > `Rotate` hoặc rê chuột ra ngoài góc bounding box (xuất hiện mũi tên cong 2 chiều).
  - **Thông số chính xác**: Nhập trực tiếp góc xoay trên thanh Options (ví dụ: `45°`).
  - **Mẹo phím tắt**: Giữ `Shift` khi xoay để khóa bước nhảy góc 15°.

- **`[07:18]` — Lệnh Skew (Nghiêng)**:
  - **Công cụ / Menu**: `Edit` > `Transform` > `Skew`.
  - **Mẹo phím tắt**: Giữ `Ctrl` + kéo điểm giữa cạnh biên để làm nghiêng trượt. Giữ thêm `Shift` (`Ctrl + Shift`) để giới hạn trượt theo phương ngang hoặc dọc cố định.

- **`[08:28]` — Lệnh Perspective (Biến đổi phối cảnh)**:
  - **Công cụ / Menu**: `Edit` > `Transform` > `Perspective`.
  - **Thao tác**: Kéo góc bất kỳ để tạo hiệu ứng thu hẹp/mở rộng không gian (phối cảnh 1 điểm tụ).

- **`[09:19]` — Lệnh Distort (Biến đổi góc tự do)**:
  - **Công cụ / Menu**: `Edit` > `Transform` > `Distort`.
  - **Thao tác**: Giữ `Ctrl` + kéo từng góc độc lập để áp ảnh graffiti lên tường gạch phối cảnh không gian ngõ hẻm (`[09:44]`).

- **`[10:37]` — Hòa trộn ảnh Graffiti vào tường gạch (Layer Style Blend If)**:
  - **Công cụ / Menu**: Double-click vào layer Graffiti mở bảng *Layer Style* > *Blending Options* > *Blend If: Gray* > *Underlying Layer*.
  - **Thao tác**: Giữ phím `Alt` tách thanh trượt đen của *Underlying Layer* để loại bỏ các vùng tối của tường gạch xuyên qua graffiti, tạo độ bám dính chân thực lên bề mặt gạch thô.

- **`[11:06]` — Các lệnh phụ trợ (Rotate 180°, Flip Horizontal / Vertical)**:
  - **Công cụ / Menu**: Chuột phải trong khung Transform:
    - `Rotate 180°`: Xoay ngược đầu.
    - `Flip Horizontal`: Lật ngang gương.
    - `Flip Vertical`: Lật dọc.

- **`[11:41]` — Lệnh Warp (Biến dạng uốn cong)**:
  - **Công cụ / Menu**: `Edit` > `Transform` > `Warp`.
  - **Thao tác**: Kéo các thanh Handle hoặc lưới chia ô để bóp méo hình ảnh theo ý muốn (tạo hiệu ứng thấu kính cầu lồi/lõm).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi méo tỷ lệ ảnh**: Scale ảnh người hoặc động vật mà quên giữ nguyên tỷ lệ, khiến chủ thể bị béo/gầy bất thường. *Khắc phục*: Luôn kiểm tra khóa tỷ lệ (Aspect Ratio chain icon) trên thanh Options hoặc không bấm nhầm `Shift` khi kéo góc.
- **Lỗi vỡ hạt (Pixelation)**: Phóng to ảnh raster thông thường quá kích thước gốc. *Khắc phục*: Phải `Convert to Smart Object` trước khi transform.
- **Lỗi ghép phối cảnh lộ viền trắng/đen**: Khi dùng *Distort* hoặc *Perspective* ghép texture lên tường, cần kết hợp *Blend If* hoặc điều chỉnh *Blend Mode* (Multiply/Overlay) để texture hòa vào vân bề mặt vật liệu.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tự động hóa các thao tác Transform và Blend If trên file PSD bằng Python, ta sử dụng thư viện `ag-psd` để đọc/ghi cấu trúc và `OpenCV` (`cv2`) / `NumPy` để xử lý hình học:

### A. Xử lý đọc file PSD và lấy thông tin Layer bằng `ag-psd`
```python
from ag_psd import read_psd
import cv2
import numpy as np

psd = read_psd('path_to_file.psd', decode_pixel_data=True)

for layer in psd.layers:
  print(f'Layer Name: {layer.name}, Blend Mode: {layer.blend_mode}')
  # Lấy channel hình ảnh RGBA của layer
  if hasattr(layer, 'canvas') and layer.canvas is not None:
    # layer.canvas chứa dữ liệu pixel (RGBA)
    pass
```

### B. Tái tạo các phép Transform (Scale, Rotate, Perspective) bằng OpenCV
```python
# Đọc ảnh gốc
img = cv2.imread('image.jpg', cv2.IMREAD_UNCHANGED)
h, w = img.shape[:2]

# 1. SCALE (Phóng to / Thu nhỏ tỷ lệ)
scale_percent = 50  # Giảm 50%
new_w = int(w * scale_percent / 100)
new_h = int(h * scale_percent / 100)
scaled_img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)

# 2. ROTATE (Xoay góc a độ)
angle = 45
center = (w // 2, h // 2)
M_rot = cv2.getRotationMatrix2D(center, angle, 1.0)
rotated_img = cv2.warpAffine(img, M_rot, (w, h), flags=cv2.INTER_LINEAR)

# 3. PERSPECTIVE / DISTORT (Biến đổi 4 điểm phối cảnh)
# Định nghĩa 4 điểm nguồn (ảnh gốc) và 4 điểm đích (trên tường gạch)
pts_src = np.float32([[0, 0], [w, 0], [0, h], [w, h]])
pts_dst = np.float32([
    [100, 150],
    [400, 100],
    [80, 500],
    [420, 520],
])  # Ví dụ tọa độ bám tường
M_persp = cv2.getPerspectiveTransform(pts_src, pts_dst)
warped_img = cv2.warpPerspective(
    img, M_persp, (w, h), flags=cv2.INTER_LINEAR
)
```

### C. Tái tạo lệnh Blend If (Underlying Layer) bằng NumPy
```python
# Giả lập Blend If: Tách vùng tối từ ảnh nền (background) áp vào overlay
# underlying_img: ảnh tường gạch, overlay_img: ảnh graffiti đã warp
def apply_blend_if_gray(overlay, underlying, black_range=(0, 50)):
  # Chuyển underlying sang grayscale để tính độ sáng
  gray_bg = cv2.cvtColor(underlying, cv2.COLOR_BGR2GRAY)

  # Tạo mặt nạ dựa trên ngưỡng sáng của nền (Underlying Layer range)
  mask = cv2.inRange(gray_bg, black_range[0], black_range[1])
  mask_inv = cv2.bitwise_not(mask)

  # Trộn pixel giữ nguyên vân gạch tối
  result = overlay.copy()
  alpha = mask_inv / 255.0
  for c in range(3):
    result[:, :, c] = (
        overlay[:, :, c] * alpha + underlying[:, :, c] * (1 - alpha)
    )
  return result
```

### D. Lưu ý giới hạn tự động hóa:
- **Smart Object**: Khi scale nhiều lần trong Python, nếu không dùng thuật toán nội suy cao cấp (`cv2.INTER_LANCZOS4`), ảnh sẽ bị vỡ nét tương tự như Raster layer thông thường trong Photoshop.
- **Warp phức tạp**: Lệnh *Warp lưới* (Mesh Warp) trong Photoshop đòi hỏi thuật toán biến dạng lưới đa thức bậc cao (Thin Plate Splines hoặc Bezier Mesh), cần các thư viện chuyên dụng như `scipy.interpolate` để tái tạo chính xác hoàn toàn bằng code.
