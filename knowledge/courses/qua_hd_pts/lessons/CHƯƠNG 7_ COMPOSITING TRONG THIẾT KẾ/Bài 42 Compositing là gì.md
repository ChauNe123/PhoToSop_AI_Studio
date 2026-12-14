# Bài 42: Compositing là gì?

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu bản chất định nghĩa **Compositing** (hay *Manipulation*) trong thiết kế đồ họa 2D, nắm vững hai trụ cột kỹ thuật cốt lõi để tạo ra một bức ảnh ghép hoàn chỉnh.
- **Kỹ thuật cốt lõi**: 
  1. **Masking**: Tách chủ thể ra khỏi nền cũ và sắp xếp bố cục chính xác theo không gian.
  2. **Matching**: Đồng bộ màu sắc, ánh sáng, nguồn sáng, nhiệt độ màu và thêm hiệu ứng phụ để chủ thể và nền "hòa nhập" vào chung một môi trường thực tế.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:46]` — Định nghĩa Compositing**:
  - **Mô tả**: Giới thiệu khái niệm Compositing (sự kết hợp các hình ảnh khác nhau để tạo thành một sản phẩm cuối cùng mang lại cảm giác cùng chung một nguồn sáng, ánh sáng và màu sắc).
  - **Ví dụ minh họa**: Ghép ảnh một con hổ (chủ thể) vào nền khu rừng (background), sau đó blend màu và chỉnh ánh sáng để tạo ra kết quả đồng bộ.

- **`[03:03]` — Hai bí quyết để Compositing tốt (Masking và Matching)**:
  - **Trụ cột 1**: **Masking** (Tạo vùng chọn, tách đối tượng và đặt đúng bố cục).
  - **Trụ cột 2**: **Matching** (Cân chỉnh màu sắc, ánh sáng để đồng bộ hóa nguồn sáng giữa chủ thể và background).

- **`[09:07]` — Phân tích ví dụ thực tế trên Photoshop (Layer Structure)**:
  - **Công cụ / Menu**: `Layers Panel`, `Adjustment Layer (Curves)`, `Color Lookup`, `Gradient Tool`
  - **Cấu trúc & Thứ tự Layer** (từ trên xuống dưới):
    - `Group: SunSine` (chứa hiệu ứng ánh sáng chiếu & điều chỉnh bổ sung)
    - `Layer: Lot` (Color Lookup / Color Balance đồng bộ màu chung)
    - `Layer: Tiger` (Chủ thể con hổ đã tách nền + Mask/Curves điều chỉnh cục bộ vùng tối/sáng)
    - `Layer: Background` (Nền khu rừng + Curves tăng độ sâu/tươi sáng)
  - **Ghi chú từ giảng viên**: Luôn sắp xếp Layer gọn gàng, chia nhóm rõ ràng theo từng thành phần (Chủ thể, Background, Hiệu ứng ánh sáng) để dễ kiểm soát thông số.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi lộ viền / Sai bố cục (Masking)**: Đặt chủ thể sai kích thước so với tỷ lệ phối cảnh của background (quá to hoặc quá nhỏ), hoặc nguồn sáng của background chiếu từ trái sang nhưng chủ thể lại nhận sáng từ phải sang.
- **Lỗi bệt màu / Lạc quẻ (Matching)**: Chủ thể và nền mang hai sắc độ khác nhau hoàn toàn (nền lạnh mà chủ thể nóng rực), thiếu lớp Color Lookup tổng hợp (global grading) để ép chúng chung một không gian màu.
- **Checklist kiểm tra**:
  - Đã tách viền lông/tóc sạch sẽ chưa?
  - Hướng chiếu sáng trên chủ thể đã khớp với nguồn sáng của background chưa?
  - Đã áp dụng `Curves` hoặc `Color Lookup` để đồng bộ tone màu tổng thể chưa?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc và phân tích cấu trúc PSD bằng `ag-psd`
Sử dụng thư viện Node.js/Python (`ag-psd`) để truy xuất các layer từ file Photoshop template:
```javascript
const { readPsd } = require('ag-psd');
const fs = require('fs');

const psd = readPsd(fs.readFileSync('compositing_template.psd'));
// Duyệt qua các layer để lấy alpha channel (mask), blendMode, opacity
psd.children.forEach(layer => {
    console.log(layer.name, layer.blendMode, layer.opacity);
});
```

### 4.2. Xử lý ảnh bằng Python (`cv2`, `numpy`, `PIL`) tương ứng với từng bước
```python
import cv2
import numpy as np

def composite_images(bg_path, fg_path, alpha_mask_path):
    # 1. Đọc background và foreground kèm mask (Masking step)
    bg = cv2.imread(bg_path).astype(np.float32) / 255.0
    fg = cv2.imread(fg_path).astype(np.float32) / 255.0
    mask = cv2.imread(alpha_mask_path, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
    mask = np.expand_dims(mask, axis=-1)

    # 2. Alpha Compositing (Ghép chủ thể vào nền)
    # Công thức: Output = Foreground * Alpha + Background * (1 - Alpha)
    output = fg * mask + bg * (1.0 - mask)

    # 3. Matching: Đồng bộ màu sắc (Color Matching / Histogram Matching hoặc chỉnh Curve đơn giản)
    # Ví dụ chuyển sang không gian LAB để cân chỉnh độ sáng (L channel) và màu (A, B channels)
    bg_lab = cv2.cvtColor((bg * 255).astype(np.uint8), cv2.COLOR_BGR2LAB)
    # Áp dụng adjustment curves mô phỏng qua bảngLUT (Look-Up Table)
    
    return (output * 255).astype(np.uint8)
```

### 4.3. Lưu ý khi tự động hóa
- **Feathering / Edge Blending**: Khi tách nền tự động (Matting/Segmentation như MODNet, U2Net), biên của mask cần được xử lý làm mềm (GaussianBlur nhẹ trên alpha channel) để tránh hiện tượng viền cứng (jagged edges) khi ghép vào nền mới.
- **Light Wrapping**: Trong compositing chuyên nghiệp, ánh sáng từ background thường tràn viền vào chủ thể; pipeline tự động cần tính toán thêm bước lấy mẫu màu viền background để pha vào biên chủ thể.
