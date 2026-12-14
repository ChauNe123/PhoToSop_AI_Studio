# Bài Bonus 4 - Thiết kế Poster Theme Trung Thu

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Poster quảng cáo sản phẩm thức uống (Trà Đào Cam Sả) chủ đề Trung Thu với bố cục bục 3D (Isometric Podium), hiệu ứng mặt trăng phát sáng, hiệu ứng chuyển động mảnh đào bay (Motion Blur) và hệ thống chữ nghệ thuật (Typography) đồng bộ.
- **Kỹ thuật cốt lõi**:
  - Dựng hình khối bục 3D bằng `Rectangle Tool` và nắn góc phối cảnh tự do (`Free Transform Distort`).
  - Xử lý ánh sáng đổ bóng theo nguyên lý nguồn sáng đơn vị (Mặt trăng góc trên bên trái).
  - Tách ảnh & xóa Watermark/Logo bằng công cụ trí tuệ nhân tạo `Remove Tool`.
  - Lồng Texture hạt mặt trăng và bầu trời sao qua `Clipping Mask` kết hợp Blend Mode (`Screen`, `Linear Dodge`).
  - Tạo hiệu ứng phát sáng (`Outer Glow`, `Inner Glow`) và độ nổi khối 3D (`Bevel & Emboss`).
  - Xử lý bóng đổ chân thực (`Contact Shadow` & `Cast Shadow`) bằng Custom Soft Brush dẹp.

---

## 2. Chi tiết thao tác theo mốc thời gian

- **`[00:00]` — Giới thiệu tổng quan & Khởi tạo Canvas**:
  - **Công cụ / Menu**: `File > New`
  - **Phím tắt**: `Ctrl + N` (Windows) / `Cmd + N` (macOS)
  - **Cấu trúc & Thứ tự Layer**: Tạo mới file với `Background` màu trắng (`White`).
  - **Thông số chính xác**:
    - Width: `1280 px`, Height: `1280 px` (Tỉ lệ 1:1 chuẩn Social Media)
    - Resolution: `72 ppi`
    - Color Mode: `RGB Color`, `8 bit`
  - **Ghi chú từ giảng viên**: Tỉ lệ hình vuông 1280x1280px tương thích hoàn hảo cho cả Facebook và Instagram mà không bị co giãn hay cắt xới nét hình.

- **`[01:12]` — Phân tích bố cục & Phác thảo ý tưởng (Concept Sketching)**:
  - **Công cụ / Menu**: `Brush Tool` (Hard Round) trên Layer Sketch riêng.
  - **Phím tắt**: `B`
  - **Ghi chú từ giảng viên**:
    - **Phối cảnh**: Dựng bục vuông nghiêng về phía người xem (`Isometric Perspective`).
    - **Nguyên lý chiếu sáng**: Nguồn sáng chính là Mặt trăng (đặt ở góc trên bên trái).
    - **Phân tích diện màu bục**:
      1. *Mặt trên (Top Plane)*: Đón sáng trực tiếp từ mặt trăng $\rightarrow$ Màu sáng nhất (`Lightest`).
      2. *Mặt trước bên trái (Left Plane)*: Đón ánh sáng xiên $\rightarrow$ Màu trung tính (`Midtone`).
      3. *Mặt trước bên phải (Right Plane)*: Bị khuất sáng hoàn toàn $\rightarrow$ Màu tối nhất (`Darkest Shadow`).

- **`[04:49]` — Dựng mặt phẳng trên của Bục 3D (Podium Top Plane)**:
  - **Công cụ / Menu**: `Rectangle Tool` $\rightarrow$ `Free Transform`
  - **Phím tắt**: `U` (Rectangle) $\rightarrow$ `Ctrl + T` $\rightarrow$ Giữ `Ctrl` kéo điểm neo (Corner Anchors)
  - **Cấu trúc Layer**: Layer Shape `Rectangle 1` (Mặt trên bục)
  - **Cấu hình Shape**: `Fill`: Yellow/Cream (`#F3D87D`), `Stroke`: No Stroke.
  - **Thao tác**: Vẽ hình chữ nhật, nhấn `Ctrl+T`, giữ phím `Ctrl` (`Cmd`) nhấp kéo từng góc để bẻ góc theo đường phác thảo phối cảnh isometric.
  - **Ghi chú từ giảng viên**: Nếu cần chỉnh lại điểm neo sau khi biến đổi, mở bảng `Paths` (`Window > Paths`), giữ `Ctrl` click vào đường Path để hiện lại các điểm Control Point.

