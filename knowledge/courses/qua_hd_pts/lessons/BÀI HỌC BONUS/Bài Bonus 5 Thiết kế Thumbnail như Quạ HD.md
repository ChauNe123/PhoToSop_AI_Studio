Dưới đây là tài liệu chi tiết chuẩn kỹ thuật cho bài học **"Bài Bonus 5 Thiết kế Thumbnail như Quạ HD"**, bao gồm toàn bộ thao tác, thông số, mẹo QC và hướng dẫn code Python tự động hóa bằng `ag-psd` kết hợp OpenCV/NumPy.

---

# Bài Bonus 5 Thiết kế Thumbnail như Quạ HD

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Xây dựng một quy trình hoàn chỉnh từ số không đến khi hoàn thành một Thumbnail YouTube chuyên nghiệp, thu hút người xem với bố cục chuẩn (1280x720px), tối ưu hóa hiển thị khi YouTube bo tròn góc.
- **Kỹ thuật cốt lõi**: 
  - Tách chủ thể nhanh bằng `Select Subject`, tinh chỉnh viền bằng Brush kết hợp Layer Mask.
  - Xử lý ánh sáng nhân vật (Lighting & Rim Light) bằng Adjustment Layer (Solid Color), Gradient Background và Camera Raw Filter.
  - Hiệu ứng chữ 3D (Bevel & Emboss, Stroke, Gradient Overlay, Warp Text dạng Arc).
  - Bố cục phân tầng thông tin (Z-pattern / F-pattern) và quy tắc hiển thị trên mobile/desktop.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[01:49]` — Tạo File Mới (Kích thước Thumbnail chuẩn YouTube)**:
  - **Công cụ / Menu**: `File > New` (`Ctrl + N`)
  - **Thông số chính xác**: 
    - Width: `1280 px`
    - Height: `720 px`
    - Resolution: `72` hoặc `300 pixels/inch` (không quá quan trọng đối với web)
    - Color Mode: `RGB Color`, 8 bit
    - Background Contents: `White`
  - **Ghi chú từ giảng viên**: Kích thước bắt buộc `1280x720px`. Nếu lớn hơn (ví dụ 1920x1080), YouTube sẽ nén nặng và đôi khi không nhận Thumbnail nếu dung lượng trên 2MB.

- **`[05:48]` — Tách chủ thể (Masking & Refinement)**:
  - **Công cụ / Menu**: `Select > Select Subject` (hoặc Quick Selection Tool / Brush trên Layer Mask)
  - **Thứ tự Layer**: Layer chứa ảnh gốc (Subject) nằm trên cùng.
  - **Thông số / Thao tác**: 
    - Bấm `Select Subject` để máy tự tạo vùng chọn.
    - Dùng Brush (`B`) trên Layer Mask: Màu đen (`#000000`) để xóa vùng thừa, màu trắng (`#FFFFFF`) để lấy lại vùng thiếu (ví dụ viền kính, ngón tay cầm sách).
  - **Ghi chú từ giảng viên**: Làm việc ở độ phân giải thấp nên không cần dùng Pen Tool quá kỹ, tận dụng `Select Subject` sau đó tinh chỉnh thủ công bằng Brush mềm/cứng.

- **`[07:27]` — Chuyển Smart Object & Xoay lật chủ thể**:
  - **Công cụ / Menu**: Chuột phải vào Layer chủ thể chọn `Convert to Smart Object` -> `Edit > Free Transform` (`Ctrl + T`) -> Chuột phải chọn `Flip Horizontal`.
  - **Ghi chú từ giảng viên**: Phải Convert to Smart Object trước khi scale nhỏ để không bị mất tỷ lệ pixel gốc. Đặt chủ thể lệch về bên trái theo quy tắc 1/3, chừa khoảng trống bên phải cho chữ và hiệu ứng.

- **`[09:06]` — Chỉnh ánh sáng chủ thể (Camera Raw Filter)**:
  - **Công cụ / Menu**: `Filter > Camera Raw Filter` (`Shift + Ctrl + A`)
  - **Thông số chính xác**:
    - Exposure: tăng nhẹ (`+0.20` đến `+0.50`) để sáng mặt.
    - Contrast: tăng nhẹ (`+10` đến `+15`) tạo độ khối (dramatic).
    - Highlights: `+5`
    - Shadows: giảm nhẹ (`-5`) để vùng tối sâu hơn.
    - Texture: `+15` (giúp tóc và da sắc nét hơn).
    - Clarity: `+10`
  - **Ghi chú từ giảng viên**: Thumbnail cần độ tương phản cao và sáng hơn video thông thường vì hiển thị rất nhỏ trên điện thoại.

- **`[11:04]` — Tạo Background Gradient & Ánh sáng môi trường (Rim Light)**:
  - **Công cụ / Menu**: Gradient Tool (`G`) / Solid Color Adjustment Layer (`#00ff00` / Xanh lá cây)
  - **Thứ tự Layer**: 
    - Layer Chủ thể (Smart Object)
    - Layer Ánh sáng viền (Solid Color với Clipping Mask + Layer Mask đảo ngược `Ctrl + I`)
    - Layer Background Gradient (Xanh đen sang Xanh lá)
  - **Thông số Blend Mode & Opacity**: 
    - Layer Rim Light: Blend Mode `Linear` hoặc `Screen`, vẽ bằng Brush trắng mềm (`Flow 20-30%`) theo hướng ánh sáng chiếu từ phía sau lưng chủ thể.
  - **Ghi chú từ giảng viên**: Tạo ánh sáng ven (Rim Light) giúp tách biệt hoàn toàn chủ thể khỏi background tối, tạo chiều sâu 3D chuyên nghiệp.

