# BÀI 44: TÁCH TÓC NÂNG CAO

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Làm chủ các kỹ thuật tách tóc nâng cao trong Photoshop từ cơ bản đến phức tạp (tách mẫu trên nền trắng đơn giản và xử lý tóc rối, tóc xoăn phức tạp trên nền phức tạp).
- **Kỹ thuật cốt lõi**: 
  - Sử dụng `Select Subject`, `Lasso Tool` bổ sung vùng chọn.
  - Sử dụng công cụ `Select and Mask` kết hợp `Refine Edge Brush Tool` và tính năng `Decontaminate Colors`.
  - Kỹ thuật matching màu sắc và ánh sáng giữa chủ thể và background mới (sử dụng `Curves`, `Solid Color` blend mode `Color`, `Gradient` blend mode `Screen`).
  - Kỹ thuật dùng Brush thủ công (`Hair Brush`) kết hợp lấy mẫu màu (`Alt + Click`) để vẽ và bù đắp tóc cho các trường hợp tóc bết/lộ viền khó.
  - Quản lý Layer, Group, đặt tên chuẩn khoa học và quy tắc non-destructive (Smart Object, Adjustment Layer clipping).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Giới thiệu tổng quan bài học**:
  - **Giảng viên**: Duy Gấu Đen (Qua HD).
  - **Nội dung**: Giới thiệu bài 44 về tách tóc nâng cao trong Photoshop (Chương 7: Compositing). Bài học tập trung vào các kỹ thuật truyền thống, cốt lõi và thực tế nhất khi xử lý tách tóc mẫu trong nhiều điều kiện khác nhau.

### Phần 1: Tách tóc mẫu trên nền trắng (Ví dụ 1)
- **`00:45` — Phân tích mẫu ảnh 1**:
  - **Mẫu**: Ảnh cô gái tóc dài buông xõa trên nền trắng sáng.

- **`00:58` — Tạo vùng chọn tự động**:
  - **Công cụ / Menu**: `Select` > `Select Subject` (hoặc nhấn nút `Select Subject` trên thanh Options bar khi chọn bất kỳ công cụ Selection nào).
  - **Ghi chú từ giảng viên**: `Select Subject` giúp tạo vùng chọn nhanh cơ bản, sau đó cần kiểm tra và bù đắp các vùng còn thiếu (tóc, viền áo, ngón tay).

- **`01:18` — Bổ sung vùng chọn bằng Lasso Tool**:
  - **Công cụ / Menu**: `Lasso Tool` (Phím tắt: `L`).
  - **Thao tác**: Giữ phím `Shift` (`+`) để vẽ thêm các vùng chọn bị thiếu (vai, ngón tay), giữ phím `Alt` (`-`) để trừ bớt các vùng chọn thừa.

- **`02:30` — Tinh chỉnh biên với Select and Mask**:
  - **Công cụ / Menu**: Thanh Options bar > `Select and Mask...` (hoặc `Select` > `Select and Mask`).
  - **View Mode**: Chọn nền hiển thị (ví dụ: `On Red` hoặc `Black & White` bằng phím `F` để kiểm tra độ sạch của viền tóc).
  - **Refine Edge Brush Tool**: 
    - **Phím tắt**: `R`.
    - **Thao tác**: Tô quét dọc theo các sợi tóc tơi bay để AI Photoshop tự động tách nền trắng ra khỏi sợi tóc.
  - **Output Settings**:
    - **Decontaminate Colors**: Tick chọn để khử viền màu trắng bám quanh tóc/chủ thể.
    - **Amount**: `100%`.
    - **Output To**: `New Layer with Layer Mask`.

- **`05:45` — Ghép mẫu vào Background mới (Bãi biển)**:
  - **Công cụ / Menu**: `File` > `Place Embedded...` hoặc Copy/Paste ảnh background bãi biển (`Beach.jpg`) xuống dưới layer chủ thể.

