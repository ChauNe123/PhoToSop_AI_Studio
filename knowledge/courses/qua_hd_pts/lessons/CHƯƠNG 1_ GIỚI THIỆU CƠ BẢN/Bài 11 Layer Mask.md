Dưới đây là tài liệu hướng dẫn kỹ thuật chi tiết bằng tiếng Việt được tổng hợp chuẩn xác từ toàn bộ nội dung video bài học **Bài 11: Layer Mask**:

---

# Bài 11: Layer Mask

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu bản chất và cách vận hành cốt lõi của **Layer Mask** trong Photoshop.
- **Kỹ thuật cốt lõi**: 
  - **Bản chất màu sắc mask**: Trắng (`#FFFFFF`) hiện layer, Đen (`#000000`) che layer.
  - Sử dụng **Brush Tool** (`B`) tô màu đen/trắng để ẩn/hiện vùng chọn linh hoạt, không phá hủy pixel gốc (non-destructive editing).
  - Phím tắt đảo ngược mask: `Ctrl + I` (`Cmd + I` trên macOS).
  - Tổ hợp phím tắt nhanh: Giữ `Alt` + bấm icon `Add Layer Mask` để tạo mask đen toàn bộ.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Giới thiệu bài học**:
  - **Nội dung**: Giới thiệu tổng quan về Layer Mask — công cụ quan trọng bậc nhất trong Photoshop.

- **`00:23` — Bản chất của Layer Mask (`Mask là gì?`)**:
  - **Ghi chú từ giảng viên**: Ví dụ chiếc mặt nạ chống trộm (màu đen che mặt, phần lỗ trắng hở mắt/miệng) để giải thích cơ chế: vùng trắng hiển thị, vùng đen che khuất.

- **`01:06` — Tạo Mask đầu tiên trên Layer**:
  - **Công cụ / Menu**: Panel **Layers** $\rightarrow$ Click vào icon **Add Layer Mask** (hình chữ nhật có hình tròn bên trong) ở góc dưới cùng panel Layers.
  - **Cấu trúc Layer**: Layer hình ảnh gốc (Layer 0) đi kèm thumbnail Layer Mask màu trắng bên cạnh.
  - **Ghi chú**: Mask mặc định màu trắng $\rightarrow$ Toàn bộ layer hiện 100%.

- **`01:48` — Thao tác che miền ảnh bằng Brush Tool (`B`)**:
  - **Công cụ**: **Brush Tool** (`B`).
  - **Màu Foreground**: Chọn màu đen (`#000000`). Phím tắt chuyển đổi Foreground/Background: `X`, hoặc bấm nút **Switch Foreground and Background Colors** trên thanh Toolbar.
  - **Thông số Brush**: 
    - **Hardness**: Chỉnh độ sắc/mềm của biên cọ (Hardness 100% cho biên sắc nét, Hardness thấp hoặc 0% cho biên nhòe mềm mịn).
  - **Ghi chú**: Tô màu đen lên Layer Mask để xóa/che vùng bên dưới (biến thành trong suốt/background transparency).

- **`05:14` — Tạo Mask đen và nghịch đảo Mask (`Ctrl + I`)**:
  - **Cách 1**: Giữ phím `Alt` + bấm icon **Add Layer Mask** $\rightarrow$ Tạo mask đen toàn bộ (che hoàn toàn hình ảnh).
  - **Cách 2**: Bấm icon **Add Layer Mask** tạo mask trắng $\rightarrow$ Dùng tổ hợp phím tắt **`Ctrl + I`** (`Cmd + I`) để đảo ngược (Invert) từ trắng sang đen.
  - **Thao tác**: Dùng Brush màu trắng (`#FFFFFF`) tô lên mask đen để hiển thị lại chi tiết hình ảnh.

- **`07:31` — Ứng dụng 1: Ghép nối ảnh bãi biển (Ghép sóng biển và bãi cát)**:
  - **Cấu trúc Layer**: 
    - Layer trên: Ảnh sóng biển (Layer 1).
    - Layer dưới: Ảnh bãi cát (Background).
  - **Thao tác**: 
    1. Chọn Layer trên $\rightarrow$ Thêm Layer Mask (trắng).
    2. Chọn Brush màu đen (`B`) với độ cứng (Hardness) thấp (mềm) để xóa phần bãi cát của layer trên, giữ lại phần sóng biển.
    3. Nếu tô lầm, đổi Brush sang màu trắng để tô phục hồi lại phần đã xóa.

- **`12:06` — Ứng dụng 2: Tách nền xe hơi (Jeep Rubicon)**:
  - **Công cụ / Menu**: **Quick Selection Tool** (`W`) $\rightarrow$ Click **Select Subject** trên thanh tùy chọn (Options bar) để AI tự động nhận diện xe.
  - **Cấu trúc Layer**: Layer ảnh xe $\rightarrow$ Bấm icon **Add Layer Mask** để tự động tách nền phần được chọn.
  - **Tinh chỉnh viền**: Dùng Brush màu đen (che bớt dư thừa) hoặc màu trắng (lấy lại chi tiết bị lẹm) với các giá trị Hardness linh hoạt.

