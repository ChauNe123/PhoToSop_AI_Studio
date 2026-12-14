Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật cho bài học **Filter Gallery**, tổng hợp toàn bộ thao tác giao diện, thông số cấu hình, mẹo QC và phương án tự động hóa bằng Python.

---

# Bài 32: Filter Gallery

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Giới thiệu và ứng dụng bộ lọc tổng hợp **Filter Gallery** trong Photoshop để tạo hiệu ứng tranh vẽ, vintage, hoài cổ (grain, halftone line) và lồng ghép ảnh vào màn hình TV cũ thông qua các kỹ thuật xử lý layer thông minh, Clipping Mask và Blending Mode.
- **Kỹ thuật cốt lõi**:
  - Chuyển Layer thành **Smart Object** trước khi áp dụng bộ lọc để giữ tính chỉnh sửa (non-destructive editing).
  - Sử dụng **Filter Gallery** với nhiều **Effect Layers** chồng lấp.
  - Xử lý tương phản bằng **Curves**, **Black & White**, và **Color Lookup** (Blend Mode: *Color* / *Darker Color*).
  - Tạo vùng chọn thủ công bằng **Pen Tool** (`P`), lưu path (`Paths` panel), tạo `Make Selection` không feather để ghép ảnh vào khung màn hình TV.
  - Sử dụng **Clipping Mask** (`Alt + Click` giữa các layer) để giới hạn ảnh trong vùng hiển thị.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[01:15]` — Chuyển đổi Smart Object**
  - **Công cụ / Menu**: Nhấp chuột phải vào Background Layer > `Convert to Smart Object`.
  - **Mục đích**: Cho phép thay đổi/chỉnh sửa thông số bộ lọc bất cứ lúc nào mà không làm hỏng hình ảnh gốc (Non-destructive).

- **`[01:44]` — Truy cập Filter Gallery**
  - **Menu**: `Filter` > `Filter Gallery...`
  - **Giao diện**: Chia làm 3 cột (Danh mục thư mục hiệu ứng bên phải, cửa sổ preview ở giữa, bảng điều khiển thông số bên phải).
  - **Các thư mục hiệu ứng chính**:
    - *Artistic* (Dry Brush, Cutout, Palette Knife, Paint Daubs,...)
    - *Brush Strokes* (Accented Edges, Sprayed Strokes, Angled Strokes,...)
    - *Sketch* (Chalk & Charcoal, Base Relief, Photocopy, Stamp,...)
    - *Texture* (Craquelure, Grain, Mosaic Tiles, Stained Glass, Texturizer,...)

- **`[04:47]` — Quản lý nhiều Effect Layers trong Filter Gallery**
  - **Thao tác**: Nhấn biểu tượng dấu cộng `New effect layer` ở góc dưới bảng điều khiển Filter Gallery để chồng nhiều hiệu ứng lên nhau.
  - **Xóa Effect Layer**: Chọn layer hiệu ứng cần xóa và nhấn biểu tượng thùng rác `Delete effect layer`.

- **`[06:58]` — Tăng chi tiết Highlight bằng Curves**
  - **Công cụ / Menu**: Bấm vào biểu tượng Adjustment Layer > `Curves`.
  - **Thao tác**: Kéo điểm sáng (Highlights) lên để tăng độ rực sáng của vùng trời/mây, kéo vùng tối (Shadows) về vị trí ban đầu để cân bằng tương phản.
  - **Bật/Tắt Layer**: Nhấp vào icon con mắt bên cạnh layer để so sánh trước/sau (Before/After).

- **`[07:55]` — Chuyển ảnh sang trắng đen phong cách cổ điển**
  - **Công cụ / Menu**: Thêm Adjustment Layer > `Black & White`.
  - **Thông số tùy chỉnh**: Tăng/giảm thanh trượt `Reds` (vùng da sáng) và `Yellows` (vùng tối) để tạo độ tương phản mong muốn.

- **`[08:28]` — Thêm hiệu ứng Vignette (Tối 4 góc) bằng Camera Raw Filter**
  - **Công cụ / Menu**: `Filter` > `Camera Raw Filter...`
  - **Thông số chính**:
    - `Effects` > `Vignetting`: Kéo thanh trượt về giá trị âm (khoảng `-55`) để làm tối 4 góc ảnh, tạo cảm giác hoài cổ, authentic.

- **`[09:14]` — Thêm màu Vintage bằng Color Lookup**
  - **Công cụ / Menu**: Adjustment Layer > `Color Lookup`.
  - **3DLUT File**: Chọn các profile màu (ví dụ: `DropBlues.3DL` hoặc các preset Kodak/Fuji).
  - **Blend Mode**: Chuyển chế độ hòa trộn của layer Color Lookup từ `Normal` sang `Color` để chỉ lấy sắc độ màu mà không làm thay đổi độ sáng gốc.

- **`[13:38]` — Tạo vùng chọn màn hình TV bằng Pen Tool**
  - **Công cụ / Menu**: `Pen Tool` (Phím tắt: `Key P`).
  - **Thao tác**: Viền quanh khung màn hình TV theo các điểm neo (anchor points) để tạo đường cong chính xác.
  - **Lưu Path**: Mở bảng `Paths` panel > Nhấp đúp vào *Work Path* > Đặt tên `TV`.
  - **Chuyển Path thành Selection**: Nhấp chuột phải vào path `TV` > `Make Selection...` với `Feather Radius = 0` (để cạnh sắc nét).

- **`[15:10]` — Ghép ảnh vào màn hình TV (Clipping Mask & Blending Mode)**
  - **Thao tác**: 
    1. Duplicate layer ảnh phong cảnh (`Ctrl + J`).
    2. Kéo layer ảnh phong cảnh đã áp Filter Gallery lên trên layer TV.
    3. Giữ phím `Alt` và click chuột vào giữa ranh giới giữa 2 layer (`Layer 2` và `Layer 1`) để tạo **Clipping Mask** (giới hạn ảnh chỉ hiển thị bên trong màn hình TV).
  - **Blend Mode cho màn hình TV**: Chuyển chế độ hòa trộn của layer ảnh sang `Darker Color` (hoặc `Darken` / `Color Burn`) để các đường scanline/texture hòa trộn tự nhiên với bề mặt kính màn hình TV cũ.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bệt màu / Mất chi tiết vùng tối**: Khi dùng `Curves` hoặc `Black & White`, nếu kéo quá đà sẽ làm mất thông tin chi tiết (clipped shadows/highlights). Cần kiểm tra bằng Histogram.
- **Lỗi lộ viền răng cưa**: Khi tạo `Make Selection` từ `Pen Tool`, nếu để `Feather > 0` trên màn hình TV sắc cứng sẽ gây hiện tượng mờ viền không thật. **Checklist**: Luôn để `Feather Radius = 0` khi cắt ghép vật thể có khung cứng.
- **Kiểm tra Smart Object**: Luôn đảm bảo layer gốc đã được convert sang Smart Object trước khi áp dụng `Filter Gallery` để có thể tinh chỉnh lại bán kính (Size) hoặc cường độ bất cứ lúc nào.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD bằng `ag-psd`
```python
from ag_psd import read_psd

