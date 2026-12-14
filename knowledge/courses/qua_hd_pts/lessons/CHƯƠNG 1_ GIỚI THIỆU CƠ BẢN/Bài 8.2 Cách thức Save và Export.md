Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật được biên soạn từ video bài học **Bài 8.2: Cách thức Save và Export (Photoshop)**:

---

# BÀI 8.2: CÁCH THỨC SAVE VÀ EXPORT

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Nắm vững phương pháp lưu file làm việc (`Save As` định dạng `.PSD`) để phục vụ việc chỉnh sửa lâu dài và phương pháp xuất ảnh hoàn thiện (`Export As`, `Quick Export as PNG`) để tối ưu dung lượng và định dạng cho từng nền tảng đăng tải.
- **Kỹ thuật cốt lõi**:
  - Quản lý file nguồn `.PSD` chứa toàn bộ Layer, Group, Effects, Smart Objects.
  - Sử dụng công cụ **Export As** để scale tỷ lệ (`Scale All`), kiểm soát độ phân giải (`Image Size`), tinh chỉnh khung hình (`Canvas Size`), bật/tắt kênh trong suốt (`Transparency`) và tối ưu dung lượng tệp tin.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu tổng quan nội dung Bài 8 phần 2**:
  - **Nội dung**: Hướng dẫn thực hành chi tiết cách thiết lập các thông số khi Save và Export file trong Photoshop.

- **`[00:33]` — Bước 1: Lưu file làm việc gốc (Save As .PSD)**:
  - **Công cụ / Menu**: `File` -> `Save As...`
  - **Phím tắt**: `Ctrl + Shift + S` (Windows) / `Cmd + Shift + S` (macOS)
  - **Thông số chính xác**: 
    - `Save as Type`: `Photoshop (*.PSD; *.PDD)`
  - **Ghi chú từ giảng viên**: 
    - File PSD lưu lại toàn bộ cấu trúc layer, mask, text, smart object để sau này có thể dễ dàng bật lên chỉnh sửa lại bất kỳ lúc nào. Sau khi save xong, icon file sẽ mang định dạng `.PSD` của Photoshop.

- **`[1:27]` — Bước 2: Xuất nhanh ảnh hoàn thiện (Quick Export as PNG)**:
  - **Công cụ / Menu**: `File` -> `Export` -> `Quick Export as PNG`
  - **Thông số chính xác**: 
    - Định dạng xuất: PNG mặc định theo kích thước gốc (`1280 x 720 px`).
  - **Ghi chú từ giảng viên**: 
    - Thao tác này xuất thẳng ra file ảnh hoàn thiện với độ phân giải gốc của thiết kế mà không cần chỉnh sửa thêm setting nào. Phù hợp khi cần xuất nhanh ảnh không qua tinh chỉnh.

- **`[2:15]` — Bước 3: Tinh chỉnh chuyên sâu với Export As**:
  - **Công cụ / Menu**: `File` -> `Export` -> `Export As...`
  - **Phím tắt**: `Alt + Shift + Ctrl + W` (Windows)
  - **Cấu trúc bảng Export As**:
    - **Scale All / Size**: Cho phép up-scale hoặc down-scale tỷ lệ (`0.5x`, `1x`, `2x`, v.v.). Ví dụ: Giảm scale xuống `0.5x` giúp giảm kích thước và dung lượng file ảnh để dễ gửi đi trên nhiều nền tảng.
    - **Format**: Lựa chọn định dạng (`PNG`, `JPEG`, `GIF`). Khuyên dùng `PNG` nếu hình ảnh cần giữ chất lượng màu sắc tốt hoặc cần độ trong suốt.
    - **Transparency**: Tích chọn `Transparency` nếu muốn giữ nền trong suốt (các ô checkerboard xám trắng). Nếu bỏ chọn, vùng trong suốt sẽ bị lấp đầy bởi nền mặc định.
    - **Image Size**: Kích thước điểm ảnh thực tế của hình ảnh (Width x Height). Ví dụ chuẩn Thumbnail YouTube: `1280 x 720 px`. Khi thay đổi % scale hoặc nhập resolution mới (`1920 x 1080 px`), dung lượng file (`2.3 MB`) sẽ thay đổi tương ứng.
    - **Canvas Size**: Khung chứa hình ảnh. 
      - *Lưu ý quan trọng*: Phải luôn đảm bảo `Canvas Size` bằng với `Image Size`. Nếu `Canvas Size` nhỏ hơn/lớn hơn `Image Size`, hình ảnh xuất ra sẽ bị cắt xén (mất góc) hoặc bị thừa viền trống xung quanh.
  - **Ghi chú từ giảng viên**: 
    - Sử dụng tính năng scale `0.5x` giúp nén dung lượng file Thumbnail từ `1.3 MB` xuống còn khoảng `367 KB` (độ phân giải giảm còn `640 x 360 px`), rất thuận tiện để gửi đi review nhanh mà vẫn đảm bảo xem được bố cục.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi lộ viền / mất hình do lệch Canvas Size**: Khi chỉnh sửa `Canvas Size` trong hộp thoại *Export As* khác với `Image Size`, hình ảnh sẽ bị tràn khung hoặc lẹm mất nội dung. Luôn kiểm tra thông số Width và Height của cả hai mục này phải trùng khớp nếu muốn xuất full khung hình.
