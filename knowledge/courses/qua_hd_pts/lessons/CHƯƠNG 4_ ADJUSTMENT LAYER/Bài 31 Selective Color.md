# Bài 31: Selective Color

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu sâu và thành thạo cách sử dụng Adjustment Layer **Selective Color** trong Adobe Photoshop để tinh chỉnh màu sắc độc lập trên từng kênh màu, xử lý màu sắc vùng trung tính (Neutrals), vùng sáng (Whites), vùng tối (Blacks) và kết hợp với **Sky Replacement** cùng **Curves** để tạo hiệu ứng màu sắc điện ảnh (chiều tà).
- **Kỹ thuật cốt lõi**: 
  - Khái niệm màu đối nghịch (Complementary Colors) trong Selective Color (Red ⇄ Cyan, Green ⇄ Magenta, Blue ⇄ Yellow).
  - Phân biệt chế độ **Relative** (điều chỉnh nhẹ nhàng, giữ bản chất màu gốc) và **Absolute** (điều chỉnh cực đoan, mạnh mẽ).
  - Ứng dụng kênh **Neutrals**, **Whites**, **Blacks** để tinh chỉnh ánh sáng và màu sắc tổng thể hoặc cục bộ.
  - Kết hợp Layer Mask để khoanh vùng tác động (bảo vệ da mẫu, chi tiết quan trọng).
  - Kết hợp tính năng **Sky Replacement** và **Curves** để blend màu phong cảnh chuyên nghiệp.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu tổng quan bài học**:
  - **Nội dung**: Giới thiệu bài 31 về **Selective Color** – một công cụ điều chỉnh màu mạnh mẽ trong Photoshop. Mặc dù đã học Hue/Saturation hay Color Balance, Selective Color có thế mạnh riêng biệt trong việc kiểm soát sắc độ từng kênh màu độc lập và bù trừ màu sắc cực kỳ linh hoạt.

- **`[00:36]` — Thêm Adjustment Layer Selective Color**:
  - **Công cụ / Menu**: Panel *Layers* > Click biểu tượng *Create new fill or adjustment layer* > Chọn **Selective Color...** (nằm ở dưới cùng danh sách).
  - **Cấu trúc Layer**: Layer *Selective Color 1* nằm trên cùng của tài liệu.
  - **Bảng Properties**: Xuất hiện hộp thoại điều chỉnh gồm các thông số:
    - *Preset*: Default
    - *Colors*: Reds (kênh màu đang chọn để chỉnh sửa)
    - Thanh trượt: *Cyan*, *Magenta*, *Yellow*, *Black* (từ `-100%` đến `+100%`).
    - Radio buttons: **Relative** (mặc định) và **Absolute**.

- **`[01:04]` — Tìm hiểu danh sách các kênh màu (Colors) trong Selective Color**:
  - **Nội dung**: Hướng dẫn chi tiết các kênh màu có trong dropdown *Colors*:
    - Các kênh màu cơ bản: *Reds*, *Yellows*, *Greens*, *Cyans*, *Blues*, *Magentas*.
    - Các kênh sắc độ/ánh sáng: *Whites*, *Neutrals* (vùng trung tính, brightness xung quanh 50%), *Blacks* (vùng tối/shadows).

- **`[02:14]` — Nguyên lý màu đối nghịch (Complementary Colors)**:
  - **Lý thuyết cốt lõi cần nhớ**:
    - **Red ⇄ Cyan**
    - **Green ⇄ Magenta**
    - **Blue ⇄ Yellow**
  - **Cách vận hành thanh trượt**:
    - Kéo sang phải (tăng %): Cộng thêm màu của thanh trượt đó vào kênh màu đang chọn.
    - Kéo sang trái (giảm % / tăng giá trị âm): Trừ màu đó đi, đồng thời **tăng cường màu đối nghịch** của nó.
    - *Ví dụ*: Đang chọn kênh `Reds`, kéo thanh `Cyan` sang trái (giảm Cyan) thì màu đỏ sẽ được đẩy lên (đỏ rực hơn, tăng độ bão hòa); kéo thanh `Cyan` sang phải thì màu đỏ sẽ bị lạnh đi (pha thêm sắc xanh cyan).

- **`[05:24]` — Hiệu ứng của kênh Black (Kênh độ đen/tương phản)**:
  - **Nội dung**: 
    - Khi tăng `Black`: Tăng độ tương phản/sậm màu cho kênh màu đang chọn (chứ không đơn thuần là tô màu đen tuyền).
    - Khi giảm `Black`: Thêm sắc trắng (White) vào kênh màu đang chọn, làm pastel/nhạt màu đi.

