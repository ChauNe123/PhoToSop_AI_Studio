Dưới đây là tài liệu chi tiết cấu trúc kỹ thuật cho bài học **"Bài Bonus 3 - Thực hành làm Poster"**, được biên soạn chuẩn xác phục vụ cho cả người học Photoshop và kỹ sư tự động hóa Pipeline Python (`ag-psd`, `OpenCV`).

---

# Bài Bonus 3 - Thực hành làm Poster

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Xây dựng hoàn chỉnh một Poster chủ đề Iron Man Avengers từ các tài nguyên thô (Background vũ trụ, Render nhân vật PNG, Lens Flare, Logo Avengers, hiệu ứng mảnh kính vỡ).
- **Kỹ thuật cốt lõi**:
  - **Masking & Clipping Mask**: Giới hạn vùng ảnh và điều chỉnh màu sắc cục bộ.
  - **Color Correction & Matching**: Sử dụng `Curves` kênh màu (RGB/Red/Green/Blue) và `Hue/Saturation` để đồng bộ sắc độ giữa nhân vật và background (tông tím/xanh không gian).
  - **Dodge & Burn (Sáng & Tối)**: Tạo chiều sâu (Depth), nổi khối và nhấn mạnh điểm sáng cho chủ thể.
  - **Lighting & Lens Effects**: Xử lý ánh sáng viền (Rim Light / Edge Glow), hiệu ứng ánh sáng môi trường (Ambient Light), và ghép nối nhiều lớp `Lens Flare` bằng các Blend Mode đặc thù (`Screen`, `Linear Dodge`, `Color Dodge`).
  - **Smart Objects Pipeline**: Đóng gói các flare/texture thành Smart Object giúp chỉnh sửa linh hoạt không suy giảm chất lượng và nhân bản (duplicate) an toàn.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Mở đầu & Giới thiệu bài thực hành**:
  - **Mục tiêu**: Phân tích tổng quan các bước xây dựng một poster từ đầu đến cuối, nêu bật hai bước cốt lõi: **Masking** (tạo vùng chọn/mặt nạ) và **Matching Color** (khớp màu chủ thể với background).

- **`01:57` — Phân tích cấu trúc Layer mẫu**:
  - **Mục tiêu**: Giảng viên tắt/bật từng Layer trong file mẫu hoàn chỉnh để phân tích các thành phần: Background, Nhân vật Iron Man, Curves điều chỉnh màu, các lớp Dodge/Burn, viền sáng, Lens Flare, mảnh kính vỡ, và Logo.

- **`12:21` — Tạo tài liệu mới (Artboard)**:
  - **Công cụ / Menu**: `File > New` (`Ctrl + N`)
  - **Thông số chính xác**: 
    - Kích thước: `1000 x 1500 px` (Hướng dọc - Vertical).
    - Color Mode: RGB, 8-bit.
    - Background Contents: White (hoặc tuỳ chọn).
  - **Thao tác**: Kéo file background vũ trụ (`space-storm-purple...`) sang Artboard mới, nhấn `Ctrl + T` giữ `Shift` để phóng to/xoay tỉ lệ, sau đó nhấn chuột phải chọn **`Convert to Smart Object`** để bảo toàn chất lượng ảnh khi scale.

- **`13:10` — Đưa nhân vật (Iron Man) vào bố cục**:
  - **Thao tác**: Kéo file PNG render nhân vật vào Artboard, `Convert to Smart Object`, căn chỉnh tỉ lệ bằng `Ctrl + T`.

- **`15:15` — Khớp màu chủ thể với Background (Color Matching)**:
  - **Công cụ / Menu**: `Layer > New Adjustment Layer > Curves` (hoặc biểu tượng Adjustment phía dưới bảng Layers).
  - **Thao tác**: 
    - Nhấn giữ phím `Alt` giữa ranh giới layer Curves và layer Iron Man để tạo **Clipping Mask** (chỉ ảnh hưởng lên nhân vật).
    - **Kênh Green**: Kéo điểm giữa thanh Curves xuống một chút để thêm sắc **tím/magenta** (khử bớt sắc xanh lá dư thừa trên stock gốc để khớp với background vũ trụ).
    - **Kênh Blue / Master**: Tinh chỉnh độ sáng tối tổng thể và vùng shadow/highlight.

- **`19:00` — Đồng bộ hóa màu sắc nền (Background Hue/Saturation)**:
  - **Công cụ / Menu**: `Hue/Saturation Adjustment Layer` + Clipping Mask vào Background.
  - **Thông số chính xác**: Kéo thanh `Hue` dịch chuyển nhẹ để background thiên về tông xanh/tím đồng bộ với nhân vật.