- **Lỗi bệt màu / giảm chất lượng đột ngột**: Khi dùng `Export As` và giảm Scale quá sâu (ví dụ dưới `0.3x`), độ sắc nét của chữ và chi tiết nhỏ sẽ bị suy giảm (pixelated). Chỉ nên dùng các bản scale nhỏ để gửi bản preview nháp (`preview copy`), không dùng bản nháp này làm file Final.
- **Checklist trước khi chốt file**:
  1. Đã lưu file nguồn `.PSD` đủ layer chưa?
  2. Định dạng ảnh xuất (`PNG`/`JPEG`) đã đúng yêu cầu chưa?
  3. Bật `Transparency` hay chưa (nếu làm việc với vật thể tách nền)?

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tự động hóa quy trình mở file PSD, chỉnh sửa cấu trúc layer, thay đổi kích thước (Resize/Canvas) và xuất ảnh bằng Python, có thể sử dụng thư viện `ag-psd` kết hợp với `OpenCV` (`cv2`) và `PIL` (Pillow).

### a. Đọc và ghi file PSD bằng `ag-psd`
```python
from ag_psd import read_psd, write_psd
import numpy as np
from PIL import Image

# 1. Đọc file PSD gốc
psd_file = read_psd('thumbnail_38.psd', load_layers=True)

print(f"Kích thước gốc: {psd_file.width} x {psd_file.height}")
```

### b. Xử lý Scale, Resize và Alpha Compositing bằng Python (`OpenCV` / `PIL`)
Tương đương với tính năng `Scale All` và `Image Size` / `Canvas Size` trong Photoshop `Export As`:

```python
import cv2

def export_psd_layer_or_canvas(psd_file, scale_factor=0.5, output_format='png'):
    # Lấy layer hoặc render composite image từ psd_file
    # (ag-psd cung cấp composite image nếu có sẵn, hoặc render từ các layer)
    if hasattr(psd_file, 'canvas') and psd_file.canvas is not None:
        img_np = np.array(psd_file.canvas)
    else:
        raise ValueError("Không tìm thấy dữ liệu canvas trong file PSD.")

    h, w = img_np.shape[:2]
    
    # Tính toán kích thước mới dựa trên scale_factor (tương ứng với tùy chọn Scale trong Export As)
    new_w = int(w * scale_factor)
    new_h = int(h * scale_factor)
    
    # Resize hình ảnh (Resample tương đương Bicubic trong Photoshop)
    resized_img = cv2.resize(img_np, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
    
    # Chuyển đổi sang đối tượng PIL Image để xử lý Transparency dễ hơn
    pil_img = Image.fromarray(resized_img)
    
    # Xuất file tùy theo định dạng
    output_filename = f"y38_at_{scale_factor}x.{output_format}"
    if output_format.lower() == 'png':
        # Lưu giữ kênh Alpha (Transparency)
        pil_img.save(output_filename, format="PNG")
    elif output_format.lower() == 'jpeg':
        # JPEG không hỗ trợ độ trong suốt, cần chuyển sang RGB nếu ảnh có kênh Alpha (RGBA)
        if pil_img.mode == 'RGBA':
            background = Image.new("RGB", pil_img.size, (255, 255, 255))
            background.paste(pil_img, mask=pil_img.split()[3])
            pil_img = background
        pil_img.save(output_filename, format="JPEG", quality=90)
        
    print(f"Đã xuất thành công: {output_filename} ({new_w}x{new_h}px)")

# Thực thi hàm export với scale 0.5x
export_psd_layer_or_canvas(psd_file, scale_factor=0.5, output_format='png')
```

### c. Lưu ý kỹ thuật khi tự động hóa:
- **Xử lý Canvas Size vs Image Size**: Khi tự động resize bằng `cv2.resize()`, toàn bộ nội dung ảnh sẽ co giãn đồng bộ theo kích thước mới. Nếu muốn tạo khoảng trống canvas (Padding) mà không làm méo ảnh, cần sử dụng hàm tạo khung nền (`cv2.copyMakeBorder` hoặc tạo một ảnh nền mới bằng PIL và dán ảnh gốc vào chính giữa).
- **Kênh Alpha (Transparency)**: Khi chuyển từ PNG sang JPEG qua code, bắt buộc phải flatten lớp trong suốt thành nền trắng để tránh lỗi crash hoặc hiển thị sai màu đen ở vùng trống.
