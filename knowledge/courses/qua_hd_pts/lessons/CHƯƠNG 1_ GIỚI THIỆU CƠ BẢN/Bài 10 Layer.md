# Bài 10: Layer

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu sâu sắc bản chất hệ thống Layer trong Photoshop thông qua mô hình ghép cảnh kỹ xảo điện ảnh (VFX compositing), nắm vững các thao tác cơ bản (sắp xếp, ẩn/hiện, group, duplicate, properties), phân biệt chi tiết giữa `Opacity` và `Fill`, cùng các tính năng khóa layer (Lock Transparent, Lock Image, Lock Position, Lock Artboard).
- **Kỹ thuật cốt lõi**: Quản lý ngăn xếp Layer Stack, Non-destructive editing (chỉnh sửa không phá hủy bằng mắt layer và adjustment layer), Layer Group (Ctrl + G, Ctrl + Shift + G), Clipping / Layer Mask fundamentals, và tính năng phân tách khung làm việc Artboard.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Nội dung**: Giới thiệu về Bài 10: Layer - phần quan trọng bậc nhất trong Photoshop, quyết định hiệu quả làm việc. Lấy ví dụ minh họa quy trình làm kỹ xảo phim Harry Potter (VFX composite từ nhiều lớp quay thực tế, phông xanh, background, color grading).

- **`[03:35]` — Khám phá cách hoạt động cơ bản của Layer**:
  - **Công cụ / Menu**: Bảng `Layer` (`Window > Layers`), Canvas chứa các hình cơ bản (Ellipse màu đỏ, Polygon vàng, Rectangle xanh).
  - **Thứ tự Layer**: Layer nằm trên cùng (`Ellipse 1` - đỏ) sẽ đè/che phủ các layer nằm bên dưới (`Polygon 1` - vàng, `Rectangle 1` - xanh, `Layer 0` - nền trắng).
  - **Thao tác**: Kéo thả layer lên/xuống để thay đổi thứ tự hiển thị. Dùng icon con mắt (Toggle layer visibility) để ẩn/hiện layer tạm thời mà không xóa dữ liệu (Non-destructive).

- **`[06:49]` — Quản lý Layer Group**:
  - **Công cụ / Menu**: Bảng `Layers`, Menu tùy chọn di chuyển (`Auto-Select: Layer` hoặc `Group` trên thanh Option).
  - **Phím tắt**: `Ctrl + G` (Group các layer được chọn), `Ctrl + Shift + G` (Ungroup).
  - **Mẹo**: Khi chọn nhiều layer riêng biệt giữ `Ctrl`, chọn liên tục một dải layer giữ `Shift`.

- **`[08:02]` — Nhân bản và chỉnh sửa thuộc tính Layer**:
  - **Phím tắt / Thao tác**: Giữ `Alt` + click kéo layer trên Canvas hoặc bảng Layers để duplicate (`Ellipse 1 copy`).
  - **Bảng Properties**: `Window > Properties`. Tại mục `Appearance > Fill`, click đổi mã màu (chọn màu tím cho hình tròn mới).

- **`[11:20]` — Khám phá hàng icon công cụ dưới bảng Layer**:
  - **`[11:47]` — Add a layer style (`fx`)**: Thêm hiệu ứng như `Outer Glow` (phát sáng viền ngoài) hoặc `Stroke` (viền nét) với các thông số Blend Mode (`Screen`/`Normal`), Opacity, Size, Position (`Outside`/`Inside`).
  - **`[14:27]` — Create new fill or adjustment layer**: Thêm adjustment layer như `Brightness/Contrast`, `Hue/Saturation`, `Color Balance` để điều chỉnh màu sắc/độ sáng cho toàn bộ layer bên dưới nó.
  - **`[16:38]` — Create a new group (`📁`)**: Tạo nhóm chứa các layer.
  - **`[17:18]` — Create a new layer (`➕`)**: Tạo layer trống mới (dùng để vẽ/tô màu tránh ảnh hưởng trực tiếp đến hình gốc).
  - **`[18:17]` — Delete layer (`🗑️`)**: Xóa layer hoặc hiệu ứng (`Delete Layer`).

- **`[18:37]` — Các thuộc tính khóa Layer (Lock Properties)**:
  - **`[19:22]` — Lock Transparent pixels (`🏁`)**: Khóa vùng trong suốt, chỉ cho phép tô màu/vẽ lên những vùng đã có pixel.
  - **`[17:40]` — Lock Image pixels (`🖌️`)**: Khóa pixel hình ảnh, không cho phép dùng cọ vẽ (`Brush`) hay tẩy (`Eraser`) tác động lên nội dung hình, nhưng vẫn cho phép di chuyển.
  - **`[22:41]` — Lock Position (`✥`)**: Khóa vị trí, không cho phép di chuyển layer bằng công cụ `Move Tool`, nhưng vẫn cho phép vẽ/tô màu bình thường.
  - **`[23:17]` — Lock Artboards / Prevent auto nesting (`🔲`)**: Khóa không cho phép kéo đối tượng ra ngoài hoặc vào trong Artboard/Frame.
  - **`[27:16]` — Lock All (`🔒`)**: Khóa toàn bộ (không di chuyển, không vẽ, không chỉnh sửa).

- **`[23:24]` — Sử dụng Artboard**:
  - **Tạo mới**: `File > New`, tích chọn `Artboards`. Cho phép quản lý nhiều khung canvas (tờ giấy thiết kế) độc lập trong cùng một file PSD.