- **`22:50` — Tạo khối và chiều sâu bằng Dodge & Burn (Sáng & Tối)**:
  - **Công cụ / Menu**: `Curves` Layer (Dodge: kéo sáng; Burn: kéo tối) + Clipping Mask vào nhân vật.
  - **Phím tắt**: `Ctrl + I` (Đảo ngược Layer Mask từ trắng sang đen để ẩn hiệu ứng), sau đó dùng cọ vẽ **Brush** màu trắng (`B`), `Opacity/Flow` thấp (khoảng 50% hoặc nhỏ hơn), mềm (`Hardness 0%`) để tô lên các vùng highlight (làm sáng) và vùng shadow (làm tối).

- **`26:56` — Tạo ánh sáng viền (Rim Light / Edge Glow)**:
  - **Thao tác**: 
    - Tạo Layer mới (`Layer 1`), đặt tên là `Ánh sáng viền`.
    - Tạo Clipping Mask vào nhân vật (`Alt + Click`).
    - Chọn màu cho ánh sáng viền (tím/hồng/xanh tùy theo hướng ánh sáng nền), dùng Brush mềm tô dọc các đường viền giáp mí của áo giáp Iron Man.
    - **Blend Mode**: Thử các chế độ như `Linear Dodge (Add)`, `Screen`, hoặc `Color Dodge`. Giảm `Fill` hoặc `Opacity` xuống khoảng `50% - 70%` để ánh sáng hòa trộn tự nhiên.

- **`32:56` — Làm mịn và làm mượt đường viền sáng (Smudge / Blur)**:
  - **Công cụ / Menu**: Công cụ **Smudge Tool** (nằm trong nhóm Blur/Sharpen/Smudge).
  - **Thao tác**: Kéo nhẹ các nét cọ ánh sáng viền để chúng hòa quyện và ôm sát theo đường cong của bộ giáp.

- **`37:55` — Tinh chỉnh tinh vi bằng Minimum / Selection & Mask**:
  - **Công cụ / Menu**: `Filter > Other > Minimum` hoặc `Select and Mask` (Smooth, Feather) để xử lý mép viền chọn.

- **`52:43` — Thêm hiệu ứng mảnh kính vỡ (Glass Shards / Texture)**:
  - **Thao tác**: 
    - Kéo file texture kính vỡ vào Photoshop, `Convert to Smart Object`.
    - **Blend Mode**: Chọn **`Color Dodge`** hoặc **`Linear Dodge`** để loại bỏ nền đen, giữ lại các đường vỡ sáng lấp lánh.
    - Đặt layer này **dưới** layer Group nhân vật Iron Man để tạo cảm giác nhân vật đứng phía sau lớp kính vỡ.
    - Dùng **Layer Mask** + Brush đen để xóa bớt các mảnh vỡ che lấp khuôn mặt hoặc chi tiết quan trọng của nhân vật.

- **`60:18` — Xử lý hệ thống Lens Flare (Tia sáng điểm nhấn)**:
  - **Thao tác**: 
    - Kéo file Flare (`lens-flare.png`) vào, `Convert to Smart Object`.
    - Đổi Blend Mode sang **`Screen`** hoặc **`Linear Dodge`**.
    - **Mẹo xử lý Smart Object trùng nguồn**: Khi duplicate layer Flare ra nhiều vị trí (mắt, lò phản ứng ngực, găng tay vô cực) và muốn đổi màu sắc riêng cho từng flare bằng `Hue/Saturation`, phải nhấn chuột phải chọn **`New Smart Object via Copy`** để tạo bản sao độc lập (tránh trường hợp sửa 1 cái đổi màu tất cả các cái còn lại).

- **`68:48` — Hoàn thiện tổng thể với Camera Raw Filter (Color Grading cuối cùng)**:
  - **Thao tác**:
    - Gom nhóm toàn bộ các layer hiện tại thành một Smart Object tổng hợp (hoặc dùng tổ hợp phím tắt gộp layer: **`Ctrl + Alt + Shift + E`**, sau đó nhấn chuột phải chọn **`Convert to Smart Object`**).
    - **Công cụ / Menu**: `Filter > Camera Raw Filter...` (`Ctrl + Shift + A`).
    - **Thông số điều chỉnh**:
      - **Basic**: Tăng nhẹ `Texture`, `Clarity` (+10 đến +20) để tăng độ sắc nét chi tiết cứng của giáp; tinh chỉnh `Highlights`, `Shadows`.
      - **Color Mixer / Color Grading**: Cân chỉnh sắc độ màu tổng thể (Hue/Sat cho từng dải màu).
      - **Effects**: Thêm hiệu ứng **`Vignette`** (Làm tối 4 góc, kéo thanh Amount sang trái) và **`Grain`** (Thêm nhiễu hạt nhẹ, `Grain Size ~25`, `Roughness ~50`) để tạo chất điện ảnh (cinematic look) và liên kết kết cấu giữa background với nhân vật.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / Cháy sáng**: 
  - *Dấu hiệu*: Vùng sáng trên mặt/ngực Iron Man bị trắng xóa mất chi tiết (mất texture kim loại).
  - *Khắc phục*: Giảm `Opacity` hoặc `Fill` của các lớp Curves/Dodge; kiểm tra kỹ chế độ hòa trộn (tránh dùng `Normal` cho ánh sáng, ưu tiên `Screen`, `Linear Dodge` kết hợp giảm Opacity dưới 70%).
