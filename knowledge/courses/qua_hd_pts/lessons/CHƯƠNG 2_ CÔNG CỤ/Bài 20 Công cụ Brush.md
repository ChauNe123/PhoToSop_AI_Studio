# Bài 20: Công cụ Brush

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Làm chủ công cụ **Brush** trong Photoshop, hiểu sâu về cấu trúc thông số (Size, Hardness, Opacity, Flow, Spacing), cách quản lý Brush Tip Shape, Import file ABR từ bên ngoài và quy trình tự tạo Custom Brush (như chữ ký, nét vẽ màu nước tách nền).
- **Kỹ thuật cốt lõi**:
  - Phân biệt Opacity và Flow.
  - Phím tắt điều khiển nhanh kích thước (`[` / `]` hoặc `Alt + Chuột phải + Kéo ngang`) và độ cứng (`Alt + Chuột phải + Kéo dọc`).
  - Quản lý Spacing trong Brush Settings để tạo nét vẽ liền mạch hoặc dạng chấm.
  - Tách nền, cân bằng sáng tối bằng Curves/Desaturate để tạo Custom Brush từ ảnh chụp/scan thực tế.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:26]` — Khởi tạo môi trường làm việc không phá hủy (Non-destructive)**:
  - **Thao tác**: Tạo một Layer mới trên bảng Layer trước khi vẽ bằng Brush để tránh thao tác trực tiếp đè lên Background.
  - **Cấu trúc Layer**: `Background` (khóa dưới cùng, màu trắng) -> `Layer 1` (nằm trên để vẽ).
  - **Ghi chú từ giảng viên**: Luôn tạo Layer mới khi dùng Brush để khi cần có thể ẩn, hiện hoặc xóa dễ dàng mà không làm hỏng hình gốc.

- **`[02:27]` — Các thuộc tính cơ bản của Brush (Size & Hardness)**:
  - **Công cụ / Menu**: Thanh Option phía trên màn hình -> Click vào biểu tượng đầu cọ (Brush Preset picker).
  - **Thông số chính xác**: 
    - `Size`: Kích thước đường kính cọ (pixel).
    - `Hardness`: Độ cứng viền cọ (ví dụ `89%` nét cứng, giảm xuống `20%` để cọ mềm nhòe dần ở viền).
  - **Phím tắt điều khiển nhanh**:
    - Thay đổi kích thước: Dùng phím `[` (thu nhỏ) / `]` (phóng to) hoặc giữ `Alt + Chuột phải` và kéo sang trái/phải.
    - Thay đổi độ cứng (Hardness): Giữ `Alt + Chuột phải` và kéo lên/xuống.

- **`[03:55]` — Phím tắt tăng/giảm Size cọ bằng bàn phím**:
  - **Phím tắt**: Phím `[` (ngoặc vuông trái) để giảm size, phím `]` (ngoặc vuông phải) để tăng size cọ nhanh.

- **`[06:22]` — Phân biệt Opacity và Flow**:
  - **`[06:26]` — Opacity**: Độ trong suốt tổng thể của nét vẽ. Dù tô nhiều lần đè lên nhau trong một nét kéo chuột, độ mờ vẫn giữ nguyên theo giá trị Opacity đã định (ví dụ `20%`).
  - **`[08:34]` — Flow**: Cường độ ra mực của cọ. Nếu giữ nguyên chuột và tô đè liên tục tại một điểm, lượng mực sẽ chồng dồn (stack) và đậm dần lên cho đến khi đạt `100%`.

- **`[10:41]` — Tùy chỉnh Spacing trong Brush Settings**:
  - **Công cụ / Menu**: `Window` -> `Brush Settings` (Phím tắt `F5`).
  - **Cấu trúc & Thông số**: Tab `Brush Tip Shape` -> `Spacing`:
    - Tăng `Spacing` (ví dụ `94%`): Khoảng cách giữa các chấm tạo nên cọ rộng ra, nét vẽ bị rời rạc thành các chấm tròn.
    - Giảm `Spacing` (ví dụ `25%` hoặc mặc định thấp): Các chấm sát khít nhau, nét vẽ mượt mà, không bị lộ vân chấm.

- **`[16:26]` — Hiệu ứng ngẫu nhiên (Shape Dynamics)**:
  - **Công cụ / Menu**: `Brush Settings` -> `Shape Dynamics`.
  - **Thông số chính xác**: 
    - `Size Jitter` (ví dụ `85%`): Thay đổi ngẫu nhiên kích thước các chấm cọ khi vẽ.
    - `Angle Jitter`: Xoay ngẫu nhiên góc độ của đầu cọ.

- **`[17:07]` — Tạo Custom Brush từ Chữ ký (Signature Brush)**:
  - **Thao tác**: 
    1. Viết chữ ký đen trên nền trắng.
    2. Dùng công cụ `Rectangular Marquee Tool` (`M`) khoanh vùng chữ ký.
    3. Vào `Edit` -> `Define Brush Preset...` -> Đặt tên (ví dụ: `chu ky`) -> `OK`.
  - **Ghi chú**: Photoshop tự động chuyển vùng chọn thành đầu cọ Brush dựa trên độ đậm nhạt (Vùng đen là nét vẽ, vùng trắng là trong suốt).

- **`[19:21]` — Tạo Custom Brush từ ảnh màu nước (Watercolor Brush)**:
  - **Thao tác**:
    1. Mở ảnh mẫu màu nước có texture giấy nền xám.
    2. Chuyển ảnh về trắng đen: `Image` -> `Adjustments` -> `Desaturate` (Phím tắt `Shift + Ctrl + U`).
    3. Tăng độ tương phản để làm trắng phông nền và làm đen nét vẽ: Dùng `Curves` (`Image` -> `Adjustments` -> `Curves`), kéo điểm sáng bên phải sang trái để làm trắng nền, kéo điểm tối bên trái sang phải để làm đậm nét.
    4. Gộp layer hiện tại: Nhấn `Ctrl + Alt + Shift + E`.
    5. Khoanh vùng bằng `Marquee Tool` (`M`) -> `Edit` -> `Define Brush Preset...` -> `OK`.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt màu / viền xám khi tạo Custom Brush**: Do ảnh gốc có phần nền chưa hoàn toàn trắng (`#FFFFFF`). *Khắc phục*: Dùng lệnh `Levels` hoặc `Curves` đẩy phần sáng của background về trắng tuyệt đối trước khi define brush.