- **`[29:28]` — Phân biệt `Opacity` và `Fill`**:
  - **Chức năng chung**: Giảm độ mờ của layer.
  - **Khác biệt cốt lõi**:
    - `Opacity`: Giảm độ mờ của toàn bộ layer (bao gồm cả nội dung hình ảnh/chữ và toàn bộ các hiệu ứng Layer Style `fx` đi kèm như Drop Shadow, Stroke).
    - `Fill`: Chỉ giảm độ mờ của phần nội dung gốc (màu của chữ/hình), **giữ nguyên hoàn toàn** các hiệu ứng Layer Style (`fx` như Drop Shadow, Outer Glow).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi nhầm lẫn Opacity và Fill**: Khi làm chữ đổ bóng (`Drop Shadow`), nếu muốn chữ mờ đi nhưng bóng đổ vẫn đậm nét, tuyệt đối dùng `Fill`, nếu dùng `Opacity` bóng đổ sẽ bị mờ theo chữ.
- **Lỗi không vẽ được lên layer**: Kiểm tra xem layer hiện tại có đang bị bật nhầm chế độ `Lock Image pixels` hay `Lock All` không (kiểm tra biểu tượng ổ khóa trên bảng Layers).
- **Kiểm tra trước khi chốt file**: Đảm bảo các layer quan trọng đã được đặt tên rõ ràng, Gom nhóm (`Group`) logic, ẩn các layer nháp hoặc layer test không cần thiết.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD bằng `ag-psd`
```python
import numpy as np
from ag_psd import read_psd, write_psd

# Đọc file PSD
psd = read_psd("template.psd", load_layers=True)


# Duyệt qua các layer và kiểm tra trạng thái khóa, ẩn/hiện, opacity
def inspect_layers(layers):
    for layer in layers:
        print(f"Layer: {layer.name}, Visible: {layer.visible}, Opacity: {layer.opacity}")
        if hasattr(layer, "children") and layer.children:
            inspect_layers(layer.children)


inspect_layers(psd.layers)
```

### 4.2. Xử lý đồ họa & Alpha Compositing tương đương Photoshop
```python
import cv2
from PIL import Image, ImageEnhance


# 1. Giảm Opacity / Fill của một layer ảnh (RGBA)
def apply_opacity(image_rgba, opacity_percent):
    alpha = image_rgba[:, :, 3].astype(float) * (opacity_percent / 100.0)
    image_rgba[:, :, 3] = alpha.astype(np.uint8)
    return image_rgba


# 2. Tạo Adjustment Layer Brightness/Contrast tương đương Photoshop
def adjust_brightness_contrast(image_bgr, brightness=0, contrast=0):
    # brightness, contrast range: [-100, 100]
    if brightness != 0:
        if brightness > 0:
            shadow = brightness
            highlight = 255
        else:
            shadow = 0
            highlight = 255 + brightness
        alpha_b = (highlight - shadow) / 255.0
        gamma_b = shadow
        image_bgr = cv2.addWeighted(image_bgr, alpha_b, image_bgr, 0, gamma_b)

    if contrast != 0:
        f = 131 * (contrast + 127) / (127 * (131 - contrast))
        image_bgr = cv2.addWeighted(image_bgr, f, image_bgr, 0, 127 * (1 - f))

    return image_bgr


# 3. Ghép nhiều lớp layer (Alpha Compositing theo thứ tự từ dưới lên)
def composite_layers(background_rgba, foreground_rgba, pos_x, pos_y):
    bh, bw = background_rgba.shape[:2]
    fh, fw = foreground_rgba.shape[:2]

    # Cắt vùng giao nhau hoặc đặt vào tọa độ (pos_x, pos_y)
    x1, y1 = max(0, pos_x), max(0, pos_y)
    x2, y2 = min(bw, pos_x + fw), min(bh, pos_y + fh)

    if x1 >= x2 or y1 >= y2:
        return background_rgba

    fx1, fy1 = x1 - pos_x, y1 - pos_y
    fx2, fy2 = fx1 + (x2 - x1), fy1 + (y2 - y1)

    fg_crop = foreground_rgba[fy1:fy2, fx1:fx2]
    bg_crop = background_rgba[y1:y2, x1:x2]

    alpha_fg = fg_crop[:, :, 3:4].astype(float) / 255.0
    alpha_bg = bg_crop[:, :, 3:4].astype(float) / 255.0

    out_color = (
        fg_crop[:, :, :3] * alpha_fg + bg_crop[:, :, :3] * (1 - alpha_fg)
    )
    out_alpha = alpha_fg + alpha_bg * (1 - alpha_fg)

    result_crop = np.dstack(
        [out_color, np.clip(out_alpha * 255, 0, 255).astype(np.uint8)]
    )
    background_rgba[y1:y2, x1:x2] = result_crop
    return background_rgba
```

### 4.3. Lưu ý kỹ thuật khi tự động hóa
- **Blend Mode**: Các chế độ như `Screen`, `Multiply`, `Overlay` trong OpenCV/NumPy đòi hỏi chuyển đổi không gian màu về float `[0, 1]` và áp dụng công thức toán học chuẩn tương ứng của Adobe Photoshop.
- **Layer Style (`fx`)**: Các hiệu ứng phức tạp như `Drop Shadow` hay `Outer Glow` cần được giả lập bằng toán tử Gaussian Blur trên kênh Alpha kết hợp dịch chuyển tọa độ (offset).