- **`[07:12]` — Dựng hai mặt bên của Bục 3D (Left & Right Planes)**:
  - **Công cụ / Menu**: `Rectangle Tool` $\rightarrow$ `Free Transform (Distort)`
  - **Phím tắt**: `U` $\rightarrow$ `Ctrl + T` (Giữ `Ctrl` kéo góc)
  - **Cấu trúc & Thứ tự Layer**:
    - `Rectangle 1` (Top Plane - Sáng nhất)
    - `Rectangle 2` (Left Plane - Nằm dưới Rectangle 1)
    - `Rectangle 3` (Right Plane - Nằm dưới Rectangle 1 & 2)
  - **Thông số màu sắc gán tạm**:
    - Left Plane (`Rectangle 2`): Nâu vàng trung tính (`#E0A226`)
    - Right Plane (`Rectangle 3`): Nâu sẫm tối (`#98600B`)

- **`[08:43]` — Chuẩn hóa màu sắc & Ánh sáng cho Khối Bục 3D**:
  - **Công cụ / Menu**: Color Picker trong thuộc tính `Properties` của Shape Layer.
  - **Nguyên tắc phối màu HSL/HSB**:
    - *Mặt trên*: Hue `50°`, Saturation `35%`, Brightness `98%` (Màu vàng chanh nhạt, tăng Lightness).
    - *Mặt trái*: Hue `48°`, Saturation `65%`, Brightness `85%` (Màu vàng cam ấm).
    - *Mặt phải*: Hue `45°`, Saturation `80%`, Brightness `45%` (Tăng dải Đen/Black, giảm Brightness để tạo cảm giác bị bóng che).

- **`[10:44]` — Tạo nền Chuyển màu (Background Gradient)**:
  - **Công cụ / Menu**: Create new Fill/Adjustment Layer $\rightarrow$ `Gradient...`
  - **Cấu trúc Layer**: Layer `Gradient Fill 1` đặt ngay trên `Background`.
  - **Thông số Gradient**:
    - Style: `Radial` (hoặc `Linear` chéo góc `135°`)
    - Color Stop 1 (Góc trên trái - Vị trí mặt trăng): `#FFC2A6` (Hồng cam nhạt)
    - Color Stop 2 (Góc dưới phải): `#FF5A79` (Hồng đậm Trung thu / Peach Pink)
  - **Ghi chú từ giảng viên**: Tùy chỉnh thanh điều hướng Gradient trực tiếp trên Canvas (Tính năng nâng cao từ Photoshop CS6/CC 2023 trở lên).

- **`[12:43]` — Dựng Hình khối Mặt trăng & Hiệu ứng Phát sáng (Moon Glow)**:
  - **Công cụ / Menu**: `Ellipse Tool` $\rightarrow$ `Layer Style (FX)`
  - **Phím tắt**: Giữ `Shift` khi kéo `Ellipse Tool` (`U`) để tạo hình tròn hoàn hảo.
  - **Cấu trúc Layer**: Shape `Ellipse 1` đặt trên Background Gradient, dưới Bục 3D.
  - **Layer Style (`FX`)**:
    - **`Outer Glow`**:
      - Blend Mode: `Normal` | Opacity: `70%` | Color: `#FFF4B8` (Vàng ấm)
      - Technique: `Softer` | Spread: `15%` | Size: `180 px`
    - **`Inner Glow`**:
      - Blend Mode: `Normal` | Opacity: `50%` | Color: `#FF9E2A` (Cam)
      - Source: `Edge` | Size: `45 px`
  - **Ghi chú từ giảng viên**: `Inner Glow` từ ngoài viền chèn vào trong giúp làm mờ ranh giới vector sắc nét, làm cho mặt trăng hòa tan tự nhiên vào không khí xung quanh.

- **`[15:29]` — Lồng Texture Mặt trăng (Moon Texture Integration)**:
  - **Công cụ / Menu**: `File > Place Embedded` $\rightarrow$ `Create Clipping Mask`
  - **Phím tắt**: Giữ `Alt` click vào giữa 2 layer (hoặc `Ctrl + Alt + G`)
  - **Cấu trúc Layer**:
    - `Layer Texture Moon` (Smart Object)
    - `↳ Ellipse 1` (Moon Base Shape)
  - **Blend Mode & Opacity**: Blend Mode: `Screen` | Opacity: `100%`
  - **Ghi chú từ giảng viên**: Blend Mode `Screen` giúp lọc bỏ toàn bộ sắc độ tối của ảnh texture xám, giữ lại các chi tiết hố thiên thạch trắng mờ ảo lên nền màu vàng hồng.