- **`[12:11]` — Thêm Texture Carbon cho Background**:
  - **Công cụ / Menu**: Dán ảnh texture vào Photoshop, đổi Blend Mode sang `Linear` hoặc `Screen` (`Opacity 40-60%`).
  - **Ghi chú từ giảng viên**: Tránh để background màu đen tuyền trơn sẽ rất nhàm chán; thêm texture carbon/hoa văn nhẹ giúp thumbnail có "vibe" công nghệ, hiện đại.

- **`[22:27]` — Tạo và Định dạng Chữ (Typography 3D)**:
  - **Công cụ / Menu**: Horizontal Type Tool (`T`) - Font: `Montserrat` (hoặc font đậm hiện đại), kiểu *Italic* (nghiêng).
  - **Hiệu ứng chữ (Layer Style - `Blending Options`)**:
    - **Bevel & Emboss**: 
      - Style: `Inner Bevel` / `Outer Bevel`
      - Technique: `Smooth`
      - Depth: `100%`
      - Size: `5-10px`
      - Soften: `2-4px`
      - Highlight/Shadow Color: Tùy chỉnh theo màu chủ đạo (Trắng / Xanh lá / Đen tối).
    - **Stroke**: Size `3-5px`, Color: Đen hoặc Xanh đậm, Blend Mode `Soft Light`.
    - **Gradient Overlay**: Chạy dải màu từ xanh lá sáng sang xanh lá tối.
  - **Ghi chú từ giảng viên**: Chữ phải cực kỳ to, ngắn gọn (từ 2-4 từ), đặt trên nền tối có khung chữ trắng/đen lót phía dưới để tăng độ nhận diện. Sử dụng `Type > Warp Text > Arc / Horizontal Distortion` để tạo hiệu ứng phối cảnh động lực học (perspective distortion).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / Mất chi tiết vùng tối**: Kiểm tra lại thông số Shadows và Black trong Camera Raw.
- **Lỗi chữ bị chìm vào background**: Đảm bảo luôn có khối shape lót (`Rectangle Tool` bo góc/nghiêng) hoặc Stroke đậm phía sau chữ chính.
- **Checklist kiểm tra trước khi chốt file**:
  1. Thu nhỏ khung nhìn (Zoom Out) về kích thước hiển thị thực tế trên YouTube (khoảng 10-15% màn hình) xem chữ có đọc được ngay trong 0.5 giây không.
  2. Kiểm tra 4 góc biên vì YouTube có giao diện bo tròn và hiển thị thời lượng video (Duration badge) đè góc dưới bên phải.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là cấu trúc code Python mẫu để tự động đọc file PSD, trích xuất layer, xử lý hiệu ứng ánh sáng và render thumbnail:

```python
import cv2
import numpy as np
from ag_psd import PSDImage

# 1. Đọc file PSD template
psd = PSDImage.load("template_thumbnail.psd")

# Duyệt qua các layer để tìm chủ thể và background
for layer in psd.layers:
    if layer.name == "Subject":
        # Trích xuất image RGBA của chủ thể
        subject_img = layer.topil()
    elif layer.name == "Background":
        bg_img = layer.topil()

# 2. Xử lý tăng sáng và tương phản chủ thể (Tương đương Camera Raw)
def enhance_subject(image_np, exposure=1.2, contrast=1.1):
    # Chuyển sang HSV hoặc trực tiếp nhân hệ số
    hsv = cv2.cvtColor(image_np, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[:, :, 2] *= exposure  # Tăng Value (Brightness)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
    image_np = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    
    # Tăng Contrast
    f = 131 * (contrast + 127) / (127 * (131 - contrast))
    image_np = cv2.addWeighted(image_np, f, image_np, 0, -127 * (f - 1))
    return image_np

# 3. Giả lập Rim Light (Ánh sáng viền xanh lá) bằng OpenCV GaussianBlur trên Mask
def add_rim_light(subject_rgba, light_color=(0, 255, 0), thickness=15):
    alpha = subject_rgba[:, :, 3]
    # Tạo viền bằng phép toán hình thái học (Morphology)
    kernel = np.ones((thickness, thickness), np.uint8)
    dilated = cv2.dilate(alpha, kernel, iterations=1)
    rim_mask = cv2.subtract(dilated, alpha)
    
    # Làm mờ viền để tạo hiệu ứng sáng tỏa (Glow)
    rim_mask_blur = cv2.GaussianBlur(rim_mask, (21, 21), 0)
    
    # Composite ánh sáng vào ảnh
    rim_layer = np.zeros_like(subject_rgba[:, :, :3])
    rim_layer[:] = light_color
    
    # Alpha blending
    alpha_float = rim_mask_blur.astype(float) / 255.0
    output = subject_rgba[:, :, :3].astype(float)
    for c in range(3):
        output[:, :, c] = output[:, :, c] * (1 - alpha_float) + rim_layer[:, :, c] * alpha_float
        
    return np.clip(output, 0, 255).astype(np.uint8)

# 4. Lưu ý khi tự động hóa:
# - Hiệu ứng phức tạp của Photoshop (Bevel & Emboss, Drop Shadow nhiều lớp) nên được chuẩn bị sẵn 
#   dưới dạng Layer Style trong file PSD template, Python chỉ cần gọi ghi đè text và render lại.
# - Luôn kiểm tra kích thước đầu ra đúng chuẩn 1280x720 trước khi xuất file JPEG/PNG tối ưu cho YouTube.
```
