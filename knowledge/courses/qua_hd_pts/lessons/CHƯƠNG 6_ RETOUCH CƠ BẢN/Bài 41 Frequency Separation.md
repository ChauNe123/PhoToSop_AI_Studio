Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật về bài học **Frequency Separation (Kĩ thuật nâng cao)** được biên soạn từ video:

---

# Bài 41: Frequency Separation (Kĩ thuật nâng cao)

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Tách biệt thành phần chi tiết bề mặt da (High Frequency - HF) và thành phần sắc độ/màu da (Low Frequency - LF) để chỉnh sửa độc lập, xử lý mụn và vết thâm hiệu quả mà không làm mất texture tự nhiên hoặc bệt màu da.
- **Kỹ thuật cốt lõi**:
  - Tách tần số bằng `Apply Image` với chế độ `Subtract`.
  - Sử dụng Layer Blend Mode: `Linear Light` cho High Frequency.
  - Xử lý chi tiết mụn bằng `Patch Tool` / `Spot Healing Brush Tool` trên HF.
  - Cân bằng sắc độ, vùng da không đều màu bằng `Patch Tool` trên LF hoặc Dodge & Burn bằng Curves kết hợp Brush Flow thấp.
  - Tự động hóa quy trình thông qua Photoshop Actions hoặc Pipeline OpenCV + `ag-psd`.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`06:27` — Tạo và đặt tên Layer cơ bản (Bước 1)**:
  - **Công cụ / Menu**: `Layer > Duplicate Layer` hoặc phím tắt.
  - **Phím tắt**: `Ctrl + J` (nhấn 2 lần để tạo 2 bản copy từ Background).
  - **Cấu trúc & Thứ tự Layer**: 
    - Layer trên: Đặt tên là `High Frequency` (viết tắt `HF`).
    - Layer dưới: Đặt tên là `Low Frequency` (viết tắt `LF`).
    - Gốc dưới cùng: `Background`.

- **`07:31` — Xử lý Layer Low Frequency (Làm mịn sắc độ)**:
  - **Công cụ / Menu**: `Filter > Blur > Gaussian Blur`.
  - **Thao tác**: Tạm ẩn mắt layer `High Frequency` bên trên.
  - **Thông số chính xác**: 
    - `Radius`: `5` px (tùy thuộc độ phân giải ảnh, làm mờ để chỉ còn giữ lại mảng màu da tổng thể, mất sạch mụn/chân lông nhỏ).
  - **Ghi chú**: Layer `LF` giữ nguyên màu da tổng thể (Skin Tone), loại bỏ hoàn toàn texture chi tiết.

- **`08:26` — Tách tần số High Frequency bằng Apply Image**:
  - **Công cụ / Menu**: Chọn layer `High Frequency`, vào `Image > Apply Image`.
  - **Thông số chính xác trong bảng Apply Image**:
    - `Source`: Chọn file ảnh hiện tại.
    - `Layer`: Chọn `LF`.
    - `Channel`: `RGB`.
    - `Blending`: `Subtract` (Trừ đi màu của Low Frequency để chỉ giữ lại chi tiết).
    - `Scale`: `2`.
    - `Offset`: `128` (giá trị xám trung tính mặc định).
  - **Blend Mode của Layer HF**: Chuyển từ `Normal` sang `Linear Light`.

- **`09:39` — Gom nhóm Layer & Kiểm tra (Group FS)**:
  - **Thao tác**: Chọn cả 2 layer `HF` và `LF`, nhấn `Ctrl + G` tạo Group đặt tên là `FS`.
  - **Kiểm tra**: Bật/tắt mắt Group `FS`. Nếu ảnh không thay đổi so với Background gốc nghĩa là thao tác tách tần số hoàn toàn chính xác.

- **`10:28` — Sử dụng Photoshop Actions (Load Action có sẵn)**:
  - **Công cụ / Menu**: `Window > Actions` (Phím tắt: `Alt + F9`).
  - **Thao tác**: Nhấp vào menu panel Actions, chọn `Load Actions`, chọn file action `Frequency Separation Action`.
  - **Lưu ý chọn phiên bản**: Chọn `PS 8-bit` hoặc `PS 16-bit` tùy theo định dạng màu của hình ảnh hiện tại để action chạy đúng thông số Gaussian Blur.

- **`11:35` — Xử lý mụn trên High Frequency (HF)**:
  - **Thao tác**: 
    - Nhân bản backup layer HF (`Ctrl + J`, đặt tên `Backup HF`, tắt mắt).
    - Thêm layer điều chỉnh `Black & White` lên trên cùng, giảm Red hết cỡ, tăng Yellow nhẹ để nổi bật mụn trên nền xám giúp dễ soi vết thâm/mụn.
  - **Công cụ / Menu**: 
    - `Patch Tool` (Phím tắt `J`).
    - `Spot Healing Brush Tool`.
  - **Thông số `Patch Tool` trên HF**:
    - `Mode`: `Normal`.
    - `Source` / `Diffusion`: `4`.
    - `Sample All Layers`: Tắt (vì chỉ muốn lấy mẫu trên chính layer HF đang chọn).
  - **Thao tác mẫu**: Khoanh vùng mụn trên `HF`, kéo sang vùng da láng mịn bên cạnh để lấy texture đắp lên, hoàn toàn không làm thay đổi màu da (`Skin Tone`).

