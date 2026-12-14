Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật Photoshop và Computer Vision được biên soạn từ nội dung bài học:

---

# Bài 26: Giới thiệu về Blending Modes

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu bản chất lý thuyết hoạt động, cách phân chia 6 nhóm Blending Modes (27 chế độ) trong Photoshop và nắm rõ các mode cốt lõi thường dùng nhất (`Multiply`, `Screen`, `Overlay`, `Soft Light`, `Color`, `Luminosity`).
- **Kỹ thuật cốt lõi**: 
  - Cơ chế tương tác toán học giữa **Layer Blend** (layer hiệu ứng phía trên) và **Layer Gốc** (layer nền phía dưới).
  - Phân nhóm Blending Modes theo tác động hình ảnh và màu sắc (Normal, Darken, Lighten, Contrast, Inversion, Component).
  - Quy tắc xử lý điểm ảnh trắng (`#FFFFFF`) và đen (`#000000`) trong các chế độ hòa trộn phổ biến.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu tổng quan Blending Modes**:
  - **Mục đích**: Làm quen với khái niệm hòa trộn layer nhằm tạo ra các hiệu ứng hình ảnh và màu sắc nghệ thuật.
  - **Ví dụ thực tế**: Kết hợp layer ảnh gốc (người nhảy) với layer hiệu ứng khói tím (`Layer 1` ở trên, `Background` ở dưới).

- **`[01:05]` — Áp dụng Blending Mode Screen**:
  - **Công cụ / Menu**: Bảng Layers > Dropdown Blend Mode.
  - **Thao tác**: Chọn layer hiệu ứng phía trên (`Layer 1`), đổi Blend Mode từ `Normal` sang `Screen`.
  - **Hiệu quả**: Xóa bỏ hoàn toàn phần nền đen (`#000000`) của layer khói, giữ lại và làm sáng các phần màu tím/sáng hòa quyện vào layer nền.

- **`[01:31]` — Lý thuyết cốt lõi về cơ chế hoạt động**:
  - **Cấu trúc Layer**: 
    - Layer trên: **Layer Blend** (layer chứa hiệu ứng, khói, texture, màu sắc).
    - Layer dưới: **Layer Gốc** (layer hình ảnh nền cơ bản).
  - **Quy tắc**: Lấy thông tin màu sắc/ánh sáng của **Layer Blend** tác động trực tiếp lên **Layer Gốc** để sinh ra **Layer Kết Quả**.

- **`[02:35]` — Tổng quan 27 Blending Modes trong Photoshop**:
  - **Phím tắt mở bảng Layers**: `F7` (Windows).
  - **Lưu ý giảng viên**: Không cần nhớ hết 27 chế độ một cách máy móc, chỉ tập trung vào các nhóm và các mode tiêu biểu thường dùng thực tế.

- **`[04:43]` — Phân chia 6 nhóm Blending Modes**:
  1. **Normal** (`Normal`, `Dissolve`)
  2. **Darken** (`Darken`, `Multiply`, `Color Burn`, `Linear Burn`, `Darker Color`)
  3. **Lighten** (`Lighten`, `Screen`, `Color Dodge`, `Linear Dodge (Add)`, `Lighter Color`)
  4. **Contrast** (`Overlay`, `Soft Light`, `Hard Light`, `Vivid Light`, `Linear Light`, `Pin Light`, `Hard Mix`)
  5. **Inversion** (`Difference`, `Exclusion`, `Subtract`, `Divide`)
  6. **Component** (`Hue`, `Saturation`, `Color`, `Luminosity`)

- **`[05:00]` — Nhóm 1: NORMAL (`Normal`, `Dissolve`)**:
  - **Đặc điểm**: Giữ nguyên pixels, chỉ can thiệp khi giảm `Opacity` (Normal làm mờ đều, Dissolve tạo hiệu ứng hạt phân rã).

- **`[08:04]` — Nhóm 2: DARKEN (Tiêu biểu: `Multiply`)**:
  - **Nguyên lý**: Làm tối hình ảnh. Màu trắng thuần (`#FFFFFF`, Brightness 100%) bị **xóa bỏ/trắng suốt**; màu đen (`#000000`) giữ nguyên và làm tối toàn bộ dải màu.
  - **Mode hay dùng**: `Multiply`, `Color Burn`.

- **`[09:41]` — Nhóm 3: LIGHTEN (Tiêu biểu: `Screen`)**:
  - **Nguyên lý**: Làm sáng hình ảnh (trái ngược hoàn toàn với Darken). Màu đen thuần (`#000000`, Brightness 0%) bị **xóa bỏ/trong suốt**; màu trắng (`#FFFFFF`) làm sáng rực hình ảnh.
  - **Mode hay dùng**: `Screen` (dùng rất nhiều cho khói, lửa, hiệu ứng ánh sáng).

