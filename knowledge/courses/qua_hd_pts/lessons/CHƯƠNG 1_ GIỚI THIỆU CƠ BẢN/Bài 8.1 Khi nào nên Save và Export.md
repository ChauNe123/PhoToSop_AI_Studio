# Bài 8.1 Khi nào nên Save và Export

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Phân biệt rõ ràng mục đích sử dụng giữa **Save As** (giữ lại cấu trúc layer, chỉnh sửa sau này) và **Export As** (xuất ra file thành phẩm để xem/đăng tải), cùng việc lựa chọn định dạng file phù hợp (`PSD`, `PSB`, `TIFF`, `PNG`, `JPEG`) dựa trên dung lượng, độ phân giải và nhu cầu tương thích.
- **Kỹ thuật cốt lõi**:
  - Quản lý định dạng file gốc của Adobe: `PSD` (< 2GB) và `PSB` (> 2GB).
  - Sử dụng định dạng trung gian `TIFF` để mở ở các phần mềm ngoài hệ sinh thái Adobe nhưng vẫn giữ nguyên layer và hiệu ứng.
  - Tối ưu hóa xuất file đồ họa/ảnh chụp với `PNG` (hỗ trợ Transparency, graphic 2D nhiều màu) và `JPEG` (nén dung lượng nhẹ, nhanh gọn, không cần xóa nền).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Nội dung**: Giới thiệu phần 1 của Bài 8: Khi nào nên sử dụng Save và Export và sự khác biệt giữa chúng.

- **`[00:28]` — Phân nhánh mục đích lưu file**:
  - **Ghi chú từ giảng viên**: Đặt câu hỏi cốt lõi: *"Mục đích của file là gì?"* để quyết định chọn nhánh `Save As` hay `Export As`.

- **`[01:14]` — Lưu file giữ nguyên cấu trúc (Save As)**:
  - **Công cụ / Menu**: `File > Save As...`
  - **Phím tắt**: `Ctrl + Shift + S` (Windows) / `Cmd + Shift + S` (macOS)
  - **Mục đích**: Giữ lại tất cả layers, effects để có thể chỉnh sửa lại bất cứ lúc nào.
  - **Bất lợi**: Dung lượng file nặng, khả năng tương thích thấp (chỉ mở được trên phần mềm tạo ra nó hoặc phần mềm hỗ trợ chuyên dụng).

- **`[01:36]` — Phân loại định dạng trong Save As (Chỉ muốn mở file trong phần mềm Adobe)**:
  - **Dung lượng dưới 2GB**: 
    - **Format**: `PSD` (Photoshop Document).
    - **Đặc điểm**: Phổ biến và thông dụng nhất trong Photoshop (chiếm ~90% trường hợp sử dụng). Giới hạn dung lượng tối đa là 2GB.
  - **Dung lượng trên 2GB**:
    - **Format**: `PSB` (Photoshop Big).
    - **Đặc điểm**: Dùng cho project lớn hoặc hình ảnh có độ phân giải cực kì cao. Giới hạn dung lượng lên tới 4.2 Terabytes (TB).

- **`[02:30]` — Phân loại định dạng trong Save As (Muốn mở file trên các phần mềm khác ngoài Adobe)**:
  - **Format**: `TIFF` (`.tif` / `.tiff`).
  - **Tiện lợi**: 
    1. Hỗ trợ mở trên file / phần mềm khác (ví dụ: Paint, các phần mềm xem ảnh/vẽ).
    2. Vẫn giữ lại được các layers và effects y hệt như file `PSD`.
    3. Có thể kèm thumbnail (hình thu nhỏ) để dễ quản lý trong File Explorer.

- **`[03:38]` — Xuất file thành phẩm (Export As)**:
  - **Công cụ / Menu**: `File > Export > Export As...`
  - **Mục đích**: Lưu ra file sản phẩm cuối cùng; gộp tất cả các layers và effects thành 1 tấm hình duy nhất.
  - **Tiện lợi**: Dung lượng file nhẹ hơn rất nhiều, tương thích tuyệt đối với bất kì phần mềm nào.