psd = read_psd("tv_composite.psd")
for layer in psd.layers:
  print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Xử lý ảnh tương đương bằng Python (`cv2`, `numpy`)
```python
import cv2
import numpy as np

# 1. Chuyển ảnh sang trắng đen (Black & White tương đương)
img = cv2.imread("landscape.jpg")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 2. Tạo hiệu ứng Grain (Noise tương đương)
noise = np.random.normal(0, 25, img.shape).astype(np.uint8)
grain_img = cv2.add(img, noise)


# 3. Tạo hiệu ứng Vignette (Tối 4 góc)
def add_vignette(image, intensity=0.5):
  rows, cols = image.shape[:2]
  kernel_x = cv2.getGaussianKernel(cols, cols / 2)
  kernel_y = cv2.getGaussianKernel(rows, rows / 2)
  kernel = kernel_y * kernel_x.T
  mask = kernel / kernel.max()
  mask = np.dstack([mask] * 3)
  return np.clip(image * (intensity + mask * (1 - intensity)), 0, 255).astype(
      np.uint8
  )


vignette_img = add_vignette(grain_img)

# 4. Cắt ghép vào màn hình TV dùng Poly Mask (Thay cho Pen Tool Path)
pts = np.array(
    [[100, 150], [500, 140], [520, 450], [90, 460]], np.int32
)  # Tọa độ mẫu khung TV
mask = np.zeros(img.shape[:2], dtype=np.uint8)
cv2.fillPoly(mask, [pts], 255)

# Alpha compositing đưa ảnh vào vùng chọn màn hình TV
fg = cv2.bitwise_and(vignette_img, vignette_img, mask=mask)
```

### 4.3. Giới hạn khi tự động hóa
- **Filter Gallery trong Photoshop**: Sử dụng các thuật toán độc quyền của Adobe (Texture generator, artistic brush engines phức tạp) nên khi dịch sang OpenCV sẽ khó khớp 100% các texture như *Stained Glass* hoặc *Texturizer*. Nên thay thế bằng các hàm kết hợp `cv2.filter2D`, `cv2.fastNlMeansDenoising`, hoặc áp dụng pre-trained style transfer filters.
