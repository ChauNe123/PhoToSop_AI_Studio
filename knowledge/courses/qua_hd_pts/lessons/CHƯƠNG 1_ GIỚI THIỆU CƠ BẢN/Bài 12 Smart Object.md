# Bài 12: Smart Object

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hiểu sâu và ứng dụng thành thạo **Smart Object** trong Photoshop nhằm tối ưu workflow (không mất chất lượng khi scale, non-destructive với Smart Filters, và tự động hóa cập nhật cho Mockup).
- **Kỹ thuật cốt lõi**:
  - `Convert to Smart Object` từ Layer.
  - Bảo toàn pixel khi `Transform` (phóng to/thu nhỏ nhiều lần không giảm resolution).
  - Quản lý và chỉnh sửa `Smart Filters` (Gaussian Blur non-destructive).
  - Ứng dụng Mockup bằng cách chỉnh sửa nội dung bên trong file `.psb` (`Edit Contents`), liên kết tự động update qua `Ctrl + S`.
  - Phím tắt cốt lõi: `Ctrl + T` (Free Transform), `Ctrl + S` (Save), `Ctrl + Alt + Shift + E` (Merge Visible to new layer).

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:32]` — Chuẩn bị tài nguyên và minh họa vấn đề giảm chất lượng hình ảnh**:
  - **Công cụ / Menu**: Move Tool (`V`), Free Transform (`Ctrl + T`)
  - **Phím tắt**: `Ctrl + T`
  - **Cấu trúc & Thứ tự Layer**: `Layer 1` (ảnh máy bay tách nền PNG) nằm trên `Layer 0` (bãi biển).
  - **Ghi chú từ giảng viên**: Khi thu nhỏ hình ảnh thông thường bằng `Ctrl + T` rồi phóng to trở lại, pixel bị mất dẫn đến vỡ hình, mờ chi tiết.

- **`[01:58]` — Chuyển Layer thành Smart Object để bảo toàn chất lượng**:
  - **Công cụ / Menu**: Right-click layer máy bay `Layer 1` $\rightarrow$ `Convert to Smart Object`.
  - **Biểu tượng nhận diện**: Xuất hiện icon tờ giấy nhỏ ở góc phải thumbnail của Layer trong bảng Layers.
  - **Thông số chính xác**: Phóng to, thu nhỏ tùy ý qua `Ctrl + T` mà không bị mất pixel hay giảm độ nét.

- **`[03:22]` — So sánh Rasterize Layer vs Smart Object khi áp dụng Smart Filters**:
  - **Công cụ / Menu**: `Filter` $\rightarrow$ `Blur` $\rightarrow$ `Gaussian Blur`.
  - **Cấu trúc & Thứ tự Layer**: `Smart Filters` xuất hiện dưới layer, có kèm layer mặt nạ trắng (Mask) cho phép bật/tắt (icon con mắt) hoặc chỉnh sửa lại thông số Blur bất cứ lúc nào bằng cách double-click vào tên hiệu ứng `Gaussian Blur`.
  - **Ghi chú từ giảng viên**: Nếu là Rasterize Layer thường, filter sẽ ăn trực tiếp vào pixel, không thể chỉnh sửa hay hoàn tác mức độ mờ sau khi đã apply. Smart Object cho phép non-destructive editing.

- **`[06:11]` — Quy trình dựng Mockup chuyên nghiệp với Smart Object**:
  - **Công cụ / Menu**: `Ctrl + Alt + Shift + E` (Stamping visible layers), Free Transform (`Ctrl + T`), `Distort / Perspective` (Giữ `Ctrl` + click kéo các góc phối cảnh khớp màn hình laptop).
  - **Cấu trúc & Thứ tự Layer**: Layer tổng hợp các thành phần đặt trên mockup màn hình laptop.
  - **Ghi chú từ giảng viên**: Chuyển layer tổng hợp thành Smart Object trước khi `Ctrl + T` phối cảnh màn hình laptop để dễ dàng thay đổi nội dung bên trong mà không phải làm lại các bước phối cảnh phức tạp.

- **`[09:00]` — Chỉnh sửa nội dung bên trong (Edit Contents / PSB) của Smart Object**:
  - **Công cụ / Menu**: Double-click vào thumbnail của Smart Object layer $\rightarrow$ Mở ra tab file phụ (`.psb`).
  - **Thao tác**: Thêm text `VACATION`, hình chữ nhật nền màu vàng, sau đó nhấn `Ctrl + S` (Save).
  - **Ghi chú từ giảng viên**: Khi save file `.psb` bên trong, Photoshop sẽ tự động update (đồng bộ hóa) nội dung vừa sửa qua file mockup chính bên ngoài một cách tự động và nhanh chóng.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi bệt hình / mất chi tiết**: Do phóng to hình ảnh *trước* khi Convert to Smart Object. Quy chuẩn: Phải Convert to Smart Object ngay sau khi đưa hình vào file, *trước* khi thực hiện bất kỳ lệnh scale hay transform nào.
- **Lỗi không cập nhật mockup**: Quên nhấn `Ctrl + S` trong tab file `.psb` con của Smart Object dẫn đến file chính bên ngoài không nhận diện thay đổi.
- **Checklist trước khi chốt file**:
  - Kiểm tra icon Smart Object trên tất cả các layer cần biến đổi linh hoạt.
  - Kiểm tra Smart Filters đã được bật đúng thông số chưa (tránh để trạng thái tắt mắt).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Phân tích thư viện và code tương đương:
- **Đọc/ghi file PSD & Smart Object (`ag-psd`)**:
  - Thư viện `ag-psd` đọc cấu trúc layer, tuy nhiên dữ liệu của Smart Object nằm trong Embedded File (dưới định dạng PSB hoặc file gốc bên trong). Để tự động hóa mockup, pipeline Python cần trích xuất file PSB nhúng, chỉnh sửa (ví dụ: chèn text/ảnh mới bằng OpenCV/Pillow) rồi ghi đè lại vào PSD bằng `ag-psd`.
- **Phép biến đổi hình học (Perspective / Affine Transform)**:
  - Tương ứng với tính năng giữ `Ctrl + Drag` các góc trong Photoshop (`Distort / Perspective Warp`), OpenCV cung cấp hàm `cv2.getPerspectiveTransform()` và `cv2.warpPerspective()`.

```python
import cv2
import numpy as np