- **Lỗi nét vẽ bị đứt đoạn, gắt hạt**: Kiểm tra thông số `Spacing` trong bảng `Brush Settings` (`F5`), đưa về giá trị thấp (`10% - 25%`) kết hợp bật `Smoothing`.
- **Checklist trước khi chốt file**:
  - Đã vẽ trên Layer mới chưa (Non-destructive)?
  - Opacity và Flow đã được thiết lập đúng mục đích (tô mảng hay tô nét chi tiết)?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/Ghi cấu trúc PSD với `ag-psd`
Thư viện `ag-psd` cho phép đọc các file `.psd` bao gồm cả thông tin layer, blend mode, opacity và layer mask:
```python
import numpy as np
from ag_psd import read_psd, write_psd

psd = read_psd("input.psd")
for layer in psd.layers:
  print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Xử lý mô phỏng nét vẽ Brush bằng Python / OpenCV
Tạo một mặt nạ nét vẽ (Stroke mask) và áp dụng lên ảnh bằng Alpha Compositing:
```python
import cv2
import numpy as np

# Tạo canvas trắng 800x800
canvas = np.ones((800, 800, 3), dtype=np.uint8) * 255

# Vẽ đường thẳng mô phỏng nét cọ (màu xanh dương, độ dày 50, viền nhòe bằng GaussianBlur)
pt1, pt2 = (100, 200), (700, 600)
color_bgr = (255, 0, 0)  # Xanh dương trong OpenCV

# Vẽ nét cơ bản
rough_stroke = cv2.line(
    canvas.copy(), pt1, pt2, color_bgr, thickness=50, lineType=cv2.LINE_AA
)

# Mô phỏng Hardness thấp (Blur viền cọ)
soft_stroke = cv2.GaussianBlur(rough_stroke, (31, 31), 10)

# Trộn alpha (Alpha Compositing) mô phỏng Opacity 50%
opacity = 0.5
final_image = cv2.addWeighted(canvas, 1 - opacity, soft_stroke, opacity, 0)

cv2.imshow("Simulated Brush Stroke", final_image)
cv2.waitKey(0)
cv2.destroyAllWindows()
```

### 4.3. Chuyển đổi ảnh scan thành Custom Brush (Thresholding & Invert)
Tương tự như bước xử lý ảnh màu nước thành trắng đen trong Photoshop:
```python
# Đọc ảnh gốc
img = cv2.imread("watercolor_sample.jpg", cv2.IMREAD_GRAYSCALE)

# Cân bằng sáng tối và khử nhiễu nền (Thresholding)
_, thresh = cv2.threshold(img, 200, 255, cv2.THRESH_BINARY)

# Đảo ngược màu để vùng nét thành màu đen, nền thành màu trắng (hoặc ngược lại tùy chuẩn brush)
brush_pattern = cv2.bitwise_not(thresh)

cv2.imwrite("custom_brush_pattern.png", brush_pattern)
```

### 4.4. Giới hạn tự động hóa
- Python/OpenCV không hỗ trợ sẵn hệ sinh thái quản lý file đầu cọ `.abr` phức tạp của Adobe Photoshop. Việc tái tạo các loại cọ đặc thù (như lông thú, hiệu ứng tản hạt scattering nâng cao) phải được xây dựng thủ công bằng ma trận kernel hoặc các mô hình tạo sinh hình ảnh.
