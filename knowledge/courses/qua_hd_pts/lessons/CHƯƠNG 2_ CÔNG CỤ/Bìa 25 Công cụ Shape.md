Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật về bài học **Công cụ Shape** trong Photoshop, được biên soạn dựa trên phân tích toàn diện thao tác hình ảnh, âm thanh và quy đổi sang pipeline tự động hóa.

---

# Bài 25: Công cụ Shape

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Nắm vững nhóm công cụ Shape (`U`), hiểu sâu về cơ chế Path, Stroke, Fill, định dạng góc bo tròn (Corner Radius), tuỳ chỉnh đường viền (Stroke Options), và kỹ thuật tạo Custom Shape từ văn bản vector (`Convert to Shape`).
- **Kỹ thuật cốt lõi**:
  - Quản lý thuộc tính Shape qua bảng `Properties` (Fill, Stroke, Width, Align, Caps, Corners).
  - Sử dụng phím bổ trợ khi vẽ (`Shift` giữ tỉ lệ/vuông, `Alt` vẽ từ tâm).
  - Xử lý hiệu ứng chữ đục thủng background (Knockout/Shallow/Deep, Layer Fill 0% kết hợp Layer Mask).
  - Tạo app icon phản chiếu (Glossy effect) với Gradient và Clipping Mask.
  - Chuyển text thành vector path và lưu thành Custom Shape.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:34]` — Kích hoạt Shape Tool**:
  - **Công cụ / Menu**: `Rectangle Tool` (nhóm Shape Tools) trên Toolbar.
  - **Phím tắt**: Phím `U` (nhấn giữ `Shift + U` để chuyển đổi qua lại giữa các shape: Rectangle, Ellipse, Triangle, Polygon, Line, Custom Shape).

- **`[01:08]` — Vẽ hình chữ nhật / hình vuông chuẩn tỉ lệ**:
  - **Thao tác chuột**: Click giữ chuột trái và kéo ra vùng canvas.
  - **Phím tắt**: 
    - Giữ **`Shift`**: Cố định tỉ lệ 1:1 (tạo hình vuông hoặc hình tròn chuẩn).
    - Giữ **`Alt`**: Vẽ shape xuất phát từ tâm điểm click chuột đầu tiên.

- **`[01:24]` — Quản lý bảng Properties & Tùy chỉnh Shape cơ bản**:
  - **Công cụ / Menu**: `Window > Properties`.
  - **Thông số chính xác**: 
    - **Fill**: Màu tô bên trong shape (Solid Color, Gradient, Pattern hoặc Transparent).
    - **Stroke**: Màu đường viền, độ dày đường viền (ví dụ: `15 px`).
    - **W / H**: Kích thước chính xác theo Pixel (px).
    - **Góc xoay (Angle)**: Góc quay của shape.

- **`[02:34]` — Tùy chỉnh nâng cao cho Stroke Options**:
  - **Công cụ / Menu**: Bảng tùy chỉnh Stroke trên thanh Option Bar hoặc Properties.
  - **Thông số chính xác**:
    - **Align (Căn chỉnh viền)**: 
      - *Inside* (Bên trong): Viền nằm hoàn toàn trong path.
      - *Center* (Ở giữa): Viền nằm giao thoa qua path.
      - *Outside* (Bên ngoài): Viền nằm hoàn toàn bên ngoài path. *(Lưu ý: Chỉ khi chọn Outside mới bo tròn góc viền bằng Corners được).*
    - **Caps & Corners**: Kiểu bo đầu mút đường path (Butt, Round, Square) và kiểu bẻ góc (Miter, Round, Beveled).
    - **Dashed Line**: Tạo viền nét đứt (Dash: khoảng cách nét, Gap: khoảng trắng).

- **`[07:07]` — Bo tròn góc trực tiếp trên Shape (Live Corner Radius)**:
  - **Thao tác chuột**: Click và kéo các chấm tròn nhỏ (Corner Widget) tại 4 góc của hình chữ nhật trên canvas.
  - **Bảng Properties**: Nhập giá trị pixel thủ công cho từng góc. Nút **Link** (biểu tượng móc xích) bật/tắt đồng bộ 4 góc.

- **`[09:18]` — Phím bổ trợ khi vẽ từ tâm (`Alt`)**:
  - **Phím tắt**: Giữ `Alt` + kéo chuột để vẽ hình xuất phát từ tâm. Kết hợp giữ `Shift` để đảm bảo hình vuông/tròn đều từ tâm.

- **`[12:04]` — Tạo hiệu ứng chữ đục thủng background (Knockout/Shallow)**:
  - **Thao tác Layer**: 
    - Đặt layer Text (`SUMMER`) nằm trên layer Shape (`Rectangle 1`).
    - Double click layer Text mở `Layer Style > Blending Options`.
    - Mục **Knockout**: Chọn **Shallow**.
    - **Fill**: Giảm Fill của layer Text xuống **`0%`**.
  - **Kết quả**: Vùng chữ đục thủng qua shape nhìn thấy nền background phía dưới, đồng thời cho phép chỉnh sửa nội dung text (non-destructive).

- **`[17:05]` — Nhóm Layer với Group (`Ctrl + G`)**:
  - **Phím tắt**: `Ctrl + G` (Windows) / `Cmd + G` (macOS).
  - **Ghi chú**: Đưa Shape và Text vào chung một Group giúp giới hạn phạm vi tác dụng của hiệu ứng Knockout/Mask mà không làm ảnh hưởng đến các layer phía ngoài.

- **`[18:44]` — Đổi màu Gradient trực tiếp trên Fill**:
  - **Công cụ / Menu**: Bảng Shape > Properties > Fill > Chọn Gradient Preset.
  - **Ghi chú**: Nhấn `Enter` để xác nhận hoàn tất thao tác chọn màu, tránh việc công cụ tự hoàn tác nếu click ra ngoài.

- **`[24:40]` — Tạo App Icon bóng loáng (Glossy App Icon)**:
  - **Kỹ thuật**: 
    - Tạo shape hình vuông bo góc, đổ màu Gradient xanh dương.
    - Tạo layer chữ `Ps` ở giữa.
    - Tạo lớp phản chiếu (Glossy highlight): Vẽ hình chữ nhật trắng nghiêng góc, giảm Opacity xuống `15%`.
    - **Clipping Mask**: Nhấn giữ `Alt` và click vào ranh giới giữa layer phản chiếu và Group/Shape chính (`Ctrl + Alt + G`) để giới hạn hiệu ứng nằm gọn trong icon.

- **`[32:12]` — Chuyển Text thành Vector Shape (`Convert to Shape`)**:
  - **Thao tác Layer**: Click chuột phải vào layer Text > Chọn **Convert to Shape**.
  - **Kết quả**: Biến ký tự chữ thành đường Path vector thuần túy, không thể gõ sửa chữ được nữa nhưng có thể chỉnh sửa điểm Anchor Point bằng `Direct Selection Tool` (`A`).

- **`[32:47]` — Định nghĩa Custom Shape (`Define Custom Shape`)**:
  - **Công cụ / Menu**: `Edit > Define Custom Shape` (sau khi đã chọn layer hình dạng vector hoặc text đã convert).
  - **Hộp thoại**: Nhập tên shape (ví dụ: `ERIK`) > Nhấn `OK`. Shape này sẽ được lưu vĩnh viễn trong kho công cụ `Custom Shape Tool` để tái sử dụng bất cứ lúc nào.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi không bo tròn được viền (Stroke Corner)**: Do để chế độ Stroke Align là *Inside*. **Khắc phục**: Chuyển Stroke Align sang *Outside* hoặc *Center*.
- **Lỗi mất hiệu ứng Knockout**: Quên giảm giá trị **Fill** của layer Text xuống `0%` (hoặc nhầm lẫn giữa Opacity và Fill).
- **Lỗi Clipping Mask tràn ra ngoài**: Chưa gom nhóm (Group) đúng cấu trúc layer chứa hiệu ứng phản chiếu với nền gốc.
- **Checklist chốt file**:
  - Khóa (Lock) các layer shape nền quan trọng để tránh vô tình dịch chuyển.
  - Kiểm tra chế độ màu (RGB/CMYK) và độ phân giải khi xuất file SVG/PNG.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/Ghi cấu trúc PSD với `ag-psd`
Thư viện `ag-psd` cho phép đọc và ghi file PSD, bao gồm cấu trúc layer, mask, blend mode và vector data.

```python
import numpy as np
from PIL import Image, ImageDraw
from ag_psd import read_psd, write_psd