- **`[18:51]` — Tách ảnh Ly Trà Đào & Xóa Watermark bằng AI Remove Tool**:
  - **Công cụ / Menu**: `Remove Tool` (Nằm trong nhóm công cụ Healing Brush)
  - **Phím tắt**: `J`
  - **Thao tác**:
    1. Mở file `tra_dao.png`.
    2. Bôi cọ `Remove Tool` đè lên phần chữ/logo "ÔNG BẦU" trên thân ly.
    3. Thuật toán AI tự động tính toán pixel xung quanh và khôi phục bề mặt nước trà trong suốt.
  - **Đưa vào File thiết kế**: Copy ly trà sang Canvas chính, Convert sang `Smart Object`, nhấn `Ctrl+T` thu nhỏ và xoay góc nghiêng.

- **`[21:01]` — Nhân bản & Sắp xếp bố cục Hai ly trà**:
  - **Công cụ / Menu**: `Duplicate Layer` $\rightarrow$ `Free Transform`
  - **Phím tắt**: `Ctrl + J` $\rightarrow$ `Ctrl + T`
  - **Cấu trúc Layer**:
    - `Layer 2 copy` (Ly chính phía trước)
    - `Layer 2` (Ly phụ phía sau, thu nhỏ tỉ lệ 80%, đẩy sang trái)

- **`[22:01]` — Thêm Texture Bầu trời sao (Starry Night Overlay)**:
  - **Công cụ / Menu**: Place `starry_night_sky.jpg` $\rightarrow$ Set Blend Mode
  - **Cấu trúc Layer**: Đặt phía trên `Gradient Fill 1` và dưới `Ellipse 1` (Mặt trăng).
  - **Blend Mode & Opacity**: Blend Mode: `Linear Dodge (Add)` (hoặc `Screen`) | Opacity: `85%`
  - **Ghi chú từ giảng viên**: Giúp loại bỏ nền đen tối tuyệt đối của ảnh chụp không gian, hiển thị các hạt sao lấp lánh phản chiếu trên nền chuyển màu hồng cam.

- **`[24:01]` — Tách & Cắt viền Mảnh Đào bằng Magic Wand & Pen Tool**:
  - **Công cụ / Menu**: `Magic Wand Tool` $\rightarrow$ `Add Layer Mask` $\rightarrow$ `Pen Tool`
  - **Phím tắt**: `W` (Wand) $\rightarrow$ `P` (Pen) $\rightarrow$ `Ctrl + Enter` (Make Selection)
  - **Thao tác**:
    1. Dùng `Magic Wand` chọn vùng nền trắng xung quanh miếng đào.
    2. Giữ `Alt` click biểu tượng `Add Layer Mask` để tạo Mask đen ẩn nền.
    3. Dùng `Pen Tool` vẽ lại các đường cong viền dưới còn dư vệt đen/bóng lem, nhấn `Ctrl+Enter` chuyển thành vùng chọn và fill màu đen (`Ctrl+Delete`) vào Layer Mask để làm sạch viền nét.

- **`[27:24]` — Vẽ Bóng đổ (Shadow) chân thực cho Sản phẩm trên Bục**:
  - **Công cụ / Menu**: `Brush Tool` (Soft Round, bóp dẹp tỉ lệ Brush)
  - **Phím tắt**: `B`
  - **Cấu trúc Layer**: Layer `shadow` nằm trên `Rectangle 1` (Mặt trên bục) và dưới các Layer Ly trà / Mảnh đào.
  - **Cấu hình Brush Settings**:
    - Hardness: `0%` | Flow: `25%` | Opacity: `100%`
    - Brush Angle: Xoay chéo nghiêng theo mép bục.
    - Color: Nâu đen sẫm màu đất (`#2B1A04` - Tuyệt đối không dùng màu Đen thuần `#000000` gây bệt màu).
  - **Kỹ thuật 2 Lớp Bóng**:
    - *Lớp 1 (Contact Shadow - Bóng bản thân)*: Cọ nhỏ, màu đậm, quết sát đáy ly và mép tiếp xúc của miếng đào.
    - *Lớp 2 (Cast Shadow - Bóng đổ)*: Cọ to dẹp, dạt về hướng bên phải (ngược hướng Mặt trăng), vuốt nhẹ nhạt dần ra xa.

