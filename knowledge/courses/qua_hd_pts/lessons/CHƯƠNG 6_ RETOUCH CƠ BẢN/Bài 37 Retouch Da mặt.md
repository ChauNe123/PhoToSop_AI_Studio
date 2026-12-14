# Bài 37: Retouch Da mặt

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Làm sạch mụn, nếp nhăn, quầng thâm mắt trên khuôn mặt mẫu nhưng vẫn giữ được texture (kết cấu) tự nhiên của da, tránh bị bệt hay giả tạo.
- **Kỹ thuật cốt lõi**:
  - Tách kênh màu (`Black & White Adjustment Layer`) để làm nổi bật mụn/khuyết điểm trên da.
  - Sử dụng phi cấu trúc (`non-destructive workflow`) bằng cách tạo Layer mới (tích `Sample All Layers`) hoặc nhân bản layer gốc (`Ctrl + J`).
  - Các công cụ Retouch chuyên dụng: `Spot Healing Brush Tool`, `Healing Brush Tool`, `Patch Tool`.
  - Sử dụng tính năng `Fade Patch Selection` (`Edit > Fade Patch Selection`) và các **Blend Mode** (`Lighten`, `Darken`) trong Healing/Spot Healing để xử lý vùng sáng/tối cục bộ (mụn ruồi đen cần làm sáng hoặc mụn trắng cần làm tối).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[01:06]` — Quan sát tổng trạng ảnh mẫu**
  - **Mô tả**: Phân tích da mặt có nhiều mụn nhỏ, mụn lớn, vùng trán và mũi cần xử lý trước.

- **`[01:43]` — Tạo Adjustment Layer Black & White để lộ rõ mụn**
  - **Công cụ / Menu**: `Layer > New Adjustment Layer > Black & White`
  - **Thông số chính xác**: Giảm kênh `Reds` (khoảng `-154`), tăng nhẹ kênh `Yellows` (khoảng `133`) để tăng độ tương phản, làm mụn (sắc tố đỏ/vàng) hiển thị rõ hơn trên mặt nạ trắng đen.
  - **Ghi chú từ giảng viên**: Không đưa trực tiếp hình này cho mẫu xem (gây ác cảm), lớp này chỉ dùng làm công cụ hỗ trợ thị giác (`Guide Layer`).

- **`[02:46]` — Tạo Layer mới cho phương pháp non-destructive**
  - **Phím tắt**: Tạo layer mới trống trên bảng Layer (`Ctrl + Shift + N` hoặc click biểu tượng dấu cộng).
  - **Cấu trúc Layer**: Đặt layer mới **nằm dưới** lớp `Black & White Adjustment Layer` nhưng **nằm trên** `Background`.
  - **Tùy chọn công cụ**: Tích chọn **`Sample All Layers`** trên thanh Option bar của các công cụ Healing để lấy mẫu từ tầng gốc mà vẫn vẽ lên layer trống.

- **`[03:12]` — Sử dụng Spot Healing Brush Tool cho mụn nhỏ**
  - **Công cụ / Menu**: `Spot Healing Brush Tool` (phím tắt `J`)
  - **Cấu trúc**: Layer mới (tích `Sample All Layers`).
  - **Ghi chú từ giảng viên**: Thích hợp cho mụn nhỏ li ti. Nếu dùng cọ quá to so với vết mụn, vùng da xung quanh sẽ bị mềm mất texture tự nhiên.

- **`[04:08]` — Sử dụng Healing Brush Tool lấy mẫu thủ công**
  - **Công cụ / Menu**: `Healing Brush Tool` (phím tắt `J`)
  - **Phím tắt**: Giữ `Alt` + Click trái để lấy mẫu vùng da lân cận, sau đó tô đè lên vùng mụn.
  - **Ghi chú từ giảng viên**: Giúp giữ được texture da tốt hơn Spot Healing ở các vùng da có cấu trúc phức tạp.

- **`[05:41]` — Sử dụng Patch Tool trên layer nhân bản**
  - **Công cụ / Menu**: `Patch Tool` (phím tắt `J`)
  - **Phím tắt**: `Ctrl + J` để nhân đôi `Background` thành `Background copy`.
  - **Cấu trúc Layer**: Chạy Patch Tool trực tiếp trên layer `Background copy` (vì Patch Tool không hỗ trợ layer trống hoàn toàn).
  - **Ghi chú từ giảng viên**: Khoanh vùng mụn/khuyết điểm, giữ chuột trái kéo sang vùng da lành xung quanh để vá.

- **`[07:36]` — Tùy chỉnh Opacity sau khi Patch bằng lệnh Fade**
  - **Công cụ / Menu**: `Edit > Fade Patch Selection...`
  - **Phím tắt**: `Shift + Ctrl + F`
  - **Thông số chính xác**: `Opacity` từ `50%` đến `60%`, `Blend Mode: Normal`.
  - **Mẹo**: Nhấn `Ctrl + H` để ẩn tạm thời đường nét đứt (selection outline) nhằm quan sát độ tự nhiên, nhấn lại `Ctrl + H` để hiện lại, rồi bấm `OK`. Cuối cùng nhấn `Ctrl + D` để bỏ vùng chọn.

- **`[08:52]` — Chọn nhiều vùng mụn cùng lúc bằng Patch Tool**
  - **Phím tắt**: Giữ `Shift` khi vẽ để cộng dồn vùng chọn (dấu cộng xuất hiện trên icon con trỏ), sau đó kéo toàn bộ sang vùng da lân cận để vá một lần.

- **`[11:15]` — Xử lý nốt ruồi tối màu bằng Blend Mode Lighten**
  - **Công cụ / Menu**: `Healing Brush Tool` trên thanh Options bar chọn **`Mode: Lighten`**
  - **Ghi chú từ giảng viên**: Chế độ `Lighten` chỉ làm sáng các vùng tối hơn vùng xung quanh (như mụn ruồi đen, thâm), tuyệt đối không ảnh hưởng đến vùng da sáng xung quanh, giúp giữ nguyên vẹn texture.

- **`[12:51]` — Xử lý mụn trắng bằng Blend Mode Darken**
  - **Công cụ / Menu**: `Healing Brush Tool` hoặc `Spot Healing Brush Tool` trên thanh Options bar chọn **`Mode: Darken`**
  - **Ghi chú từ giảng viên**: Chế độ `Darken` chỉ tác động làm tối các điểm sáng hơn vùng xung quanh (như mụn đầu trắng, mụn mủ nhỏ), không làm biến dạng vùng da tối xung quanh.

- **`[15:56]` — Xử lý bọng mắt và nếp nhăn bằng Patch Tool và Fade**
  - **Cấu trúc Layer**: Nhân đôi layer gốc (`Ctrl + J`).
  - **Thao tác**: Dùng `Patch Tool` khoanh vùng bọng mắt/nếp nhăn sâu, kéo sang vùng da phẳng mịn lân cận (lưu ý tránh vùng bị out-of-focus của ống kính). Sau đó vào `Edit > Fade Patch Selection` giảm `Opacity` về khoảng `50%` để không làm mất hoàn toàn nếp nhăn tự nhiên của nam giới/phụ nữ lớn tuổi, tránh tạo mặt nạ sáp giả tạo.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Dấu hiệu làm sai**:
  - Da bị "nhựa", bệt màu, mất toàn bộ lỗ chân lông (pores) do cọ quá lớn hoặc Opacity 100% lặp lại nhiều lần.
  - Lộ viền ranh giới (patch edges) do kéo mẫu từ vùng sáng khác biệt độ phơi sáng sang vùng tối.
- **Checklist kiểm tra trước khi chốt file**:
  - Bật/tắt group layer xử lý (`Before / After`) để kiểm tra độ chân thực.
  - Kiểm tra xem các khối cơ bản của khuôn mặt (sống mũi, gò má, cằm) có bị phẳng đi do lạm dụng Healing Brush hay không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1 Đọc và phân tích cấu trúc PSD bằng `ag-psd`
```python
import ag_psd
import cv2
import numpy as np