- **`06:17` — Matching ánh sáng và màu sắc (Color & Lighting Matching)**:
  - **Phân tích**: Ánh sáng gốc trong studio của mẫu là ánh sáng trắng đều, trong khi background bãi biển có nguồn sáng vàng ấm từ hướng bên trái.
  - **Bước 1: Kiểm tra nguồn sáng background**:
    - Tạo `Adjustment Layer` > `Solid Color` (màu xám `Brightness 50%`), đổi Blend Mode thành `Color` để quan sát rõ vùng sáng/tối của background (nguồn sáng mạnh tập trung ở bên trái).
  - **Bước 2: Matching ánh sáng chủ thể với background (`Curves`)**:
    - Tạo `Adjustment Layer` > `Curves`, nhấn `Alt + Click` vào ranh giới giữa layer Curves và layer mẫu để tạo **Clipping Mask** (chỉ tác động lên mẫu).
    - Kéo chỉnh đồ thị Curves để tăng nhẹ độ sáng (Highlights) cho phù hợp với vùng sáng của background bãi biển.
  - **Bước 3: Matching màu sắc (`Curves` - Channels Red/Green)**:
    - Kéo kênh `Red` tăng nhẹ ở vùng Shadow để thêm sắc đỏ ấm áp giống màu hoàng hôn bãi biển.
    - Kéo kênh `Green` giảm nhẹ ở vùng Shadow để bù sắc tím/magenta hài hòa với môi trường xung quanh.

- **`13:06` — Làm mờ background và tạo chiều sâu (Depth of Field)**:
  - **Công cụ / Menu**: Click vào layer Background bãi biển > Chuột phải > `Convert to Smart Object`.
  - **Filter**: `Filter` > `Blur Gallery` > `Field Blur`.
  - **Thông số**: Chấm điểm Blur trên nền background và đẩy thông số Blur (ví dụ: `15px - 25px`) để tạo hiệu ứng xóa phông tự nhiên, giữ sắc nét cho chủ thể mẫu.

- **`16:26` — Thêm hiệu ứng ánh sáng (Flare / Lighting Overlay)**:
  - **Công cụ / Menu**: Tạo Layer mới (`Ctrl + Shift + N`), dùng công cụ `Gradient Tool` kéo từ góc trái (vùng nguồn sáng) sang phải.
  - **Blend Mode**: `Screen`.
  - **Màu sắc**: Chọn màu cam vàng ấm, giảm `Opacity` xuống khoảng `30%` để giả lập ánh sáng chiếu rọi thực tế lên tóc và vai mẫu.

- **`19:30` — Tổ chức Layer Group chuẩn khoa học**:
  - Sắp xếp và gom nhóm các layer thành các Group có tên và mã màu rõ ràng:
    - Group `SunShine` (Mã màu: Vàng).
    - Group `LUT` (Mã màu: Xanh lá).
    - Group `Model + Lighting` (Mã màu: Đỏ).
    - Group `Background` (Mã màu: Xanh dương).

---

### Phần 2: Tách tóc phức tạp và vẽ bù tóc thủ công (Ví dụ 2)
- **`21:23` — Phân tích mẫu ảnh 2**:
  - **Mẫu**: Cô gái tóc xoăn dày, nền tối phức tạp, nhiều sợi tóc rối bết vào nền.
  - **Vấn đề**: `Select Subject` và `Select and Mask` không thể xử lý sạch 100% các vùng tóc xoăn dày và tối.

- **`22:00` — Giải pháp thủ công kết hợp Brush (`Hair Brush`)**:
  - **Công cụ / Menu**: `Brush Tool` (`B`).
  - **Import Brush**: Vào bảng `Brushes` > Click menu góc phải > `Import Brushes...` > Chọn file `PikPerfect Hair Brushes 2021.abr` (tải từ tài nguyên bài học).

- **`22:20` — Dọn dẹp viền tóc thừa bằng Layer Mask**:
  - Chọn Layer Mask của chủ thể.
  - Dùng `Brush` màu đen (`Soft Round`) để xóa bớt các vùng viền bết màu tạp chất xung quanh tóc.

- **`24:45` — Tạo nền trắng kiểm tra và vẽ bù tóc**:
  - Tạo layer `Solid Color` trắng bên dưới để dễ soi lỗi viền tóc.
  - Chọn layer mẫu, tạo layer mới phía trên (`Layer 1`).
  - **Thao tác lấy mẫu màu và vẽ tóc (`Hair Brush`)**:
    - Chọn một brush trong bộ `Hair Brushes` (ví dụ: `Hair - Intense` hoặc `Hair - Single`).
    - Giữ phím `Alt` để hút mẫu màu tóc gần vùng cần vẽ (`Sample All Layers` bật trên thanh options bar).
    - Quẹt/vẽ thêm các sợi tóc bay tự nhiên dọc theo viền đầu để bù đắp các đoạn tóc bị đứt gãy khi tách nền.

