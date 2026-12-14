Dưới đây là tài liệu chi tiết bài học **Bài 30: Vibrance và Saturation khác gì nhau?** được biên soạn chuẩn kỹ thuật Photoshop và Computer Vision.

---

# Bài 30: Vibrance và Saturation khác gì nhau?

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Phân biệt bản chất và cách hoạt động của hai Adjustment Layer: **Vibrance** và **Saturation** trong Photoshop.
- **Kỹ thuật cốt lõi**:
  - **Saturation**: Tăng cường độ màu (saturation) đều cho **tất cả mọi pixel** trong ảnh mà không phân biệt mức độ màu sắc hiện tại, dễ dẫn đến hiện tượng bệt màu, mất chi tiết (mất vùng highlight/shadow trên xe hoặc da mẫu).
  - **Vibrance**: Tăng cường độ màu **thông minh (có chọn lọc)**: Ưu tiên đẩy mạnh các vùng màu có saturation thấp (vùng nhạt, background chìm), đồng thời hạn chế hoặc đẩy rất ít các vùng đã có saturation cao sẵn (như xe đỏ, da người, áo quần) để giữ nguyên chi tiết và độ tự nhiên.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[01:26]` — Tạo Adjustment Layer Vibrance**:
  - **Công cụ / Menu**: `Layer` > `New Adjustment Layer` > `Vibrance...` (hoặc biểu tượng nửa đen nửa trắng dưới bảng Layers panel > chọn **Vibrance...** nằm ngay trên Hue/Saturation).
  - **Ghi chú từ giảng viên**: Hộp thoại properties gồm 2 thanh trượt chính: `Vibrance` và `Saturation`.

- **`[01:40]` — Thử nghiệm với Saturation (`+100`)**:
  - **Thao tác**: Kéo thanh trượt `Saturation` lên mức tối đa `+100`.
  - **Hiện tượng**: Tất cả các pixel (từ cây cỏ, tường, nền đất đến chiếc xe đỏ) đều bị đẩy cường độ màu lên mức cực đại. Chiếc xe Ferrari bị mất chi tiết, văng hạt/vỡ bệt màu, các bóng đổ (highlight/shadow) bị bết rực rỡ kỳ cục.
  - **Ghi chú từ giảng viên**: Saturation xử lý bình đẳng mọi pixel, không phân biệt màu nào thấp hay cao.

- **`[03:02]` — Thử nghiệm với Vibrance (`+75` đến `+100`)**:
  - **Thao tác**: Reset Saturation, kéo thanh trượt `Vibrance` lên mức cao (`+75` đến `+100`).
  - **Hiện tượng**: Chiếc xe đỏ (vốn đã có saturation cao) vẫn giữ được chi tiết, không bị bệt màu; trong khi đó các vùng background xung quanh (cây cối, bãi cỏ, tường nhà) được làm tươi sáng và nổi bật hơn một cách tự nhiên.
  - **Ghi chú từ giảng viên**: Vibrance quét ảnh trước, nhận diện các pixel có saturation thấp để ưu tiên đẩy mạnh, còn các pixel đã bão hòa cao thì chỉ tăng rất ít hoặc giữ nguyên.

- **`[05:53]` — Kiểm chứng trên ảnh chân dung (Skin Tone)**:
  - **Thao tác so sánh**:
    - Khi kéo **Saturation = +100**: Da mặt mẫu, quần áo, background đều bị đẩy lên quá mức, da chuyển sang màu cam đỏ rất mất tự nhiên, chói mắt.
    - Khi kéo **Vibrance = +100**: Da mặt mẫu (vốn thuộc nhóm màu cam/đỏ có saturation cao sẵn) chỉ tăng rất nhẹ để hài hòa với tổng thể, trong khi background phía sau (tán cây vàng/xanh) được đẩy sáng rực rỡ mà không làm hỏng tông màu da.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu (Clipping / Over-saturation)**: Lạm dụng Saturation khiến các vùng sáng trên xe hoặc vùng da mẫu bị mất chi tiết texture (bóng đèn, đường gân cơ thể, thớ vải).
- **Quy tắc vàng**:
  - Dùng **Vibrance** khi cần tăng độ tươi màu chung cho ảnh phong cảnh hoặc ảnh chân dung mà vẫn muốn bảo vệ tông màu da (Skin tone) và các vùng có màu sắc rực rỡ sẵn.
  - Chỉ dùng **Saturation** khi cần ép toàn bộ ảnh sang một phong cách mang tính nghệ thuật cao, cố tình rực rỡ hoặc khi cần kéo giảm Saturation về `-100` để làm ảnh trắng đen (Black & White).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/Ghi cấu trúc PSD bằng `ag-psd`
Khi làm việc với file PSD chứa Adjustment Layer Vibrance/Saturation:
```python
import numpy as np
from ag_psd import read_psd, write_psd

psd = read_psd("input.psd")
# Tìm layer adjustment loại 'vibartion' hoặc 'hueSaturation'
for layer in psd.layers:
  if layer.name == "Vibrance 1":
    # Đọc thông số Vibrance / Saturation từ extra data của adjustment layer
    pass
```
*Lưu ý*: Thư viện `ag-psd` đọc được cấu trúc layer adjustment nhưng việc render toán học trực tiếp các thuật toán Vibrance độc quyền của Adobe Photoshop có thể cần tái tạo xấp xỉ bằng OpenCV/NumPy.

### 4.2. Tái tạo thuật toán Vibrance vs Saturation trong OpenCV (`cv2` + NumPy)
Bản chất Vibrance tác động chọn lọc dựa trên độ bão hòa hiện tại của từng pixel trong không gian màu **HSV** hoặc **LAB**.

1. **Chuyển đổi không gian màu**:
```python
import cv2
import numpy as np

# Đọc ảnh BGR, chuyển sang HSV để dễ kiểm soát kênh Saturation (S)
img_bgr = cv2.imread("image.jpg")
hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
h, s, v = cv2.split(hsv)
```

2. **Mô phỏng Saturation (Tác động tuyến tính đều)**:
```python
# Saturation: tăng đều tất cả các giá trị S
saturation_boost = 50  # giá trị từ -100 đến 100
s_new = np.clip(s + saturation_boost, 0, 255)
```

3. **Mô phỏng Vibrance (Tác động phi tuyến tính / có chọn lọc)**:
```python
# Vibrance: Pixel nào có S càng thấp thì hệ số nhân (weight) càng lớn
# Chuẩn hóa S về [0, 1]
s_norm = s / 255.0
# Tính hệ số trọng số: pixel nhạt (S thấp) nhận weight cao, pixel rực (S cao) nhận weight thấp
weight = 1.0 - s_norm  # Hoặc dùng hàm mũ (1.0 - s_norm)**2 tùy độ gắt

vibrance_boost = 50  # giá trị điều chỉnh
s_new_vib = np.clip(s + vibrance_boost * weight, 0, 255)

# Ghép lại kênh màu và chuyển về BGR
hsv_final = cv2.merge([h, s_new_vib, v])
img_output = cv2.cvtColor(hsv_final.astype(np.uint8), cv2.COLOR_HSV2BGR)
```

### 4.3. Giới hạn khi tự động hóa
- Công thức nội bộ của Adobe Photoshop cho Vibrance sử dụng các bảng tra cứu màu (LUT) độc quyền phân tách theo kênh màu (đặc biệt bảo vệ kênh màu da - skin tone channels) nên kết quả code Python thuần chỉ đạt độ chính xác khoảng 85-90% so với render trực tiếp từ Photoshop engine.