- **`[30:01]` — Hiệu ứng Mảnh Đào bay & Mờ chuyển động (Motion Blur)**:
  - **Công cụ / Menu**: `Filter > Blur > Motion Blur`
  - **Cấu trúc Layer**: Các mảnh đào phía góc dưới bên trái và phía trước mặt bục (Smart Object).
  - **Thông số `Motion Blur`**:
    - Slice 1 (Góc dưới trái): Angle: `29°` | Distance: `34 px`
    - Slice 2 (Góc dưới phải): Angle: `-30°` | Distance: `40 px`
  - **Ghi chú từ giảng viên**: Tạo hiệu ứng thị giác "Depth of Field" (Độ sâu trường ảnh) và cảm giác động khi các nguyên liệu đang bay vào khung hình.

- **`[31:45]` — Chèn hiệu ứng Mây bồng bềnh (Cloud PNG)**:
  - **Công cụ / Menu**: Place `cloud.png` $\rightarrow$ Layer Mask
  - **Cấu trúc Layer**: Đặt phía sau bục 3D (`Rectangle 1, 2, 3`) và phía trước mặt trăng.
  - **Opacity / Fill**: Opacity: `75%`
  - **Thao tác**: Duplicate thêm 1 layer mây sang góc phải (`Ctrl+J`), lật ngang (`Right-click > Flip Horizontal`) để tạo sự bất đối xứng tự nhiên.

- **`[35:51]` — Thiết kế Typography Title: "TRÀ ĐÀO"**:
  - **Công cụ / Menu**: `Horizontal Type Tool`
  - **Phím tắt**: `T`
  - **Thông số Font**:
    - Font Family: `iCiel Cubano` (Hoặc font dạng Serif/Display bo tròn góc mang nét hoài cổ/truyền thống)
    - Color: Đỏ sẫm Trung thu (`#97262A`)
    - Tracking / Character Spacing: `0`
    - Size: `110 pt`

- **`[37:10]` — Thiết kế Typography Sub-title: "Mùa Trung Thu"**:
  - **Công cụ / Menu**: `Horizontal Type Tool` $\rightarrow$ `Layer Style`
  - **Thông số Font**:
    - Font Family: `iCiel Blooming Elegant` (Dạng chữ viết tay Script mềm mại, bay bổng)
    - Color: Vàng ánh kim (`#FFD147`)
    - Size: `65 pt`
  - **Layer Style (`FX`)**:
    - `Outer Glow`: Blend Mode: `Normal` | Color: `#7D1216` (Đỏ đô tối) | Opacity: `80%` | Size: `12 px` (Giúp nét chữ script mảnh nổi bật hoàn toàn trên nền hồng sáng).

- **`[39:30]` — Thêm thông tin tên thức uống phụ: "TRÀ ĐÀO CAM SẢ"**:
  - **Công cụ / Menu**: `Type Tool` + `Rectangle Tool` (Line)
  - **Thông số**: Font `iCiel Cubano` nhỏ (`32 pt`), màu đỏ. Kẻ 1 đường gạch chân gạch đứng bo viền bằng `Rectangle Tool` bên dưới để định hình cụm thông tin sản phẩm.

- **`[41:11]` — Dựng Badge Promotion "GIẢM 20K" hiệu ứng 3D**:
  - **Công cụ / Menu**: `Ellipse Tool` $\rightarrow$ `Layer Style (Bevel & Emboss)`
  - **Cấu trúc Layer**: Đặt ở góc dưới bên phải bục.
  - **Cấu hình Shape**: Circle màu Đỏ tươi (`#C1272D`).
  - **Layer Style (`FX`) - `Bevel & Emboss`**:
    - Style: `Inner Bevel` | Technique: `Smooth`
    - Depth: `120%` | Direction: `Up` | Size: `10 px` | Soften: `2 px`
    - Highlight Mode: `Screen` (`#FFF2A8`, Opacity `75%`)
    - Shadow Mode: `Multiply` (`#5B0A0C`, Opacity `60%`)
  - **Text inside Badge**: "GIẢM" (Size `28 pt`), "20K" (Font bo dày, Size `65 pt`, Color White `#FFFFFF`).

