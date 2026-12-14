Dưới đây là tài liệu Markdown chi tiết, chuẩn kỹ thuật cho bài học **"Bài 27: Ứng dụng Blending Modes"**, tổng hợp chính xác từ hình ảnh thao tác và âm thanh của giảng viên:

---

# Bài 27: Ứng dụng Blending Modes

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu:** Ứng dụng thực tế các nhóm Blending Mode trong Photoshop để xử lý ghép hiệu ứng khói/tuyết, tinh chỉnh độ sáng tối toàn cục (Global Lighting), lồng ghép texture vải (Fabric Texture Overlay) và tăng độ sắc nét chi tiết (High Pass Sharpening).
- **Kỹ thuật cốt lõi:** Quản lý thứ tự layer, tận dụng đặc tính khử màu (Lighten xóa đen, Screen, Darken/Multiply xóa trắng, Contrast Group khử xám 50%) và kết hợp High Pass Filter + Overlay để làm sắc nét ảnh chân dung.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:10]` — Ví dụ 1: Ghép hiệu ứng khói (Smoke Effect) lên nhân vật**
  - **Công cụ / Menu**: `File > Place Embedded` (hoặc kéo thả file PNG khói có nền đen vào project)
  - **Thao tác Layer**: Đặt layer ảnh khói **phía trên** layer nhân vật (Background).
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Screen`
    - Opacity: `100%`
  - **Ghi chú từ giảng viên**: Chọn file khói có nền đen sẵn (hoặc nền tối thuần). Khi dùng mode `Screen`, Photoshop sẽ tự động làm sáng vùng ảnh khói và **xóa hoàn toàn các pixel màu đen thuần (mã RGB #000000)** mà không cần tách nền phức tạp.

- **`[01:21]` — Ví dụ 2: Ghép hiệu ứng tuyết rơi (Snow PNG) lên ảnh phong cách**
  - **Công cụ / Menu**: Thêm layer tuyết đen, nhấn `Ctrl + T` (Free Transform) để kéo giãn lấp đầy khung hình.
  - **Phím tắt**: `Ctrl + T` (Scale/Transform)
  - **Thao tác Layer**: Layer tuyết nằm trên cùng, kích hoạt Smart Object (tùy chọn) hoặc Pixel Layer.
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Screen`
    - Opacity: `100%`
  - **Ghi chú từ giảng viên**: Tương tự như khói, nền đen của layer tuyết sẽ bị triệt tiêu hoàn toàn dưới mode `Screen`, để lại các hạt tuyết sáng rơi tự nhiên trên bức ảnh ngựa nền tuyết.

- **`[02:47]` — Ví dụ 3: Tăng sáng bức ảnh phong cảnh tối bằng Curves & Screen/Multiply**
  - **Cách 1 (Nhân đôi Layer)**: `Ctrl + J` layer Background $\rightarrow$ Đổi Blend Mode thành `Screen` $\rightarrow$ Giảm `Opacity` (ví dụ `54%`) để tăng sáng.
  - **Cách 2 (Adjustment Layer chuyên nghiệp)**: 
    - Công cụ / Menu: Nhấp icon tạo Adjustment Layer (`Adjustment Layer icon` ở bảng Layers) $\rightarrow$ Chọn `Curves`.
    - Blend Mode: `Screen` (làm sáng) hoặc `Multiply` (làm tối lại nếu quá sáng).
    - **Thông số Curves**: Kéo đường cong lên để tăng sáng vùng tối, hoặc tùy chỉnh trực tiếp trên bảng Properties của Curves.
  - **Ghi chú từ giảng viên**: Cách dùng Adjustment Layer kết hợp Blend Mode `Screen`/`Multiply` cho phép kiểm soát chi tiết và linh hoạt hơn nhiều so với việc nhân đôi pixel layer (`Ctrl + J`).

- **`[04:56]` — Ví dụ 4: Lồng ghép Texture vải (Fabric Texture Overlay) vào Background ảnh chân dung**
  - **Thao tác Layer**: 
    - Đặt layer texture vải trắng lên trên layer mẫu.
    - Xoay và scale (`Ctrl + T`) vừa khít khung hình.
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Multiply`
  - **Xử lý viền/lẹm vào mẫu**: 
    - Nhân đôi layer mẫu (`Ctrl + J`) $\rightarrow$ Chọn layer mẫu bản sao $\rightarrow$ Vào `Properties` $\rightarrow$ Bấm nút **`Remove Background`** (AI Mask tự động của Photoshop).
    - Kéo layer mẫu đã tách nền lên trên cùng (phía trên layer texture vải).
  - **Ghi chú từ giảng viên**: 
    - Blend Mode `Multiply` nằm trong nhóm **Darken** có tác dụng **xóa hoàn toàn màu trắng thuần (mã RGB #FFFFFF)**, chỉ giữ lại texture vân vải và hòa trộn vào background hồng bên dưới.
    - Việc nhân đôi và tách nền mẫu giúp texture vải chỉ tác dụng vào background mà không làm bệt/lẹm vào quần áo và tóc của người mẫu.

- **`[07:29]` — Ví dụ 5: Thêm hiệu ứng nhiễu hạt Vintage (Noise Texture) vào ảnh máy ảnh cổ**
  - **Thao tác Layer**: Dán layer Noise (ảnh xám phẳng có độ nhiễu hạt) lên trên cùng.
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Overlay` hoặc `Soft Light`
    - Opacity: Giảm xuống khoảng `32%` – `37%` để hạt noise hiển thị nhẹ nhàng, tinh tế.
  - **Ghi chú từ giảng viên**: Ảnh noise có nền xám trung tính **(50% Gray - RGB #808080)**. Nhóm **Contrast Group (`Overlay`, `Soft Light`)** có đặc tính **khử hoàn toàn màu xám 50%**, chỉ giữ lại các hạt nhiễu sáng/tối để tạo hiệu ứng giả lập film máy ảnh cổ. Muốn giảm bớt độ gắt của hạt noise, chỉ cần hạ thanh `Opacity` của layer xuống.

- **`[09:40]` — Ví dụ 6: Tăng độ sắc nét chi tiết (High Pass Sharpening) cho ảnh chân dung**
  - **Thao tác Layer**: 
    - Nhân đôi layer Background: `Ctrl + J` (tạo `Layer 1`).
  - **Công cụ / Menu**: 
    - Vào `Filter > Other > High Pass...`
  - **Thông số chính xác**: 
    - `Radius`: `5.0 pixels` (tùy chỉnh to/nhỏ tùy độ chi tiết muốn lấy) $\rightarrow$ Nhấn `OK`.
  - **Blend Mode & Opacity**: 
    - Blend Mode: `Overlay` (hoặc `Soft Light`)
    - Opacity: `100%` (có thể giảm nếu quá sắc nét).
  - **Ghi chú từ giảng viên**: Lọc `High Pass` biến layer thành màu xám trung tính với các đường biên nét màu trắng/đen nổi lên. Khi kết hợp với mode `Overlay`, layer High Pass sẽ khuyếch đại độ tương phản biên (edge contrast), giúp kính, tóc và trang phục của nhân vật trở nên sắc nét, chi tiết hơn đáng kể so với ảnh gốc.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bệt màu / lộ viền đen/trắng:** 
  - *Dấu hiệu:* Khi ghép khói/tuyết (`Screen`) mà xung quanh vùng ảnh bị viền xám đục, hoặc ghép texture (`Multiply`) mà background bị bẩn.
  - *Nguyên nhân:* Ảnh nguồn tải trên mạng không phải là thuần đen/thuần trắng tuyệt đối (RGB khác #000000 hoặc #FFFFFF).
  - *Khắc phục:* Dùng công cụ `Levels` (`Ctrl + L`) hoặc `Curves` (`Ctrl + M`) trên layer hiệu ứng để đẩy mạnh vùng tối về đen tuyền hoặc vùng sáng về trắng tinh trước khi áp dụng Blending Mode.
- **Checklist kiểm tra trước khi chốt file:**
  - Kiểm tra xem các layer hiệu ứng (khói, tuyết, noise, texture) đã được đặt đúng nhóm Blending Mode chưa (`Lighten` cho nền đen, `Darken` cho nền trắng, `Contrast` cho nền xám 50%).
  - Kiểm tra độ đục (`Opacity` / `Fill`) xem hiệu ứng đã hài hòa với ảnh gốc chưa, tránh lạm dụng làm ảnh bị gai góc hoặc quá giả tạo.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD bằng `ag-psd`
Thư viện `ag-psd` (Node.js/Python wrapper) cho phép trích xuất cấu trúc layer, blend mode, opacity và mask từ file PSD:
```python
import { readPsd, writePsd } from 'ag-psd';
import fs from 'fs';

// Đọc file PSD
const buffer = fs.readFileSync('input.psd');
const psd = readPsd(buffer);

// Duyệt qua các layer để lấy blendMode và opacity
psd.children.forEach(layer => {
    console.log(layer.name, layer.blendMode, layer.opacity);
});
```

### 4.2. Xử lý ảnh bằng Python (`cv2`, `numpy`, `PIL`) tương ứng với Blending Modes
Trong Python, các Blending Mode chính được tính toán dựa trên toán tử toán học trên mảng `numpy` (kiểu `float32` trong khoảng `[0, 1]`):

- **Screen Mode (Dùng cho Khói / Tuyết / Sáng ảnh):**
  $$\text{Result} = 1 - (1 - A) \times (1 - B)$$
  ```python
  import cv2
  import numpy as np

  def blend_screen(base, blend):
      base_f = base.astype(np.float32) / 255.0
      blend_f = blend.astype(np.float32) / 255.0
      result = 1.0 - (1.0 - base_f) * (1.0 - blend_f)
      return (result * 255).astype(np.uint8)
  ```

- **Multiply Mode (Dùng cho Texture vải / Tối ảnh):**
  $$\text{Result} = A \times B$$
  ```python
  def blend_multiply(base, blend):
      base_f = base.astype(np.float32) / 255.0
      blend_f = blend.astype(np.float32) / 255.0
      result = base_f * blend_f
      return (result * 255).astype(np.uint8)
  ```

- **Overlay Mode (Dùng cho Noise / High Pass Sharpening):**
  $$\text{Result} = \begin{cases} 2 \times A \times B, & \text{nếu } A < 0.5 \\ 1 - 2 \times (1 - A) \times (1 - B), & \text{ngược lại} \end{cases}$$
  ```python
  def blend_overlay(base, blend):
      base_f = base.astype(np.float32) / 255.0
      blend_f = blend.astype(np.float32) / 255.0
      result = np.where(base_f < 0.5, 
                        2.0 * base_f * blend_f, 
                        1.0 - 2.0 * (1.0 - base_f) * (1.0 - blend_f))
      return (result * 255).astype(np.uint8)
  ```

- **Mô phỏng High Pass Filter (Sharpening):**
  ```python
  def high_pass_filter(img, radius=5):
      gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
      blur = cv2.GaussianBlur(gray, (0, 0), radius)
      # High pass = image - blur + 128 (gray 50%)
      hp = cv2.addWeighted(gray, 1.0, blur, -1.0, 128)
      return cv2.cvtColor(hp, cv2.COLOR_GRAY2BGR)
  ```

### 4.3. Giới hạn khi tự động hóa so với Photoshop
- **AI Background Removal:** Tính năng `Remove Background` của Photoshop sử dụng mô hình AI độc quyền tích hợp sẵn trong Adobe Sensei, xử lý biên tóc cực kỳ chi tiết. Khi chuyển sang Python, cần thay thế bằng các mô hình open-source như **RMBG-1.4**, **U-2-Net** hoặc **Rembg** để tự động tách nền.
- **Quản lý không gian màu (Color Space):** Photoshop xử lý ảnh ở độ sâu màu cao (16-bit/32-bit channel) và quản lý profile màu ICC chuẩn xác hơn so với các phép toán mảng đơn thuần trên OpenCV (`uint8`), đôi khi cần cẩn trọng tránh tràn bộ nhớ hoặc clipping giá trị màu (`np.clip`).
