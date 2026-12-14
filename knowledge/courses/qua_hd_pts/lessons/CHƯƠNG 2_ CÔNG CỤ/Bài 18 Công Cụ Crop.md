Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật cho bài học "Crop hình đúng cách" trong Photoshop, kèm theo phần hướng dẫn tự động hóa bằng Python/OpenCV và `ag-psd`.

---

# Bài 18: Crop Hình Đúng Cách

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Làm chủ công cụ **Crop Tool** và **Perspective Crop Tool**, hiểu rõ cách cắt ảnh không làm mất dữ liệu gốc (Non-destructive editing), căn chỉnh tỉ lệ, độ phân giải (Resolution) theo chuẩn Social Media (Facebook, Instagram), làm thẳng ảnh bị nghiêng (Straighten) và xử lý phần thiếu bằng **Content-Aware**.
- **Kỹ thuật cốt lõi**: 
  - Vô hiệu hóa `Delete Cropped Pixels` để bảo toàn dữ liệu pixel gốc.
  - Sử dụng tùy chọn `Ratio`, `W x H x Resolution` và `Front Image`.
  - Sử dụng tính năng `Straighten` kết hợp `Content-Aware Fill` tự động lấp đầy viền trống.
  - Sử dụng **Perspective Crop Tool** để biến đổi bảng hiệu/poster 2D nghiêng thành phẳng trực diện.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:37]` — Chọn công cụ Crop Tool**:
  - **Công cụ / Menu**: `Crop Tool` (phía bên trái thanh Toolbar).
  - **Phím tắt**: Phím `C`.
  - **Cấu trúc Layer**: Layer `Background`.
  - **Ghi chú từ giảng viên**: Nhớ kỹ phím tắt `C` để chuyển đổi nhanh giữa các công cụ, tránh mất thời gian tìm kiếm trên Toolbar.

- **`[02:40]` — Tùy chọn lưu vùng pixel khi crop (Non-destructive editing)**:
  - **Thanh Options**: Bỏ chọn ô **`Delete Cropped Pixels`**.
  - **Ghi chú từ giảng viên**: 
    - Mặc định Photoshop sẽ tích chọn `Delete Cropped Pixels`, tức là các phần ảnh bị cắt sẽ bị xóa vĩnh viễn (chỉ có thể khôi phục bằng `Ctrl + Z` ngay lúc đó).
    - **Luôn luôn bỏ chọn `Delete Cropped Pixels`** để sau này nếu khách hàng muốn mở rộng lại khung hình hoặc đổi ý, ta chỉ cần chọn lại `Crop Tool` và kéo giãn ra là lấy lại được phần ảnh gốc.

- **`[04:40]` — Tùy chỉnh tỉ lệ khung hình (Aspect Ratio)**:
  - **Thanh Options**: Chọn menu thả xuống, chọn `Ratio` để crop tự do không ràng buộc tỉ lệ.
  - **Tỉ lệ chuẩn Social Media (Ví dụ Facebook Cover)**:
    - **Width**: `820 px`, **Height**: `312 px`, **Resolution**: `72 px/in`.
    - Chọn chế độ **`W x H x Resolution`** trên thanh Options để áp dụng chính xác kích thước pixel chuẩn.

- **`[08:48]` — Sử dụng nút Front Image để đồng bộ tỉ lệ và độ phân giải**:
  - **Thanh Options**: Click nút **`Front Image`** để tự động nhận diện chiều rộng, chiều cao và độ phân giải từ bức ảnh hiện tại áp dụng sang bức ảnh khác một cách nhanh chóng mà không cần nhập thủ công.

- **`[12:40]` — Sử dụng tính năng làm thẳng ảnh (Straighten)**:
  - **Thanh Options**: Click nút **`Straighten`**.
  - **Thao tác**: Click và kéo một đường thẳng dọc theo đường chân trời hoặc bức tường bị nghiêng trong ảnh. Photoshop sẽ tự động xoay và crop lại khung hình cho thẳng hàng.
  - **Lưu ý quan trọng `[15:15]`**: Khi xoay thẳng ảnh, các góc cạnh sẽ bị lòi ra ngoài (trong suốt). Phải tích chọn ô **`Content-Aware`** trên thanh Options để Photoshop tự động lấp đầy phần trống bằng AI, tránh bị mất chi tiết hoặc viền trong suốt.

- **`[17:30]` — Sử dụng Perspective Crop Tool (Crop phối cảnh)**:
  - **Công cụ / Menu**: Click giữ chuột phải tại `Crop Tool` -> Chọn **`Perspective Crop Tool`**.
  - **Thao tác**: Click lần lượt 4 góc của bảng hiệu/poster đang bị nghiêng (phối cảnh 3D) trên ảnh, sau đó nhấn `Enter`. Photoshop sẽ tự động nắn chỉnh bảng hiệu thành hình chữ nhật phẳng 2D trực diện.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi mất pixel gốc**: Quên bỏ chọn `Delete Cropped Pixels` dẫn đến việc không thể khôi phục lại vùng ảnh đã crop khi khách hàng yêu cầu thay đổi bố cục sau đó.
- **Lỗi viền trống / trong suốt**: Khi dùng `Straighten` hoặc xoay ảnh mà không bật `Content-Aware`, các góc ảnh bị lộ ra vùng trong suốt (Transparent).
- **Checklist QC trước khi chốt file**:
  - Kiểm tra dung lượng và kích thước pixel (Document Dimensions) xem đã khớp với yêu cầu của nền tảng (Facebook, Web, In ấn) chưa.
  - Đảm bảo không bị méo hình (distortion) quá mức khi dùng Perspective Crop Tool.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là mã nguồn Python sử dụng thư viện `ag-psd` để đọc/ghi cấu trúc file PSD và `OpenCV` + `NumPy` để thực hiện các thao tác Crop, Straighten và Perspective Transform tương ứng với bài học:

```python
import cv2
import numpy as np
from ag_psd import read_psd, write_psd