def apply_mockup_perspective(laptop_img, design_img, pts_src, pts_dst):
    """
    Tái tạo tính năng phối cảnh Smart Object (Distort/Perspective) trong Python.
    pts_src: 4 góc của ảnh thiết kế (design_img)
    pts_dst: 4 góc màn hình laptop trên ảnh nền (laptop_img)
    """
    # Tính ma trận biến đổi phối cảnh
    matrix = cv2.getPerspectiveTransform(pts_src, pts_dst)
    
    h, w = laptop_img.shape[:2]
    # Biến đổi phối cảnh ảnh thiết kế khớp với màn hình laptop
    warped_design = cv2.warpPerspective(design_img, matrix, (w, h))
    
    # Tạo mask để ghép ảnh mượt mà (Alpha compositing)
    gray = cv2.cvtColor(warped_design, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
    mask_inv = cv2.bitwise_not(mask)
    
    # Xóa vùng màn hình trên nền và ghép ảnh thiết kế vào
    bg = cv2.bitwise_and(laptop_img, laptop_img, mask=mask_inv)
    fg = cv2.bitwise_and(warped_design, warped_design, mask=mask)
    
    result = cv2.add(bg, fg)
    return result

# Ví dụ sử dụng:
# pts_src = np.float32([[0,0], [w_d,0], [w_d,h_d], [0,h_d]])
# pts_dst = np.float32([[x1,y1], [x2,y2], [x3,y3], [x4,y4]])
```

- **Smart Filters (Gaussian Blur non-destructive)**:
  - Trong Python, thao tác này tương đương với việc giữ một bản gốc (original array) và áp dụng `cv2.GaussianBlur(img, (ksize, ksize), sigmaX)` lên bản sao khi cần thay đổi hiệu ứng, cho phép bật/tắt (bỏ qua bước blur) bất cứ lúc nào.