- **`[44:48]` — Thử nghiệm & So sánh Tone màu Nền (Color Scheme Test)**:
  - **Thao tác**: Thử chuyển `Gradient Fill 1` sang Tone xanh đêm huyền bí (Navy Blue `#0B1226` đến `#1D2D54`).
  - **Đánh giá từ giảng viên**: Tone Xanh bầu trời đêm tạo nét kỳ ảo đúng chất "Đêm Rằm", tuy nhiên chữ tiêu đề đỏ sẽ bị chìm $\rightarrow$ Cần đổi màu chữ sang Trắng. Trong bài này, chốt chọn Tone Vàng Hồng Ấm để phù hợp hoàn hảo với sắc cam vàng lục của thức uống Trà Đào.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

### Dấu hiệu nhận biết lỗi kỹ thuật
1. **Lỗi bệt bóng (Muddy Shadows)**:
   - *Dấu hiệu*: Dùng cọ màu đen thuần `#000000` tô bóng trên bề mặt bục màu vàng làm xuất hiện vệt màu xám dơ/bệt.
   - *Khắc phục*: Luôn dùng công cụ Eyedropper chấm màu của chính bề mặt bục, sau đó kéo tông màu đó về dải màu tối đậm (`Dark Warm Brown`).
2. **Lỗi lộ viền răng cưa / viền trắng khi cắt cúp (Fringe/Haloing)**:
   - *Dấu hiệu*: Viền ly trà hoặc miếng đào xuất hiện viền trắng sáng bị lem từ ảnh gốc.
   - *Khắc phục*: Thu nhỏ Layer Mask lại 1-2px bằng lệnh `Filter > Other > Minimum` trên Mask, hoặc tỉa viền bằng `Pen Tool`.
3. **Lỗi sai phối cảnh đổ bóng (Inconsistent Shadow Angles)**:
   - *Dấu hiệu*: Mặt trăng ở góc trái nhưng bóng đổ dưới ly lại hướng về bên trái hoặc hướng trực diện xuống dưới.
   - *Khắc phục*: Luôn tuân thủ quy tắc hình học: Bóng đổ phải kéo dạt sang bên phải (Góc 30° - 45° so với phương ngang) đối ứng với vị trí Mặt trăng.
4. **Viền khối Vector quá cứng (Hard Edges on Glowing Objects)**:
   - *Dấu hiệu*: Mặt trăng nhìn như một hình tròn giấy dán lên nền, không tỏa sáng.
   - *Khắc phục*: Phải kết hợp cả `Outer Glow` (tỏa ra ngoài) và `Inner Glow` (ăn nhẹ vào trong viền) để xóa bỏ cảm giác viền vector.

### Checklist kiểm tra trước khi Export file
- [x] File ở hệ màu `RGB`, kích thước đúng `1280x1280px`.
- [x] Tất cả các Layer hình ảnh Bitmap (Ly trà, Mảnh đào, Mây) đã được `Convert to Smart Object` trước khi Scaling.
- [x] Các hiệu ứng Motion Blur áp dụng trên Smart Filters để có thể chỉnh sửa lại tham số bất cứ lúc nào.
- [x] Tiêu đề Typography nổi bật, phân cấp rõ ràng (Tiêu đề chính $\rightarrow$ Tiêu đề phụ $\rightarrow$ Khuyến mãi Badge).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là cấu trúc mã nguồn Python giúp tự động hóa quy trình dựng Layout, ghép Layer, Blend Mode và xử lý hiệu ứng bóng đổ / blur dựa trên thư viện `ag-psd` (Node.js/Python wrapper) và `OpenCV`/`Pillow`.