- **`31:23` — Backup Layer và làm mờ viền tóc phụ trợ**:
  - Tạo bản sao dự phòng (`Ctrl + J` layer mẫu, đặt tên là `Backup`).
  - Sử dụng `Field Blur` trên các lớp tóc phụ phía sau để tạo độ mờ trường ảnh chân thực, khớp với góc chụp chân dung chuyên nghiệp.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Dấu hiệu nhận biết lỗi**:
  - **Viền bết màu (Halo effect)**: Vẫn còn vệt trắng hoặc màu nền cũ bám quanh chân tóc khi chuyển sang nền mới. *(Khắc phục: Sử dụng `Decontaminate Colors` trong Select and Mask hoặc dùng `Brush` vẽ đè)*.
  - **Tóc bị cắt cụt / lẹm**: Do `Select Subject` nhận diện nhầm sợi tóc mỏng là background. *(Khắc phục: Dùng `Lasso Tool` giữ Shift khoanh vùng lại hoặc dùng `Hair Brush` vẽ thủ công)*.
  - **Thiếu đồng bộ ánh sáng**: Mẫu rất sáng/nét nhưng background mờ và tối ngược sáng hoàn toàn. *(Khắc phục: Dùng `Curves` clipping mask vào mẫu để cân chỉnh lại Highlight/Shadow theo hướng nguồn sáng của background)*.
- **Checklist trước khi chốt file**:
  1. Kiểm tra layer mask ở chế độ `Black & White` (`Alt + Click` vào mask) để đảm bảo vùng tóc tơi giữ được độ xám bán trong suốt (transparency), không bị đen đặc hoặc trắng đục thô cứng.
  2. Gom nhóm Layer, đặt tên Group tiếng Anh/Việt không dấu rõ ràng kèm gán mã màu phân loại (`Color Coding`).
  3. Kiểm tra Smart Object các filter Blur để đảm bảo quy trình Non-destructive.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD bằng `ag-psd`
```python
from ag_psd import read_psd, write_psd

# Đọc file PSD bao gồm layer mask, blend mode, adjustment layers
psd = read_psd("input_composition.psd")

# Duyệt qua các layer và group
for layer in psd.layers:
    print(layer.name, layer.blend_mode, layer.opacity)
    if layer.is_group:
        for sub_layer in layer.layers:
            # Xử lý các adjustment layer như Curves, Solid Color
            pass
```

### 4.2. Xử lý ảnh tương ứng trong Python (`cv2`, `numpy`, `PIL`)
- **Tạo Clipping Mask & Áp dụng Curves (RGB/Channels)**:
  ```python
  import cv2
  import numpy as np


  def apply_curves(image, points_rgb, points_red):
    # Chuyển đổi không gian màu để chỉnh kênh Red và RGB độc lập
    img_LAB = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    # Áp dụng look-up table (LUT) cho Curves tương đương Photoshop
    # ...
    return adjusted_img
```

- **Alpha Compositing & Feather Mask (Thay thế Select and Mask)**:
  ```python
  # Tách nền và tạo alpha matte cho tóc
  # Sử dụng GrabCut hoặc AI Matting Model (MODNet / RMBG) thay thế Select Subject
  fg = cv2.imread("foreground.png", cv2.IMREAD_UNCHANGED)
  bg = cv2.imread("beach.jpg")

  # Resize background khớp kích thước foreground
  bg = cv2.resize(bg, (fg.shape[1], fg.shape[0]))

  # Alpha blending: Result = Foreground * Alpha + Background * (1 - Alpha)
  alpha = fg[:, :, 3] / 255.0
  for c in range(3):
    bg[:, :, c] = (
        fg[:, :, c] * alpha + bg[:, :, c] * (1 - alpha)
    ).astype(np.uint8)
  ```

- **Giới hạn tự động hóa so với Photoshop**:
  - Thao tác vẽ thủ công bằng `Hair Brush` và hút mẫu màu linh hoạt (`Alt + Click`) rất khó tự động hóa chính xác 100% bằng code thuần mà cần kết hợp các mô hình Deep Learning Inpainting/Matting chuyên dụng (như *Robust Video Matting* hoặc *RVM*).
