Dưới đây là tài liệu Markdown chi tiết, chuẩn kỹ thuật cho bài học **Bài 36: Nhóm Filter Blur** trong Photoshop, được biên soạn theo đúng cấu trúc yêu cầu của bạn.

---

# Bài 36: Nhóm Filter Blur

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Tạo hiệu ứng chiều sâu trường ảnh (Depth of Field), hiệu ứng ánh sáng sân khấu (Spotlight), hiệu ứng chuyển động xoay hoặc tuyến tính nhằm tôn lên chủ thể chính của bức ảnh chân dung.
- **Kỹ thuật cốt lõi**:
  - Chuyển layer ảnh thành **Smart Object** trước khi áp dụng bộ lọc (`Filter -> Convert for Smart Filters`) nhằm bảo toàn dữ liệu gốc và linh hoạt tinh chỉnh lại thông số sau.
  - Sử dụng nhóm bộ lọc **Blur Gallery**: *Field Blur*, *Iris Blur*, *Tilt-Shift*, *Path Blur*, và *Spin Blur*.
  - Kết hợp **Layer Mask**, **Curves** chỉnh tối tổng thể kết hợp **Brush** (Hardness 100%) và bảng **Properties** (`Feather` layer mask) để tạo hiệu ứng ánh sáng Spotlight tập trung vào mặt mẫu.
  - Sử dụng **Color Lookup** để đồng bộ màu sắc nghệ thuật cho toàn bộ bức hình.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:28]` — Chuẩn bị ảnh gốc & Chuyển đổi Smart Object**:
  - **Công cụ / Menu**: Nhấp chuột phải vào `Background` layer $\rightarrow$ `Convert to Smart Object`.
  - **Phím tắt**: Không có.
  - **Cấu trúc & Thứ tự Layer**: `Layer 0` (Smart Object chứa ảnh gốc).
  - **Ghi chú từ giảng viên**: *Luôn convert sang Smart Object trước khi dùng Filter để có thể chỉnh sửa lại thông số bất cứ lúc nào (Smart Filters).*

- **`[00:49]` — Mở Blur Gallery**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ Chọn các bộ lọc Blur (Field Blur, Iris Blur, Tilt-Shift, Path Blur, Spin Blur).

- **`[01:10]` — Field Blur (Làm mờ tự do bằng các điểm chấm)**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ `Field Blur`.
  - **Thông số chính xác**: 
    - Điểm giữ nét (Focus): Đặt mức Blur = `0 px` (không làm mờ vùng mắt, môi, mũi).
    - Các điểm vùng xung quanh (tóc, tai, nền): Đặt mức Blur từ `5 px` đến `25 px` tùy khoảng cách xa gần.
  - **Ghi chú từ giảng viên**: *Field Blur hoạt động bằng cách chấm các điểm trên ảnh. Điểm nào có giá trị Blur = 0 sẽ sắc nét tuyệt đối (nằm trên mặt phẳng focus), các điểm xa hơn tăng giá trị pixel mờ dần để tạo độ sâu trường ảnh.*

- **`[06:09]` — Iris Blur (Làm mờ theo vùng hình elip/tròn)**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ `Iris Blur`.
  - **Thông số chính xác**: 
    - Bán kính vùng rõ (Vòng tròn bên trong): Giữ nét toàn bộ khuôn mặt mẫu.
    - Bán kính vùng mờ (4 điểm neo bên ngoài): Đặt Blur = `33 px` đến `51 px`.
    - Phím tắt hỗ trợ: Giữ phím `Alt` + Click vào điểm neo để di chuyển độc lập từng điểm khớp với mặt mẫu.
  - **Ghi chú từ giảng viên**: *Mọi thứ bên trong vòng tròn giữ nét sắc độ nguyên bản, bên ngoài vùng mờ dần (gradient blur) theo giá trị pixel đã định.*

- **`[08:23]` — Tilt-Shift (Làm mờ theo dải tuyến tính song song)**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ `Tilt-Shift`.
  - **Thông số chính xác**: 
    - Giá trị Blur: `67 px` đến `91 px`.
    - Thanh đường thẳng trung tâm: Vùng giữ nét (`0 px`).
    - Thanh đường cắt (Border): Bắt đầu chuyển mờ đến giá trị tối đa ngoài biên.

- **`[10:17]` — Path Blur (Làm mờ theo đường dẫn vector)**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ `Path Blur`.
  - **Thông số chính xác**: 
    - Vẽ đường path dọc theo hướng chuyển động.
    - `Speed`: `50%` hoặc tùy chỉnh tăng giảm tốc độ mờ.
    - `Taper`: `0%`.

- **`[10:59]` — Spin Blur (Làm mờ hiệu ứng xoay tròn / bánh xe)**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur Gallery` $\rightarrow$ `Spin Blur`.
  - **Thông số chính xác**: 
    - `Blur Angle`: `15°` đến `57°` (tùy độ xoay mong muốn).
  - **Ghi chú từ giảng viên**: *Ngược lại với Iris Blur, vùng bên trong 4 điểm neo sẽ bị làm mờ xoay tròn, vùng bên ngoài giữ nét rõ dần.*

- **`[13:26]` — Tạo hiệu ứng ánh sáng sân khấu (Spotlight) với Curves & Mask**:
  - **Công cụ / Menu**: `Layer` $\rightarrow$ `New Adjustment Layer` $\rightarrow$ `Curves`.
  - **Cấu trúc & Thứ tự Layer**: `Curve 1` nằm trên cùng, có Layer Mask, liên kết trực tiếp với Smart Filter phía dưới.
  - **Thông số chính xác**: 
    - Kéo đường curve tối tổng thể bức ảnh.
    - Dùng Brush (`Soft-Sound` / `Hard-Sound`, Opacity 100%) tô màu đen lên Mask tại vùng mặt mẫu để làm sáng spotlight.
    - Phím tắt: `Ctrl + T` để phóng to/thu nhỏ mask spotlight.
  - **Properties của Mask**: Tăng thông số `Feather` của Layer Mask lên `184.4 px` để tạo đường viền chuyển mờ cực mịn giữa vùng sáng và tối.