```python
import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

def create_radial_gradient(width, height, inner_color, outer_color):
    """Tạo Background Gradient Radial màu Vàng-Hồng Trung Thu"""
    center_x, center_y = int(width * 0.2), int(height * 0.2)
    max_dist = np.sqrt(width**2 + height**2)
    
    y, x = np.ogrid[:height, :width]
    dist_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    norm_dist = np.clip(dist_from_center / (max_dist * 0.8), 0, 1)
    
    bg = np.zeros((height, width, 3), dtype=np.float32)
    for i in range(3): # BGR Channels
        bg[:, :, i] = inner_color[i] * (1 - norm_dist) + outer_color[i] * norm_dist
        
    return bg.astype(uint8)

def apply_screen_blend(base_img, overlay_img):
    """Công thức Blend Mode Screen: 1 - (1 - A)*(1 - B)"""
    base_f = base_img.astype(np.float32) / 255.0
    overlay_f = overlay_img.astype(np.float32) / 255.0
    
    blended = 1.0 - (1.0 - base_f) * (1.0 - overlay_f)
    return (blended * 255.0).astype(np.uint8)

def generate_contact_and_cast_shadow(surface_shape, light_angle_deg=45):
    """Tạo bóng đổ chân thực (Contact & Cast Shadow) bằng GaussianBlur và Transform"""
    # 1. Shadow Mask từ Alpha Channel của Object
    alpha = surface_shape[:, :, 3]
    
    # 2. Co giãn bóp dẹp tạo hình chiếu phối cảnh bóng nghiêng
    h, w = alpha.shape
    M_perspective = np.float32([
        [1, np.tan(np.radians(light_angle_deg)), 0],
        [0, 0.3, h * 0.6]
    ])
    shadow_cast = cv2.warpAffine(alpha, M_perspective, (w, h))
    
    # 3. Làm mờ nhạt dần (Blur)
    shadow_cast_blur = cv2.GaussianBlur(shadow_cast, (51, 51), 0)
    
    # 4. Đổi màu bóng sang Nâu Đen Ấm (#2B1A04) thay vì Đen Tuyền
    shadow_color = np.array([4, 26, 43], dtype=np.uint8) # BGR
    shadow_bgr = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(3):
        shadow_bgr[:, :, i] = shadow_color[i]
        
    shadow_rgba = cv2.merge([shadow_bgr[:,:,0], shadow_bgr[:,:,1], shadow_bgr[:,:,2], (shadow_cast_blur * 0.6).astype(np.uint8)])
    return shadow_rgba

def apply_motion_blur(image_rgba, angle=30, distance=35):
    """Tái tạo Filter > Blur > Motion Blur của Photoshop"""
    M = cv2.getRotationMatrix2D((distance / 2, distance / 2), angle, 1)
    kernel = np.diag(np.ones(distance))
    kernel = cv2.warpAffine(kernel, M, (distance, distance))
    kernel /= distance
    
    blurred_rgba = cv2.filter2D(image_rgba, -1, kernel)
    return blurred_rgba

# --- GIẢ LẬP PIPELINE DỰNG POSTER ---
if __name__ == "__main__":
    W, H = 1280, 1280
    
    # Step 1: Background Gradient (Hồng Cam nhạt -> Hồng Đậm)
    inner_bgr = [166, 194, 255] # #FFC2A6
    outer_bgr = [121, 90, 255]  # #FF5A79
    canvas = create_radial_gradient(W, H, inner_bgr, outer_bgr)
    
    # Step 2: Lồng Texture Sao Đêm bằng Linear Dodge / Screen
    stars_tex = cv2.imread("starry_night_sky.jpg")
    stars_tex = cv2.resize(stars_tex, (W, H))
    canvas = apply_screen_blend(canvas, stars_tex)
    
    # Step 3: Dựng Bục Isometric 3D bằng Polygon Fill
    top_plane_pts = np.array([[200, 750], [900, 650], [1150, 800], [450, 950]], np.int32)
    left_plane_pts = np.array([[200, 750], [450, 950], [450, 1150], [200, 950]], np.int32)
    right_plane_pts = np.array([[450, 950], [1150, 800], [1150, 1000], [450, 1150]], np.int32)
    
    cv2.fillPoly(canvas, [top_plane_pts], (125, 216, 243))   # Top: Sáng nhất (#F3D87D)
    cv2.fillPoly(canvas, [left_plane_pts], (38, 162, 224))   # Left: Trung tính (#E0A226)
    cv2.fillPoly(canvas, [right_plane_pts], (11, 96, 152))   # Right: Tối nhất (#98600B)
    
    # Output file kết quả giả lập
    cv2.imwrite("poster_trung_thu_auto.png", canvas)
    print(">> Đã dựng xong khung Poster Trung Thu tự động qua Pipeline OpenCV!")
```

### Giới hạn & Lưu ý khi Tự động hóa (Automation Constraints)
1. **Nắn góc phối cảnh Vector (Smart Distort)**: OpenCV `warpPerspective` chỉ xử lý mảng Raster Pixel, không giữ được đường Path mềm dẻo như Vector Shape trong Photoshop. Nên chuẩn hóa sẵn các Template Bục 3D dưới dạng PSD File.
2. **Layer Style Complex FX (`Outer Glow` / `Bevel & Emboss`)**: Thư viện `ag-psd` hỗ trợ đọc/ghi thuộc tính hiệu ứng nâng cao, nhưng khi render ra ảnh phẳng (Flattening Image) bằng Python cần gọi API Photoshop Automation (COM Interface trên Windows hoặc Photoshop Actions) để giữ nguyên độ chính xác 100% so với Render Engine của Adobe.
