# Bài 9: Các file format thường gặp

## 1. Mục tiêu & Tổng quan kỹ thuật
- Giới thiệu tổng quan các định dạng file phổ biến nhất khi làm việc với Adobe Photoshop: **PSD, PSB, PDF, TIFF, PNG, JPEG, RAW, GIF**.
- Hiểu rõ mục đích, tính chất, dung lượng và phạm vi ứng dụng tối ưu cho từng loại file.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:16]` — Định dạng PSD (Photoshop Document)**:
  - **Mô tả**: File thiết kế mặc định của Photoshop.
  - **Tính chất**: Chứa tất cả các Layer, Effect, chỉnh sửa có thể thay đổi bất cứ lúc nào.
  - **Dung lượng**: Hỗ trợ tối đa lên tới **2GB**.

- **`[00:51]` — Định dạng PSB (Photoshop Big)**:
  - **Mô tả**: Dùng cho các project hoặc hình ảnh có độ phân giải rất cao, dung lượng vượt quá 2GB.
  - **Dung lượng**: Hỗ trợ tối đa lên tới **4TB**.

- **`[01:36]` — Định dạng PDF (Portable Document Format)**:
  - **Mô tả**: Định dạng tài liệu văn bản phổ biến, hỗ trợ text, font chữ, hình ảnh đồ họa và hiệu ứng.
  - **Đặc điểm**: Hiển thị giống nhau trên mọi môi trường/thiết bị, không cần cài đặt Photoshop để mở, hỗ trợ in ấn tốt, dung lượng nhẹ, dễ chia sẻ.

- **`[02:21]` — Định dạng TIFF (Tagged Image File Format)**:
  - **Mô tả**: Tương tự file PSD (hỗ trợ Layer, Effect), thích hợp cho việc edit hình ảnh chất lượng cao.
  - **Đặc điểm**: Có thumbnail hiển thị trực quan hình ảnh bên trong (khác với icon mặc định của PSD), tương thích cao với các phần mềm khác (như Paint), dung lượng hiện tại đã được Photoshop tối ưu nhẹ hơn trước.

- **`[03:28]` — Định dạng PNG (Portable Network Graphics)**:
  - **Mô tả**: File hình ảnh hỗ trợ thuộc tính **Transparency (Trong suốt / Xóa nền)**.
  - **Ứng dụng**: Phù hợp lưu trữ hình ảnh 2D Graphic có nhiều màu sắc và không có nền (transparent background).

- **`[03:57]` — Định dạng JPEG / JPG**:
  - **Mô tả**: File ảnh chụp thông thường đã được nén lại và áp dụng sẵn LUT màu.
  - **Đặc điểm**: Dung lượng rất nhẹ, phù hợp gửi khách hàng xem nhanh.
  - **Lưu ý**: Tránh chỉnh sửa sâu (chỉnh sáng/tối, màu sắc quá nhiều) trên file JPEG dễ gây hiện tượng **cháy hình** (lệch dải màu) hoặc **bể hình** (artifact).

- **`[04:27]` — Định dạng RAW**:
  - **Mô tả**: File ảnh gốc từ máy ảnh chứa lượng thông tin cực lớn (chi tiết, độ sáng, màu sắc).
  - **Đặc điểm**: Dung lượng rất nặng (vài chục MB), cho phép kéo sáng/tối và chỉnh màu chuyên sâu mà không sợ giảm chất lượng ảnh. Chỉ mở được trực tiếp trong Photoshop (Camera Raw).

- **`[05:10]` — Định dạng GIF**:
  - **Mô tả**: File ảnh động chứa nhiều khung hình chạy tuần tự (giống như lật sách hoạt hình).
  - **Đặc điểm**: Dung lượng nhẹ, hỗ trợ tạo ảnh chuyển động, có thể xem trực tiếp ngay lập tức.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi chọn sai định dạng**: Gửi file `PSD` cho khách hàng xem nhanh (dung lượng nặng, khách không mở được nếu không có PTS) thay vì `JPEG`/`PNG`.
- **Lỗi chỉnh sửa trên JPEG**: Chỉnh sáng quá đà trên file JPEG gây cháy chi tiết vùng sáng/tối (bị bệt mảng màu, lộ hạt).
- **Lỗi lưu file quá 2GB dưới định dạng PSD**: Gây lỗi giật/lác file hoặc không mở được, bắt buộc phải dùng `PSB`.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Đọc và ghi file PSD bằng Python (`ag-psd`)
Thư viện `ag-psd` cho phép đọc cấu trúc file PSD (layer tree, blend modes, opacity, mask) mà không cần mở Photoshop:
```python
from ag_psd import read_psd, write_psd
import numpy as np

# Đọc file PSD
psd_file = read_psd("input.psd")

print(f"Canvas size: {psd_file.width}x{psd_file.height}")
for layer in psd_file.layers:
    print(f"Layer name: {layer.name}, Opacity: {layer.opacity}")
```

### Xử lý xuất ảnh sang các định dạng chuẩn bằng OpenCV / PIL
```python
import cv2
from PIL import Image

# Đọc ảnh bằng OpenCV (BGR)
img = cv2.imread("input.png", cv2.IMREAD_UNCHANGED) # Giữ kênh Alpha nếu có PNG trong suốt

# 1. Xuất JPEG (chú ý chất lượng nén compression quality)
cv2.imwrite("output.jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 90])

# 2. Xuất PNG (hỗ trợ trong suốt alpha channel)
cv2.imwrite("output.png", img)

# 3. Chuyển đổi RAW/Camera Raw (thường dùng thư viện rawpy cho file RAW như .CR2, .NEF)
# import rawpy
# raw = rawpy.imread('image.raw')
# rgb = raw.postprocess()
# cv2.imwrite('output_from_raw.jpg', cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
```