- **`[04:25]` — Phân loại định dạng trong Export As**:
  - **Trường hợp 1: Giữ lại thuộc tính Transparency (Không nền / trong suốt)**:
    - **Format**: `PNG`.
    - **Ứng dụng**: Các hình ảnh cắt ghép tách nền (như mèo, mũ, máy bay) để ghép vào poster. Chỉ có PNG mới lưu được kênh Alpha (Transparency).
  - **Trường hợp 2: File chứa hình ảnh graphic 2D có nhiều màu sắc**:
    - **Format**: `PNG`.
    - **Ứng dụng**: Tối ưu hóa chất lượng và màu sắc cho các hình vẽ minh họa, graphic 2D sắc nét, không bị vỡ hạt hay nhòe màu vùng biên.
  - **Trường hợp 3: Xuất file hình ảnh nhanh gọn, nhẹ mà không cần xóa nền (Ảnh chụp thực tế)**:
    - **Format**: `JPEG` (`.jpg`).
    - **Ứng dụng**: Ảnh phong cảnh, đời sống, đồ ăn... cần nén dung lượng nhẹ, giữ màu sắc đẹp sẵn sàng gửi khách hàng hoặc đăng web.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi nhầm lẫn định dạng**: Dùng `JPEG` cho hình ảnh cần tách nền (kết quả sẽ bị lấp đầy nền trắng), hoặc dùng `PSD` để gửi file cho khách hàng không dùng Photoshop (khách hàng không mở được).
- **Checklist trước khi chốt file**:
  - Nếu còn phải sửa layer/text trong tương lai $\rightarrow$ Bắt buộc lưu `PSD` hoặc `PSB`.
  - Nếu gửi in ấn hoặc mở qua phần mềm khác nhưng vẫn cần giữ nguyên layer $\rightarrow$ Lưu `TIFF`.
  - Nếu đăng web/gửi nhanh cho khách xem thành phẩm $\rightarrow$ Xuất `JPEG` hoặc `PNG` tùy thuộc vào việc có cần nền trong suốt hay không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc và ghi cấu trúc PSD bằng `ag-psd`
Để phân tích hoặc lưu file PSD lập trình bằng Python, sử dụng thư viện `ag-psd`:
```python
import numpy as np
from ag_psd import read_psd, write_psd

# Đọc file PSD (hỗ trợ cấu trúc layer, mask, blend mode)
psd = read_psd('input.psd', read_layers=True)

print(f"Kích thước file: {psd.width}x{psd.height}")
for layer in psd.layers:
    print(f"Layer name: {layer.name}, Visible: {layer.visible}")

# Lưu lại file PSD sau khi chỉnh sửa
# write_psd(psd, 'output.psd')
```

### 4.2. Xuất file ảnh (Export) bằng OpenCV / Pillow (`cv2` / `PIL`)
Để xuất file thành phẩm dạng `PNG` (hỗ trợ kênh Alpha) hoặc `JPEG` (ảnh chụp thông thường):
```python
import cv2
from PIL import Image

# Đọc ảnh có kênh Alpha (RGBA)
img_rgba = cv2.imread('image_with_alpha.png', cv2.IMREAD_UNCHANGED)

# 1. Xuất file PNG (giữ nguyên độ trong suốt Transparency)
cv2.imwrite('output_transparent.png', img_rgba)

# 2. Xuất file JPEG (nén ảnh, bỏ kênh Alpha, thêm nền trắng nếu cần)
if img_rgba.shape[2] == 4:
    # Tách kênh alpha làm mặt nạ ghép nền trắng
    b, g, r, a = cv2.split(img_rgba)
    alpha = a / 255.0
    bg = np.ones_like(b, dtype=np.float32) * 255
    
    b_out = (b * alpha + bg * (1 - alpha)).astype(np.uint8)
    g_out = (g * alpha + bg * (1 - alpha)).astype(np.uint8)
    r_out = (r * alpha + bg * (1 - alpha)).astype(np.uint8)
    
    img_rgb = cv2.merge([b_out, g_out, r_out])
else:
    img_rgb = img_rgba

# Lưu JPEG với thông số chất lượng (compression quality 0-100)
cv2.imwrite('output_compressed.jpg', img_rgb, [cv2.IMWRITE_JPEG_QUALITY, 90])
```

### 4.3. Lưu ý quan trọng khi tự động hóa
- Python / `ag-psd` không hỗ trợ đầy đủ tất cả các Smart Objects phức tạp hoặc các Adjustment Layer đời mới nhất của Adobe Photoshop, do đó việc tự động render hiệu ứng layer phức tạp có thể khác biệt so với kết quả native của Photoshop.
- Khi xuất file `PNG` chứa Transparency từ mảng Numpy (`cv2`), cần đảm bảo mảng đầu vào có đủ 4 kênh (`BGRA`) và định dạng lưu đúng hàm hỗ trợ alpha channel.
