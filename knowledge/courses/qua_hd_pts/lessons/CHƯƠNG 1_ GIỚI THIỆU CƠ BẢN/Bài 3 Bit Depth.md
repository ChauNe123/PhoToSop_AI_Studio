Dưới đây là tài liệu chi tiết cấu trúc kỹ thuật của bài học **"Bài 3: Bit Depth là gì?"**, được biên soạn chuẩn xác theo chuẩn Photoshop chuyên nghiệp và pipeline tự động hóa Computer Vision.

---

# Bài 3: Bit Depth là gì?

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu rõ bản chất của **Bit Depth** (Độ sâu màu / Color Depth / Pixel Depth), cách tính số bậc chuyển màu ($2^{\text{Bit Depth}}$), ý nghĩa của **Bit Per Channel (BPC)** trong không gian màu RGB (8-bit, 16-bit, 48-bit), và phân biệt rõ ảnh 8-bit, 16-bit với ảnh Bitmap 1-bit màu (Black & White).
- **Kỹ thuật cốt lõi trong Photoshop**: 
  - Chuyển đổi Color Mode giữa RGB Color, Grayscale và Bitmap.
  - Quản lý dung lượng file (`.psd`) giữa các định dạng Bit Depth khác nhau.
  - Phân tích hiện tượng phân rã dải màu (banding/posterization) và độ mịn gradient khi thay đổi số bit.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Giới thiệu thuật ngữ & Khái niệm tương đương**:
  - **Khái niệm**: *Bit depth* còn được gọi là *Color depth* hoặc *Pixel depth*. Tuyệt đối không nhầm lẫn với *Bitrate* (thuật ngữ dùng cho video).
  - **Nguyên lý cơ bản**: Số bit càng cao $\rightarrow$ Số shades of grey / bậc chuyển màu càng nhiều $\rightarrow$ Dải màu mịn màng, mượt mà hơn.

- **`01:49` — Công thức tính số bậc chuyển màu**:
  - **Công thức toán học**: $\text{Tổng số bậc chuyển màu} = 2^{\text{Số bit depth}}$
  - **Ví dụ**:
    - Ảnh 8-bit: $2^8 = 256$ bậc chuyển màu.
    - Ảnh 16-bit: $2^{16} = 65.536$ bậc chuyển màu.

- **`02:10` — Khái niệm BPC (Bit per Channel) trong RGB**:
  - **Cấu trúc kênh màu**: Ảnh RGB tiêu chuẩn gồm 3 kênh: **Red**, **Green**, **Blue**.
  - **Ảnh 8-bit RGB**: Chứa $8\text{-bit}$ cho mỗi kênh $\rightarrow$ Tổng cấu trúc là **24-bit**.
    - Số bậc chuyển màu tổng hợp: $256_{\text{Red}} \times 256_{\text{Green}} \times 256_{\text{Blue}} \approx \mathbf{16,7\text{ triệu bậc chuyển màu}}$.
  - **Ảnh 16-bit RGB**: Chứa $16\text{-bit}$ cho mỗi kênh $\rightarrow$ Tổng cấu trúc là **48-bit**.
    - Số bậc chuyển màu tổng hợp: $65.536 \times 65.536 \times 65.536 \approx \mathbf{281\text{ nghìn tỷ bậc chuyển màu}}$.

- **`03:25` — So sánh dung lượng file `.psd` (8-bit vs 16-bit)**:
  - **Thao tác lưu file**:
    - Menu: `File` $\rightarrow$ `Save As` $\rightarrow$ Đặt tên `8bit.psd` $\rightarrow$ `Save`.
    - Chuyển đổi Bit Depth: `Image` $\rightarrow$ `Mode` $\rightarrow$ Chọn `16 Bits/Channel`.
    - Menu: `File` $\rightarrow$ `Save As` $\rightarrow$ Đặt tên `16bit.psd` $\rightarrow$ `Save`.
  - **Kết quả dung lượng**: 
    - File `8bit.psd`: $\approx 1.653\text{ KB}$ ($1.6\text{ MB}$).
    - File `16bit.psd`: $\approx 6.881\text{ KB}$ ($\approx 7\text{ MB}$).
    - **Nhận xét**: File 16-bit nặng hơn rất nhiều lần do lưu trữ lượng thông tin màu cực lớn.