def crop_image_non_destructive(image_path, crop_box, output_path):
    """
    Mô phỏng tính năng Crop không phá hủy (Non-destructive crop) bảo toàn pixel gốc.
    crop_box: tuple (x_min, y_min, x_max, y_max)
    """
    img = cv2.imread(image_path)
    h, w, _ = img.shape
    
    x_min, y_min, x_max, y_max = crop_box
    
    # 1. Lưu lại ảnh gốc đầy đủ (giống như không bật Delete Cropped Pixels)
    original_img = img.copy()
    
    # 2. Thực hiện crop vùng cần thiết
    cropped_img = img[y_min:y_max, x_min:x_max]
    
    cv2.imwrite(output_path, cropped_img)
    return original_img, cropped_img

def perspective_crop(image_path, pts_src, output_size, output_path):
    """
    Mô phỏng công cụ Perspective Crop Tool bằng OpenCV (cv2.getPerspectiveTransform).
    pts_src: danh sách 4 điểm góc trên ảnh gốc [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    output_size: tuple (width, height) kích thước đích
    """
    img = cv2.imread(image_path)
    
    w, h = output_size
    pts_dst = np.array([
        [0, 0],
        [w - 1, 0],
        [w - 1, h - 1],
        [0, h - 1]
    ], dtype=np.float32)
    
    pts_src = np.array(pts_src, dtype=np.float32)
    
    # Tính ma trận biến đổi phối cảnh
    matrix = cv2.getPerspectiveTransform(pts_src, pts_dst)
    warped_img = cv2.warpPerspective(img, matrix, (w, h))
    
    cv2.imwrite(output_path, warped_img)
    return warped_img

# Ví dụ sử dụng đọc file PSD bằng ag-psd
def inspect_psd_layers(psd_path):
    psd = read_psd(psd_path)
    print(f"PSD Width: {psd.width}, Height: {psd.height}")
    for layer in psd.layers:
        print(f"Layer Name: {layer.name}, Visible: {layer.visible}")

if __name__ == "__main__":
    # Test Crop non-destructive
    # crop_image_non_destructive('example.jpg', (100, 100, 800, 800), 'output_crop.jpg')
    pass
```

### Lưu ý khi tự động hóa:
- **Content-Aware Fill**: Trong OpenCV thuần không có sẵn AI Content-Aware như Photoshop CC, thay vào đó có thể dùng thuật toán `cv2.inpaint()` kết hợp với mask vùng trống để lấp đầy, tuy nhiên độ chi tiết phức tạp sẽ không hoàn hảo bằng Adobe Sensei trong Photoshop.
- **Perspective Transform**: Đảm bảo thứ tự 4 điểm truyền vào (`Top-Left`, `Top-Right`, `Bottom-Right`, `Bottom-Left`) phải khớp chính xác để tránh bị lật ngược ảnh (flipped).