# Đọc file PSD
psd = read_psd("template.psd")

# Duyệt qua các layer để tìm Shape hoặc Text layer
for layer in psd.layers:
  print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Xử lý đồ họa hình học & Bo góc (Python/OpenCV/Pillow)
Tạo hình chữ nhật bo góc (Rounded Rectangle) tương đương tính năng Shape Tool trong Photoshop bằng thư viện `PIL`:

```python
def draw_rounded_rectangle(width, height, radius, fill_color, stroke_color=None, stroke_width=0):
    # Tạo canvas trong suốt
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Vẽ hình chữ nhật bo góc
    draw.rounded_rectangle(
        [(stroke_width, stroke_width), (width - stroke_width, height - stroke_width)],
        radius=radius,
        fill=fill_color,
        outline=stroke_color,
        width=stroke_width
    )
    return image

# Ví dụ tạo icon app 500x500px, bo góc 100px
icon = draw_rounded_rectangle(500, 500, 100, (30, 144, 255, 255), (255, 255, 255, 255), 10)
icon.save("output_icon.png")
```

### 4.3. Alpha Compositing & Clipping Mask tương đương Photoshop
Tái tạo hiệu ứng chèn hình ảnh/hiệu ứng bóng loáng vào trong shape bằng Alpha Mask trong Python:

```python
def apply_clipping_mask(base_shape_img, overlay_img):
    # base_shape_img: Ảnh chứa shape gốc (có kênh alpha làm vùng chọn)
    # overlay_img: Ảnh hiệu ứng muốn ép vào trong shape
    
    base_alpha = base_shape_img.split()[3] # Lấy kênh Alpha của shape
    result = Image.composite(overlay_img, Image.new("RGBA", base_shape_img.size, (0,0,0,0)), base_alpha)
    return result
```

### 4.4. Lưu ý khi tự động hóa so với Photoshop
- **Text to Shape**: Khi chuyển đổi text thành vector path bằng code, cần sử dụng thư viện render font như `freetype-py` hoặc `PIL.ImageFont` để lấy ra contour (đường viền chữ) thay vì chỉ vẽ text dạng bitmap.
- **Gradient Mesh / Linear Gradient**: `ag-psd` hỗ trợ ghi nhận các thông số gradient cơ bản, nhưng các hiệu ứng phức tạp như góc xoay gradient (`Angle`) cần tính toán lại ma trận tọa độ điểm bắt đầu và kết thúc (`start_point`, `end_point`).