- **Lỗi lộ viền đen/trắng xung quanh nhân vật (Halos)**:
  - *Dấu hiệu*: Cắt ghép stock nhân vật chưa kỹ, để lại đường viền sáng hoặc viền tối bao quanh.
  - *Khắc phục*: Dùng công cụ Brush mềm vẽ trên Clipping Mask che khuất mép, hoặc sử dụng `Layer > Matting > Defringe`.
- **Checklist trước khi chốt file**:
  - Đã khóa (Lock) các layer quan trọng chưa?
  - Các Adjustment Layer đã được **Clipping Mask** chính xác vào đúng đối tượng cần chỉnh chưa?
  - Hiệu ứng Vignette và Grain đã áp dụng ở lớp trên cùng (merged layer) chưa?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tự động hóa quy trình dựng poster này bằng Python, chúng ta sử dụng thư viện `ag-psd` để đọc/ghi file PSD cấu trúc layer và `OpenCV` (`cv2`) / `NumPy` / `Pillow` (`PIL`) để xử lý pixel, blend mode và filter.

### 4.1. Đọc và Quản lý cấu trúc PSD với `ag-psd`
```python
import numpy as np
from PIL import Image
import cv2
from ag_psd import read_psd, write_psd

# Đọc file PSD template
psd = read_psd('template.psd', decode_layers=True)

# Duyệt qua các layer để tìm layer nhân vật hoặc background
for layer in psd.layers:
    print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Tái tạo các Blend Mode cốt lõi trong Python/OpenCV
Các Blend Mode phổ biến dùng trong poster được định nghĩa bằng công thức NumPy/OpenCV:

```python
def blend_screen(base, blend):
    # Công thức Screen: 1 - (1 - base) * (1 - blend)
    base_f = base.astype(np.float32) / 255.0
    blend_f = blend.astype(np.float32) / 255.0
    out = 1.0 - (1.0 - base_f) * (1.0 - blend_f)
    return (out * 255).astype(np.uint8)

def blend_linear_dodge(base, blend):
    # Công thức Linear Dodge (Add): min(255, base + blend)
    out = cv2.add(base, blend)
    return out

def blend_overlay(base, blend):
    base_f = base.astype(np.float32) / 255.0
    blend_f = blend.astype(np.float32) / 255.0
    out = np.where(base_f < 0.5, 
                   2.0 * base_f * blend_f, 
                   1.0 - 2.0 * (1.0 - base_f) * (1.0 - blend_f))
    return (out * 255).astype(np.uint8)
```

### 4.3. Xử lý hiệu ứng Blur, Vignette và Film Grain tự động
```python
def add_vignette(image, power=1.5):
    rows, cols = image.shape[:2]
    # Tạo kernel Gaussian 2D làm mặt nạ tối 4 góc
    kernel_x = cv2.getGaussianKernel(cols, cols / power)
    kernel_y = cv2.getGaussianKernel(rows, rows / power)
    kernel = kernel_y * kernel_x.T
    mask = kernel / kernel.max()
    
    vignetted = np.copy(image)
    for i in range(3):
        vignetted[:, :, i] = vignetted[:, :, i] * mask
    return vignetted

def add_film_grain(image, intensity=15):
    noise = np.random.normal(0, intensity, image.shape).astype(np.float32)
    noisy_image = cv2.add(image.astype(np.float32), noise)
    return np.clip(noisy_image, 0, 255).astype(np.uint8)
```

### 4.4. Lưu ý giới hạn khi tự động hóa so với Photoshop
- **Smart Objects**: `ag-psd` hỗ trợ đọc dữ liệu layer, nhưng các phép biến đổi vector hoặc Smart Object thông minh (như Camera Raw filter động) khi xuất ra code cần được raster thành pixel layer (`rasterize`) hoặc xử lý bằng các hàm filter tương đương của OpenCV (`cv2.GaussianBlur`, `cv2.filter2D`).
- **Clipping Mask**: Trong Python, mô phỏng Clipping Mask bằng cách nhân channel Alpha của layer chủ thể (Iron Man) làm mặt nạ (`mask`) cho các adjustment layer phía trên.