psd = ag_psd.read_psd('path_to_file.psd')


# Duyệt qua các layer để tìm layer trống hoặc layer nhân bản
def find_layers(layer):
  if hasattr(layer, 'layers') and layer.layers:
    for child in layer.layers:
      find_layers(child)
  else:
    print(layer.name, layer.blendMode)


find_layers(psd)
```

### 4.2 Tái tạo hiệu ứng Black & White Adjustment Layer
```python
def apply_black_and_white(img_bgr, red_weight=-1.54, yellow_weight=1.33):
  # Tách kênh BGR sang LAB hoặc giữ nguyên cộng trừ kênh
  b, g, r = cv2.split(img_bgr.astype(np.float32))
  # Giả lập công thức điều chỉnh kênh màu R và Y
  bw = 0.3 * r + 0.59 * g + 0.11 * b
  bw = bw + red_weight * (r - g) + yellow_weight * (g - b)
  bw = np.clip(bw, 0, 255).astype(np.uint8)
  return cv2.merge([bw, bw, bw])
```

### 4.3 Tái tạo Blend Mode Lighten / Darken (Spot/Healing Brush logic)
Trong OpenCV, việc thay thế vùng khuyết điểm bằng texture xung quanh kết hợp blend mode thực hiện thông qua **Poisson Image Editing (`cv2.seamlessClone`)** hoặc toán tử toán học:
```python
def apply_blend_mode(base, patch, mode='lighten'):
  if mode == 'lighten':
    return np.maximum(base, patch)
  elif mode == 'darken':
    return np.minimum(base, patch)
  elif mode == 'screen':
    return 255 - (255 - base) * (255 - patch) / 255.0
  return patch
```

### 4.4 Lưu ý kỹ thuật khi tự động hóa
- **Healing Brush / Patch Tool** trong Photoshop dựa trên thuật toán nội suy gradient (như Seamless Cloning kết hợp Matching Texture). OpenCV có hàm `cv2.inpaint(img, mask, inpaintRadius, flags=cv2.INPAINT_TELEA)` hoặc `cv2.seamlessClone` để xấp xỉ bước này nhưng cần cung cấp `mask` chính xác của mụn.
- Việc tự động hóa hoàn toàn việc nhận diện mụn nhỏ có thể dùng **Laplacian Variance** kết hợp ngưỡng biên độ màu cục bộ (`Adaptive Thresholding` trên không gian LAB) để tự tạo mask mụn thay vì khoanh tay.