- **`05:12` — Chuyển đổi và phân tích ảnh Bitmap 1-bit màu**:
  - **Thao tác chuyển đổi Grayscale**:
    - Menu: `Image` $\rightarrow$ `Mode` $\rightarrow$ Chọn `Grayscale` $\rightarrow$ Nhấn `Discard` để xóa thông tin màu, đưa ảnh về dạng trắng đen nhiều sắc độ xám (8-bit grayscale).
  - **Thao tác chuyển đổi Bitmap (1-bit)**:
    - Menu: `Image` $\rightarrow$ `Mode` $\rightarrow$ Chọn `Bitmap`.
    - Hộp thoại `Bitmap`:
      - **Resolution**: Giữ nguyên (ví dụ `72 pixels/inch`).
      - **Method**: `Halftone Screen` / `Diffusion Dither` (Mặc định `50% Threshold` hoặc `Diffusion Dither`). Nhấn `OK`.
    - **Kết quả hiển thị khi Zoom (100%+)**: Pixel chỉ tồn tại tuyệt đối 2 màu: **Trắng hoàn toàn** và **Đen hoàn toàn**, không còn sắc độ xám trung gian.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi Banding (Sọc dải màu)**: Thường xuất hiện trên các vùng gradient lớn (bầu trời, phông nền) khi xử lý ảnh ở chế độ 8-bit và kéo chỉnh sáng/tối (Curves/Levels) quá mạnh.
- **Quyết định chọn Bit Depth**:
  - **8-bit**: Sử dụng cho ảnh web, mạng xã hội, thiết kế thông thường để tối ưu dung lượng file.
  - **16-bit**: Chỉ sử dụng cho xử lý hậu kỳ ảnh chuyên nghiệp (Professional Photography / High-end Retouching) cần giữ lại tối đa chi tiết vùng shadow/highlight để cứu ảnh.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tái tạo lại việc đọc/ghi file PSD và chuyển đổi bit depth, xử lý không gian màu bằng Python, bạn sử dụng thư viện `ag-psd` kết hợp `OpenCV` (`cv2`) và `NumPy`:

### A. Đọc cấu trúc PSD và kiểm tra Bit Depth bằng `ag-psd`
```python
import numpy as np
from ag_psd import read_psd

# Đọc file PSD
with open("path/to/image.psd", "rb") as f:
  psd = read_psd(f)

print(f"Image Width: {psd.width}, Height: {psd.height}")
# Lưu ý: ag-psd trích xuất layer dưới dạng mảng NumPy (RGBA hoặc RGB)
```

### B. Xử lý chuyển đổi Bit Depth & Color Space bằng OpenCV (`cv2`)
```python
import cv2

# 1. Đọc ảnh RGB chuẩn 8-bit
img_8bit = cv2.imread("image.jpg", cv2.IMREAD_COLOR)  # uint8 [0, 255]

# 2. Chuyển đổi sang 16-bit (mở rộng dải giá trị từ [0, 255] lên [0, 65535])
img_16bit = (img_8bit.astype(np.float32) * (65535.0 / 255.0)).astype(np.uint16)

# 3. Chuyển đổi sang Grayscale (8-bit)
gray_8bit = cv2.cvtColor(img_8bit, cv2.COLOR_BGR2GRAY)

# 4. Chuyển đổi sang Bitmap 1-bit (Thresholding nhị phân)
# Sử dụng ngưỡng Threshold 127 để đưa toàn bộ pixel về 0 (Đen) hoặc 255 (Trắng)
_, bitmap_1bit = cv2.threshold(gray_8bit, 127, 255, cv2.THRESH_BINARY)
```

### C. Lưu ý quan trọng khi tự động hóa:
1. **OpenCV mặc định xử lý ảnh 8-bit (`uint8`)**: Khi làm việc với các pipeline AI/Computer Vision tiêu chuẩn, ảnh 8-bit là tối ưu về tốc độ tính toán.
2. **Hỗ trợ 16-bit trong OpenCV**: OpenCV hỗ trợ kiểu dữ liệu `CV_16U` (uint16) cho các camera chuyên dụng hoặc ảnh y tế/RAW, tuy nhiên cần chú ý các hàm xử lý hiển thị (`cv2.imshow`) có thể cần scale lại về 8-bit để trực quan hóa đúng.