- **`[11:09]` — Nhóm 4: CONTRAST (Tiêu biểu: `Overlay`, `Soft Light`)**:
  - **Nguyên lý**: Tăng độ tương phản bằng cách làm tối phần tối hơn và làm sáng phần sáng hơn. Giá trị trung gian xám 50% (`#808080`, Brightness 50%) bị **xóa bỏ/trong suốt**.
  - **Mode hay dùng**: 
    - `Overlay`: Tăng tương phản mạnh.
    - `Soft Light`: Phiên bản nhẹ nhàng, êm dịu hơn của `Overlay`.

- **`[14:04]` — Nhóm 6: COMPONENT (Tiêu biểu: `Color`, `Luminosity`)**:
  - **Thao tác**: Thêm Adjustment Layer > `Color Lookup…` (LUT).
  - **Mode hay dùng**:
    - `Color`: Chỉ lấy thông tin **màu sắc (Color)** từ layer trên, giữ nguyên độ sáng (Luminosity) của layer gốc.
    - `Luminosity`: Chỉ lấy thông tin **độ sáng (Brightness)** từ layer trên, giữ nguyên màu sắc của layer gốc.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bị bệt màu / ám màu nặng**:
  - *Nguyên nhân*: Chọn nhầm nhóm chế độ (ví dụ dùng `Color Burn` thay vì `Multiply`, hoặc dùng sai layer blend chứa nền xám/màu thay vì nền đen/trắng).
- **Lỗi lộ viền đen / viền trắng hiệu ứng (Khói/Lửa)**:
  - *Nguyên nhân*: File ảnh hiệu ứng không phải nền đen thuần (`#000000`) khi dùng `Screen`, hoặc không phải nền trắng thuần (`#FFFFFF`) khi dùng `Multiply`.
- **Checklist trước khi chốt file**:
  - Đảm bảo Layer Blend nằm đúng phía trên Layer Gốc.
  - Kiểm tra giá trị màu nền của asset hiệu ứng (dùng công cụ Dropper `I` kiểm tra thông số RGB/Brightness trong Color Picker).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc và phân tích cấu trúc PSD (`ag-psd`)
```python
import agpsd
import cv2
import numpy as np

# Đọc file PSD chứa các layer và blend mode
psd = agpsd.read_psd('path_to_file.psd')

for layer in psd.layers:
    layer_name = layer.name
    blend_mode = layer.blend_mode  # Ví dụ: 'screen', 'multiply', 'overlay'
    opacity = layer.opacity        # Giá trị từ 0.0 đến 1.0
    image_data = layer.image       # Numpy array (RGBA)
```

### 4.2. Xây dựng công thức Blend Modes bằng Python/OpenCV (`cv2`, `numpy`)
Công thức toán học cơ bản cho các Blending Mode cốt lõi (chuẩn hóa giá trị pixel về dải `[0.0, 1.0]`):

```python
def blend_multiply(base, blend):
    # Multiply: Base * Blend
    return base * blend

def blend_screen(base, blend):
    # Screen: 1 - (1 - Base) * (1 - Blend)
    return 1.0 - (1.0 - base) * (1.0 - blend)

def blend_overlay(base, blend):
    # Overlay: Kết hợp Multiply cho vùng tối và Screen cho vùng sáng
    mask = base < 0.5
    result = np.empty_like(base)
    result[mask] = 2.0 * base[mask] * blend[mask]
    result[~mask] = 1.0 - 2.0 * (1.0 - base[~mask]) * (1.0 - blend[~mask])
    return result

def blend_color(base, blend):
    # Chuyển đổi qua không gian màu LAB để tách Luminosity và Color
    base_lab = cv2.cvtColor(base, cv2.COLOR_BGR2LAB)
    blend_lab = cv2.cvtColor(blend, cv2.COLOR_BGR2LAB)
    
    # Lấy kênh L (Brightness) của base, kênh A và B của blend
    base_lab[:, :, 0] = blend_lab[:, :, 0] # Thực tế Luminosity lấy từ base, giữ a b từ blend tuỳ chiều
    # Lưu ý: Mode 'Color' lấy L từ base, a/b từ blend. Mode 'Luminosity' lấy L từ blend, a/b từ base.
    return cv2.cvtColor(base_lab, cv2.COLOR_LAB2BGR)
```

### 4.3. Lưu ý kỹ thuật khi tự động hóa
- **Định dạng màu (Color Space)**: OpenCV mặc định xử lý ảnh dưới dạng `BGR` và kiểu dữ liệu `uint8` (`0-255`), cần chuyển sang kiểu `float32` (`0.0-1.0`) trước khi tính toán công thức toán học của Blending Mode để tránh hiện tượng tràn số (overflow) hoặc cắt cụt dữ liệu (clipping).
- **Alpha Channel**: Khi ghép layer, luôn phải nhân với hệ số `Opacity` và xử lý mặt nạ alpha blending (`Alpha Compositing`) chính xác tương tự cơ chế xếp lớp của Photoshop.