- **`15:57` — Ứng dụng 3: Hiệu ứng trắng đen nền, giữ màu chủ thể (Selective Color / Black & White)**:
  - **Công cụ / Menu**: Panel **Adjustments** $\rightarrow$ Chọn **Black & White**.
  - **Cấu trúc Layer**: Layer Adjustment `Black & White 1` nằm trên cùng, đi kèm sẵn Layer Mask trắng.
  - **Thao tác**:
    1. Chọn vùng chọn chủ thể (cô gái) bằng **Quick Selection Tool** (`W`) hoặc **Select Subject**.
    2. Chọn Layer Mask của adjustment `Black & White` $\rightarrow$ Nhấn **`Ctrl + I`** để đảo mask thành đen (toàn bộ ảnh chuyển trắng đen).
    3. Dùng Brush màu trắng tô lên vị trí cô gái trên mask $\rightarrow$ Chủ thể cô gái hiện lại màu gốc, trong khi hậu cảnh giữ nguyên trắng đen.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi nhầm lẫn Target**: Thường xuyên bấm nhầm vào Thumbnail hình ảnh thay vì Thumbnail của Layer Mask, dẫn đến việc dùng Brush tô màu đè trực tiếp lên pixel ảnh thay vì tô lên mask.
- **Lỗi viền bệt / lộ răng cưa**: 
  - Khi dùng Brush có **Hardness = 100%** ở các vùng chuyển giao (như sóng biển, mép xe), viền sẽ bị cứng và giả tạo.
  - **Khắc phục**: Giảm **Hardness** của Brush xuống mức thấp (0% - 20%) và tăng/giảm Opacity của cọ để tạo độ mờ chuyển sắc mượt mà (feathered edge).
- **Checklist trước khi chốt file**:
  - Nhấn giữ phím `Shift` + click vào thumbnail Layer Mask để bật/tắt tạm thời (Disable/Enable Mask) nhằm so sánh trước và sau khi xử lý.
  - Nhấn giữ phím `Alt` + click vào thumbnail Layer Mask để kiểm tra xem mask có bị lốm đốm xám hay không (mask chuẩn chỉ nên có thuần thuần Trắng, thuần Đen và các sắc độ xám mịn màng).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/Ghi cấu trúc PSD bằng `ag-psd` (JavaScript/Node.js)
```javascript
const { readPsd, writePsd } = require('ag-psd');
const fs = require('fs');

const psd = readPsd(fs.readFileSync('input.psd'));

// Truy cập layer và mask data
psd.children.forEach(layer => {
    if (layer.mask) {
        // layer.mask.top, left, bottom, right, data (Buffer chứa ảnh xám của mask)
        console.log("Layer có mask:", layer.name);
    }
});
```

### 4.2. Xử lý Alpha Compositing & Masking tương đương trong Python (`cv2`, `numpy`, `PIL`)
```python
import cv2
import numpy as np

# 1. Đọc ảnh gốc (Layer) và ảnh Mask (ảnh xám từ 0 đến 255)
img = cv2.imread("image.jpg").astype(np.float32)
mask = cv2.imread(
    "mask.jpg", cv2.IMREAD_GRAYSCALE
).astype(np.float32)  # Trắng = 255, Đen = 0

# 2. Chuẩn hóa mask về dải [0.0, 1.0]
mask_normalized = mask / 255.0
mask_3channel = np.stack([mask_normalized, mask_normalized, mask_normalized], axis=-1)

# 3. Áp dụng Mask (Nhân ảnh với mask tương đương cơ chế Layer Mask)
masked_output = img * mask_3channel

# 4. Đảo ngược Mask (Tương đương Ctrl + I trong Photoshop)
inverted_mask = 1.0 - mask_normalized
inverted_mask_3ch = np.stack([inverted_mask, inverted_mask, inverted_mask], axis=-1)

# 5. Làm mềm biên Mask (Tương đương Feather / Soft Brush)
soft_mask = cv2.GaussianBlur(mask, (21, 21), 0)
```

### 4.3. Các giới hạn khi tự động hóa so với Photoshop:
- **Soft Brush thủ công**: Việc mô phỏng thao tác vẽ cọ mềm (Brush) theo ý muốn nghệ thuật bằng code Python đòi hỏi phải định nghĩa trước tọa độ nét vẽ (stroke coordinates), không linh hoạt bằng việc chỉnh sửa trực tiếp bằng tay trên giao diện Photoshop.
- **AI Select Subject**: Cần tích hợp các mô hình Segment Anything (SAM) hoặc DeepLabV3 trong Python để đạt độ chính xác tương đương tính năng *Select Subject* của Adobe Photoshop.