- **`15:50` — Xử lý sắc độ da trên Low Frequency (LF)**:
  - **Thao tác**: Tạo bản backup cho LF (`Ctrl + J`, đặt tên `Backup`, tắt mắt). Tắt mắt layer `HF` để chỉ nhìn thấy `Low Frequency`.
  - **Công cụ / Menu**: `Patch Tool` (phím tắt `J`).
  - **Thao tác**: Khoanh vùng các mảng da không đều màu, thâm quầng mắt, bọng mắt, chuyển vùng sắc độ loang lổ sang vùng da chuẩn bên cạnh để cân bằng màu da mà không làm mất hạt/texture da (do layer HF đang ẩn hoặc nằm trên không bị ảnh hưởng).

- **`22:46` — Tăng chiều sâu bằng Dodge & Burn (Curves Adjustment)**:
  - **Thao tác**: Tạo 2 layer `Curves` đặt tên ngoài Group `FS`:
    - Layer 1 (Burn - Làm tối): Kéo đường chéo Curves xuống ở giữa. Đổi tên layer thành `Burn`, `Blend Mode: Normal`, `Invert Mask` (`Ctrl + I` thành mặt nạ đen).
    - Layer 2 (Dodge - Làm sáng): Kéo đường chéo Curves lên ở giữa. Đổi tên layer thành `Curves 2`, `Invert Mask` (`Ctrl + I`).
  - **Công cụ / Menu**: `Brush Tool` (Phím tắt `B`).
  - **Thông số Brush**:
    - `Opacity`: `100%`.
    - `Flow`: `2%` (rất thấp để tô kiểm soát độ đậm nhạt dần dần).
    - `Hardness`: `0%` (cọ mềm).
  - **Thao tác**: Dùng cọ trắng tô lên mặt nạ của layer `Curves` (Burn) ở các vùng tối (như hốc mắt, sống mũi dưới) và layer `Curves 2` (Dodge) ở các vùng sáng (sống mũi, gò má) để tăng khối, chiều sâu cho khuôn mặt.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu, nhựa (Plastic skin)**: Xóa quá nhiều mụn và xử lý quá đà trên `LF` làm mất hoàn toàn cấu trúc lỗ chân lông tự nhiên. *Khắc phục*: Giữ lại một số nốt ruồi hoặc chi tiết tự nhiên đặc trưng, chỉ xử lý mụn viêm/thâm lớn.
- **Lỗi lộ viền, ám màu quanh vết chấm**: Khi dùng `Patch Tool` hoặc `Healing Brush` mà quên tắt chế độ `Sample All Layers` hoặc lấy mẫu nhầm vùng biên giới giữa sáng và tối.
- **Checklist kiểm tra trước khi chốt file**:
  - Bật/tắt toàn bộ Group `FS` và Dodge & Burn để đối chiếu độ chân thực (`Before / After`).
  - Phóng to 100% kiểm tra vùng ranh giới mũi, mắt, khóe miệng xem có bị lem nhem texture hay đứt gãy mạch máu/nếp nhăn tự nhiên không.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### A. Đọc và phân tích file PSD bằng `ag-psd`
```python
from ag_psd import read_psd
from PIL import Image
import numpy as np
import cv2

# Đọc file PSD
psd = read_psd(open('path_to_file.psd', 'rb'))

# Duyệt qua các layer để tìm High Frequency và Low Frequency
# ag-psd cung cấp mảng pixel trong layer.image
```

### B. Xử lý thuật toán Frequency Separation bằng OpenCV (`cv2`)
```python
def frequency_separation(image_bgr, blur_radius=5):
    # Chuyển đổi sang ảnh float để tính toán chính xác
    img_float = image_bgr.astype(np.float32) / 255.0

    # 1. Tạo Low Frequency bằng GaussianBlur
    # Lưu ý: radius trong PS tương đương ksize trong OpenCV (kernel size = radius * 2 + 1)
    ksize = blur_radius * 2 + 1
    lf = cv2.GaussianBlur(img_float, (ksize, ksize), 0)

    # 2. Tạo High Frequency bằng công thức Subtract: Image - LF + 128 (chuẩn hóa về 0.5 trung tính)
    # Công thức Linear Light / Subtract trong PS: HF = Image - LF + 0.5
    hf = img_float - lf + 0.5
    hf = np.clip(hf, 0.0, 1.0)

    return lf, hf

def reconstruct_image(lf, hf):
    # Tái tạo lại ảnh gốc từ LF và HF theo chuẩn Linear Light
    # Image = LF + HF - 0.5
    reconstructed = lf + hf - 0.5
    reconstructed = np.clip(reconstructed * 255.0, 0, 255).astype(np.uint8)
    return reconstructed
```

### C. Xử lý khuyết điểm (Inpainting / Healing) tự động trên High Frequency
```python
def remove_blemishes_hf(hf_image, mask_blemishes):
    # Sử dụng Inpainting của OpenCV để xóa mụn trên kênh High Frequency
    # mask_blemishes là ảnh nhị phân đánh dấu vị trí các nốt mụn
    hf_uint8 = (hf_image * 255).astype(np.uint8)
    inpainted = cv2.inpaint(hf_uint8, mask_blemishes, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
    return inpainted.astype(np.float32) / 255.0
```

### D. Lưu ý quan trọng khi tự động hóa so với Photoshop:
1. **Blend Mode `Linear Light`**: Trong OpenCV, tái tạo layer `Linear Light` đòi hỏi kết hợp toán tử tuyến tính giữa `LF` và `HF` (như hàm `reconstruct_image` ở trên).
2. **Mask và Feather**: Các vùng chọn (selection) có feather trong Photoshop khi chuyển sang Python cần được xử lý bằng Gaussian Blur trên mảng alpha mask để tránh bị viền cứng (jagged edges).
3. **Dodge & Burn**: Có thể tái tạo bằng cách áp dụng các mảng điều chỉnh độ sáng (curve mapping) thông qua Lookup Table (LUT) hoặc nhân ma trận với channel lightness (L trong không gian màu LAB).