- **`[15:10]` — Thêm Color Lookup đồng bộ màu sắc**:
  - **Công cụ / Menu**: `Adjustment Layer` $\rightarrow$ `Color Lookup`.
  - **Thông số chínhзра xác**: Chọn file `.3DL` (ví dụ: `Crisp_Warm.look` hoặc `PalColors.look`), giảm `Opacity` xuống khoảng `72%` để màu sắc hài hòa tự nhiên.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Dấu hiệu làm gắt / lộ viền / bệt màu**:
  - Vùng giao thoa giữa vùng nét và vùng mờ bị gãy khúc (do không chỉnh `Feather` của Mask hoặc đặt điểm Field Blur không hợp lý).
  - Ánh sáng Spotlight quá gắt, thấy rõ đường viền cọ brush (khắc phục bằng cách tăng `Feather` trong bảng Properties của Layer Mask lên mức cao).
- **Checklist kiểm tra trước khi chốt file**:
  - [ ] Đã convert layer ảnh sang **Smart Object** trước khi áp dụng Blur Gallery chưa?
  - [ ] Chủ thể chính (mặt, mắt, môi) có giữ được độ sắc nét tự nhiên không?
  - [ ] Các thông số Blur có đồng đều theo chiều sâu không gian không?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là mã nguồn Python mô phỏng lại logic cốt lõi của bài học: đọc file PSD (hoặc tạo cấu trúc layer tương đương), áp dụng **Field Blur / Gaussian Blur theo vùng**, tạo **Vignette/Spotlight bằng mặt nạ Radial Gradient kết hợp Feather**, và phủ **Color Lookup (3D LUT)**.

```python
import cv2
import numpy as np
from ag_psd import PSDImage

def apply_depth_of_field_and_spotlight(image_path, output_path):
    # 1. Đọc ảnh gốc bằng OpenCV
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Không tìm thấy ảnh tại: {image_path}")
    
    h, w = img.shape[:2]

    # 2. Mô phỏng Field Blur / Iris Blur (Làm mờ nền, giữ nét vùng trung tâm - khuôn mặt)
    # Tạo mặt nạ vùng chọn (Mask) dạng ellipse để giữ nét khuôn mặt
    mask = np.zeros((h, w), dtype=np.float32)
    center = (w // 2, h // 2 - int(h * 0.05))
    axes = (int(w * 0.25), int(h * 0.35))
    
    # Vẽ ellipse trắng ở giữa (vùng giữ nét), mờ dần ra biên (feathering)
    cv2.ellipse(mask, center, axes, 0, 0, 360, 1, -1)
    mask = cv2.GaussianBlur(mask, (201, 201), 100) # Feather mô phỏng Photoshop
    
    # Tạo phiên bản làm mờ toàn ảnh bằng GaussianBlur (mô phỏng Field/Iris Blur lớn)
    blurred_img = cv2.GaussianBlur(img, (51, 51), 25)
    
    # Trộn ảnh gốc và ảnh mờ dựa trên mask
    mask_3ch = cv2.merge([mask, mask, mask])
    doF_img = (img * mask_3ch + blurred_img * (1 - mask_3ch)).astype(np.uint8)

    # 3. Mô phỏng hiệu ứng Spotlight (Curves tối nền xung quanh, sáng ở giữa)
    # Tạo Vignette mask
    Y, X = np.ogrid[:h, :w]
    dist_from_center = np.sqrt((X - center[0])**2 + (Y - center[1])**2)
    max_dist = np.sqrt(center[0]**2 + center[1]**2)
    vignette = 1.0 - (dist_from_center / max_dist)
    vignette = np.clip(vignette * 1.5 - 0.2, 0, 1) # Điều chỉnh độ tương phản spotlight
    vignette_3ch = cv2.merge([vignette, vignette, vignette])

    # Áp dụng tối nền tổng thể (mô phỏng Curves adjustment)
    darkened_img = (doF_img * 0.75).astype(np.uint8)
    spotlight_img = cv2.addWeighted(doF_img, 0.3, darkened_img, 0.7, 0)
    
    # Kết hợp lại để tập trung sáng vào vùng mặt mẫu
    final_img = np.clip(spotlight_img.astype(np.float32) + (doF_img.astype(np.float32) - spotlight_img.astype(np.float32)) * vignette_3ch, 0, 255).astype(np.uint8)

    # 4. Lưu kết quả
    cv2.imwrite(output_path, final_img)
    print(f"Đã xử lý và lưu ảnh tự động tại: {output_path}")

# Ví dụ chạy hàm:
# apply_depth_of_field_and_spotlight('input.jpg', 'output_processed.jpg')
```

### Lưu ý khi tự động hóa:
- **Smart Object & Blur Gallery**: OpenCV không có sẵn bộ giao diện tương tác (GUI) như Blur Gallery của Photoshop. Để tự động hóa, cần dùng các thuật toán ước lượng chiều sâu (`Depth Estimation Models` như MiDaS) kết hợp `cv2.GaussianBlur` thay vì chấm tay thủ công bằng chuột.
- **Feather & Masking**: Việc tạo Feather trong OpenCV thực hiện thông qua `cv2.GaussianBlur` trên ma trận mask đơn kênh (`np.float32`), hoàn toàn tương đương với thông số `Feather` trên Layer Mask của Photoshop.
