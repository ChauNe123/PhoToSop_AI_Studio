# Bài 1: Sự khác biệt giữa đồ họa Raster và Vector

## 1. Mục tiêu & Tổng quan kỹ thuật
- Phân biệt bản chất của hai nền tảng đồ họa cốt lõi trong thiết kế: **Raster** (Sử dụng các ô lưới điểm ảnh - Pixel) và **Vector** (Sử dụng phương pháp toán học, đường thẳng, hình học).
- Hiểu ứng dụng phần mềm tương ứng: **Photoshop** sử dụng Raster, **Illustrator (Ai)** sử dụng Vector.
- Nhận thức về khả năng phóng to/thu nhỏ (Scaling) mà không bị vỡ hình hay giảm chất lượng.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu khóa học và bài học**:
  - **Nội dung**: Giới thiệu chương 1: Giới thiệu cơ bản - Bài 1: Sự khác biệt giữa Raster và Vector.

- **`[00:23]` — Định nghĩa cơ bản về Raster và Vector**:
  - **Ghi chú từ giảng viên**: Đây là tên gọi của 2 nền tảng đồ họa sử dụng cho 2 phần mềm: Photoshop (Raster) và Adobe Illustrator - Ai (Vector).

- **`[00:52]` — Khảo sát nền tảng Raster trong Photoshop**:
  - **Công cụ / Menu**: Phóng to (Zoom In) hình ảnh trong Photoshop.
  - **Cấu trúc & Thứ tự Layer**: Panel Layers đang hiển thị hình ảnh có chứa layer chứa ảnh bitmap/raster.
  - **Thông số chính xác (px / % / giá trị)**: Zoom sâu vào bức ảnh cho đến khi thấy các ô vuông nhỏ.
  - **Ghi chú từ giảng viên**: Khi zoom sát, bức ảnh lộ ra các ô vuông gọi là **Pixel**. Mỗi một ô Pixel chỉ chứa **một màu duy nhất**. Tổ hợp nhiều ô pixel khác màu xếp cạnh nhau tạo thành một tấm hình hoàn chỉnh.

- **`[02:18]` — Khảo sát nền tảng Vector trong Adobe Illustrator (Ai)**:
  - **Phần mềm**: Adobe Illustrator (`.ai`).
  - **Thông số chính xác**: Phóng to hình khối gradient đến mức cực đại (`17000%`).
  - **Ghi chú từ giảng viên**: Đồ họa Vector không dùng lưới điểm ảnh mà sử dụng **phương pháp toán học** (tọa độ điểm, đường cong, đường thẳng) do máy tính tính toán. Do đó, zoom ở mức cực đại vẫn không thấy hiện tượng vỡ hình hay xuất hiện điểm ảnh (pixel vuông).

- **`[02:53]` — So sánh trực quan khả năng phóng to/thu nhỏ giữa Photoshop và Illustrator**:
  - **Ghi chú từ giảng viên**: 
    - Photoshop (Raster): Khi phóng to ảnh mặc định vượt quá kích thước thiết kế ban đầu, điểm ảnh (pixel) bị kéo to ra gây hiện tượng rỗ/vỡ hình. Do đó, khi làm việc với Photoshop, **phải biết chính xác kích thước thiết kế** từ đầu.
    - Illustrator (Vector): Có thể phóng to, thu nhỏ tùy ý hoặc làm việc với kích thước bằng $\frac{1}{10}$ file gốc mà khi in ra vẫn giữ nguyên chất lượng sắc nét.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi vỡ hình / Bệt hạt**: Xảy ra khi dùng Photoshop thiết kế ấn phẩm kích thước lớn nhưng đặt resolution (độ phân giải) hoặc kích thước pixel ban đầu quá nhỏ.
- **Checklist kiểm tra**: 
  - Xác định đúng mục đích sử dụng (In ấn khổ lớn ưu tiên dùng Vector/Ai; Chỉnh sửa ảnh, blend màu, ghép ảnh ưu tiên dùng Raster/Photoshop).
  - Khi thiết kế file Raster, luôn kiểm tra kích thước thực tế (Actual Pixels / Print Size) trước khi xuất file.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/Ghi cấu trúc PSD với `ag-psd`
- Thư viện `ag-psd` cho phép đọc file PSD (raster layers) nhưng không thể trực tiếp giải mã các toán học vector bên trong file `.ai` trừ khi export dưới dạng vector paths hoặc rasterized layers.
- Code kiểm tra cấu trúc layer pixel trong Python:
```python
from ag_psd import psd_to_image, read_psd

psd_file = read_psd("path/to/design.psd")
for layer in psd_file.layers:
  print(layer.name, layer.blend_mode, layer.opacity)
```

### 4.2. Xử lý hình ảnh Raster tương ứng trong OpenCV (`cv2`)
- **Hiệu ứng Zoom / Phóng to điểm ảnh (Pixelation effect)**:
  Khi phóng to ảnh raster bằng thuật toán nội suy `cv2.INTER_NEAREST`, ta sẽ thấy rõ các khối pixel vuông tương tự như thao tác zoom trong Photoshop:
```python
import cv2

# Đọc ảnh gốc raster
img = cv2.imread("image.jpg")

# Phóng to ảnh bằng nội suy Nearest Neighbor để thấy rõ pixel
h, w = img.shape[:2]
zoomed_img = cv2.resize(
    img, (w * 10, h * 10), interpolation=cv2.INTER_NEAREST
)

cv2.imshow("Raster Pixel Grid", zoomed_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
```

- **Giới hạn tự động hóa**:
  - Các tệp Vector chứa thông tin đường dẫn toán học (bézier curves, vector shapes) khi chuyển sang OpenCV sẽ được chuyển đổi (rasterize) thành mảng ma trận điểm ảnh (`numpy array`), dẫn đến mất đi tính vô hạn về độ phân giải của vector nếu không xử lý đúng độ phân giải gốc (`DPI`).