- **`[06:43]` — Phân biệt chế độ Relative và Absolute**:
  - **Relative**: Điều chỉnh mức độ tương đối, nhẹ nhàng, giữ lại bản chất và cấu trúc của màu gốc ngay cả khi kéo hết cỡ (`-100%` hoặc `+100%`).
  - **Absolute**: Điều chỉnh tuyệt đối và cực đoan, tác động mạnh mẽ, triệt tiêu hoặc phủ màu hoàn toàn các pixel thuộc kênh màu được chọn.

- **`[08:42]` — Khảo sát kênh Whites, Neutrals và Blacks**:
  - **Whites**: Tác động vào các pixel có độ sáng gần với màu trắng (`Brightness` gần 100%).
  - **Neutrals**: Tác động vào các pixel ở vùng trung tính (`Brightness` khoảng 50%, sắc độ vừa phải, không quá chói hay quá tối).
  - **Blacks**: Tác động vào các vùng tối, shadow (`Brightness` thấp, gần màu đen).

- **`[14:03]` — Ví dụ thực tế 1: Chỉnh màu phong cảnh và cỏ cây (Ảnh chân dung công viên)**:
  - **Mục tiêu**: Làm nổi bật bãi cỏ và cây xanh phía sau nền cho tươi tắn, sinh động hơn mà không làm ảnh hưởng xấu đến da mẫu.
  - **Thao tác**:
    - Tạo *Selective Color* Adjustment Layer.
    - Chọn kênh: **Greens**.
    - Tăng sắc xanh lá: Giảm thanh `Magenta` (ví dụ `-56%`), tăng nhẹ `Yellow` (+10%) để cỏ vàng ấm hoặc giảm Cyan để cỏ xanh mướt.
    - Chọn kênh: **Yellows** để tinh chỉnh thêm sắc vàng của đất/cỏ khô nếu có.
  - **Xử lý Layer Mask**:
    - Sử dụng Brush màu đen (`B`), Opacity thấp, tô lên vùng da mặt và quần áo của mẫu trên Layer Mask của Selective Color để loại bỏ tác động màu lên mẫu, giữ nguyên da gốc tự nhiên.

- **`[18:42]` — Ví dụ thực tế 2: Biến đổi phong cảnh thành chiều tà (Sunset/Golden Hour) + Sky Replacement**:
  - **Thao tác 1 (Thay trời)**:
    - Nhấn `Ctrl + J` nhân đôi layer gốc.
    - Vào *Select* > **Sky** để Photoshop tự động chọn vùng trời.
    - Vào *Edit* > **Sky Replacement**, chọn mẫu bầu trời hoàng hôn (Spectacular / Sunset) phù hợp, chọn Output: *New Layers*.
  - **Thao tác 2 (Blended màu cảnh vật bằng Selective Color)**:
    - Tạo *Selective Color* layer để đồng bộ màu cảnh vật bên dưới với bầu trời hoàng hôn.
    - Chọn kênh **Greens**: Kéo giảm `Cyan`, tăng `Yellow` và `Black` để chuyển các vùng cỏ xanh thành sắc nâu đỏ ấm áp của buổi chiều tà.
    - Chọn kênh **Yellows**: Tăng độ đậm đà cho các mảng sáng vàng.
  - **Thao tác 3 (Tăng chiều sâu với Curves)**:
    - Thêm *Curves* Adjustment Layer, kéo chữ S nhẹ hoặc kéo vùng sáng/tối để tạo hiệu ứng chiều tà âm u, chân thực (shadow tối sâu, highlight giữ ấm).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / Ám da mẫu**: Khi tinh chỉnh các kênh màu nền (Greens, Yellows), rất dễ làm da mẫu bị ám sắc xanh hoặc vàng nghệ. *Khắc phục*: Luôn sử dụng Layer Mask kết hợp Brush mềm đen để che vùng da mẫu.
- **Lỗi màu sắc quá gắt (Kéo thông số quá đà)**: Sử dụng chế độ *Absolute* không đúng chỗ sẽ làm mất chi tiết vùng màu (biến thành khối màu bết đặc). *Khắc phục*: Ưu tiên dùng *Relative* trước, chỉ dùng *Absolute* khi muốn xử lý nghệ thuật đặc biệt.
- **Checklist trước khi chốt file**:
  - Bật/tắt mắt (Visibility) của Adjustment Layer để so sánh Before/After.
  - Kiểm tra các vùng giao thoa (viền áo, viền tóc, da mẫu) xem có bị viền màu lạ (haloing/color fringe) do chỉnh kênh màu quá mạnh không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là cách mô phỏng logic của Selective Color và quản lý file PSD bằng Python:

### A. Đọc cấu trúc PSD với `ag-psd`
```python
import numpy as np
import cv2
from ag_psd import PSDImage

# Đọc file PSD
psd = PSDImage.load('path_to_file.psd')

# Duyệt qua các layer để tìm Selective Color adjustment layer
for layer in psd.layers:
    if layer.name == 'Selective Color 1':
        # Đọc thông số thiết lập trong extra data của adjustment layer
        pass
```

### B. Xử lý logic Selective Color trong OpenCV / NumPy
Vì `ag-psd` lưu trữ cấu trúc layer nhưng không tự render toàn bộ engine màu phức tạp của Photoshop, ta có thể tái tạo logic dịch chuyển kênh màu (Color Channel Mapping) bằng OpenCV:

```python
def apply_selective_color(image_bgr, target_color_channel, cyan_delta, magenta_delta, yellow_delta, black_delta, mode='relative'):
    """
    Mô phỏng logic Selective Color trên không gian màu CMYK/BGR bằng OpenCV.
    - image_bgr: ảnh đầu vào (BGR)
    - target_color_channel: 'reds', 'greens', 'yellows', v.v.
    - cyan_delta, magenta_delta, yellow_delta, black_delta: giá trị từ -1.0 đến 1.0 (-100% đến 100%)
    """
    # Chuyển đổi BGR sang CMY hoặc LAB để dễ khoanh vùng màu sắc
    # Ví dụ đơn giản hóa việc điều chỉnh kênh màu qua không gian HSV/LAB:
    
    # 1. Tạo mask khoanh vùng màu mục tiêu (ví dụ: Reds hoặc Greens)
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    
    if target_color_channel == 'greens':
        # Dải màu xanh lá trong HSV
        lower_bound = np.array([35, 40, 40])
        upper_bound = np.array([85, 255, 255])
        mask = cv2.inRange(hsv, lower_bound, upper_bound)
    elif target_color_channel == 'reds':
        # Dải màu đỏ trong HSV (đỏ nằm ở 2 đầu dải H)
        lower1 = np.array([0, 50, 50])
        upper1 = np.array([10, 255, 255])
        mask1 = cv2.inRange(hsv, lower1, upper1)
        
        lower2 = np.array([170, 50, 50])
        upper2 = np.array([180, 255, 255])
        mask2 = cv2.inRange(hsv, lower2, upper2)
        
        mask = cv2.bitwise_or(mask1, mask2)
    else:
        mask = np.ones(image_bgr.shape[:2], dtype=np.uint8) * 255

    # 2. Áp dụng delta màu dựa theo nguyên lý đối nghịch
    # Red tăng -> Giảm Cyan (kênh BGR tương ứng)
    # Green tăng -> Giảm Magenta
    # Yellow tăng -> Giảm Blue
    
    result = image_bgr.copy().astype(np.float32)
    
    # Chuyển mask sang float để blend mượt mà (tránh gắt viền)
    mask_float = mask.astype(np.float32) / 255.0
    mask_3ch = cv2.merge([mask_float, mask_float, mask_float])

    # Tác động cộng/trừ các kênh BGR tương ứng với CMY delta
    # BGR space: Blue channel đối nghịch Yellow, Green đối nghịch Magenta, Red đối nghịch Cyan
    if cyan_delta != 0:
        # Tăng Cyan = giảm Red, tăng Green & Blue
        result[:, :, 2] -= cyan_delta * 50 * mask_3ch[:, :, 2] # Red
    if magenta_delta != 0:
        # Tăng Magenta = giảm Green, tăng Red & Blue
        result[:, :, 1] -= magenta_delta * 50 * mask_3ch[:, :, 1] # Green
    if yellow_delta != 0:
        # Tăng Yellow = giảm Blue, tăng Red & Green
        result[:, :, 0] -= yellow_delta * 50 * mask_3ch[:, :, 0] # Blue

    # Clip giá trị về khoảng [0, 255]
    result = np.clip(result, 0, 255).astype(np.uint8)
    return result

# Sử dụng hàm:
# output_img = apply_selective_color(input_img, 'greens', cyan_delta=-0.56, magenta_delta=0.0, yellow_delta=0.1, black_delta=0.0)
```

### C. Lưu ý khi tự động hóa
- **Khác biệt cốt lõi**: Engine của Photoshop tính toán Selective Color dựa trên thuật toán CMYK độc quyền gắn liền với profile màu ICC của ảnh. Khi dịch sang OpenCV (BGR), kết quả có thể có sai lệch nhỏ về sắc độ, cần tinh chỉnh hệ số nhân (`multiplier`) cho phù hợp với từng bộ dataset ảnh cụ thể.
- **Layer Mask**: Khi code tự động, việc áp dụng Layer Mask bằng `cv2.multiply` hoặc alpha blending giúp bảo vệ các vùng như da mẫu tương tự như thao tác thủ công bằng tay trên Photoshop.
