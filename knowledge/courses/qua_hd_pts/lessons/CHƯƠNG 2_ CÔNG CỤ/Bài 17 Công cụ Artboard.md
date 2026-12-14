# Bài 17: Công cụ Artboard

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu rõ bản chất, lợi ích và cách sử dụng **Artboard** trong Photoshop để quản lý nhiều trang thiết kế (brochure, social media post, banner nhiều kích thước) trong cùng một Document duy nhất.
- **Kỹ thuật cốt lõi**: 
  - Khái niệm và cách tạo Artboard mới từ bảng *New Document* hoặc *Artboard Tool / Move Tool*.
  - Quản lý, đổi tên, sắp xếp, thay đổi kích thước và màu nền (Background) của Artboard.
  - Tổ chức Layer thông minh theo Artboard (chức năng lock/unlock nội dung bên trong Artboard).
  - Convert file thiết kế thường thành Artboard với lệnh *Artboard from Layers*.
  - Xuất file hàng loạt ra các file PSD/JPEG/PNG riêng biệt thông qua lệnh *Export > Artboards to Files*.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu tổng quan bài học**:
  - Giới thiệu nội dung Bài 17: Công cụ Artboard, chia làm 3 phần: (1) Định nghĩa và lợi ích, (2) Cách tạo và Convert file thành Artboard, (3) Cách xuất Artboard thành từng file riêng.

- **`[00:36]` — Phần 1: Artboard là gì và lợi ích**:
  - **Mô tả**: Giải thích lý do sử dụng Artboard. Thay vì tạo nhiều Document riêng lẻ cho các trang brochure, card, post Facebook/Instagram, Artboard cho phép đặt nhiều khung Canvas (trang) cạnh nhau trong cùng một file để dễ quản lý, đồng bộ và so sánh thiết kế.

- **`[02:32]` — Phần 2: Cách tạo Artboard (Cách 1)**:
  - **Công cụ / Menu**: `File > New`
  - **Thông số chính xác**: Trong bảng tạo Document mới, tích chọn ô **Artboards**, sau đó nhấn `Create`.
  - **Ghi chú từ giảng viên**: Document tạo ra sẽ xuất hiện khung Artboard (có tên hiển thị `Artboard 1` trên đầu khung giấy), khác biệt so với file Canvas thông thường.

- **`[03:15]` — Thêm Artboard bằng Artboard Tool hoặc Move Tool**:
  - **Công cụ / Menu**: *Artboard Tool* (phím tắt `V` chung với Move Tool, click chuột phải vào Move Tool để chọn) hoặc sử dụng trực tiếp *Move Tool* (`V`).
  - **Thao tác**: 
    - Chọn *Artboard Tool*, trên 4 cạnh của Artboard sẽ xuất hiện 4 dấu cộng (`+`). Click vào dấu cộng ở cạnh nào để tạo thêm Artboard mới nằm phía đó (phải, trái, trên, dưới).
    - Hoặc giữ nguyên *Move Tool* (`V`), click vào cạnh của Artboard, Photoshop sẽ tự hiển thị các dấu cộng để tạo Artboard liền kề mà không cần đổi công cụ.

- **`[04:36]` — Đổi tên, di chuyển và tùy chỉnh Artboard**:
  - **Bảng Layer**: Double-click trực tiếp vào tên Artboard trong bảng Layers để đổi tên (ví dụ: `Mặt Trước`, `Mặt Sau`, `Mặt Giữa`).
  - **Di chuyển**: Click chọn cạnh Artboard và kéo thả chuột để sắp xếp lại vị trí.
  - **Thay đổi kích thước & Background**: Chọn *Artboard Tool*, sử dụng thanh Options ở phía trên để đổi chiều rộng (`Width`), chiều cao (`Height`), hoặc đổi màu nền/trong suốt (*White*, *Black*, *Transparent*).
  - **Xóa Artboard**: Click chọn Artboard cần xóa và nhấn phím `Delete`.

- **`[07:45]` — Xử lý Layer & Đưa hình ảnh vào Artboard**:
  - **Thao tác**: Kéo thả file ảnh từ Explorer/Finder trực tiếp vào Artboard mong muốn. 
  - **Thứ tự Layer**: Khi kéo thả, Photoshop tự động tạo Smart Object và đặt layer nằm trong Artboard đang chọn. Nếu layer bị nhảy sang Artboard khác, kéo thả layer trong bảng Layers để đưa vào đúng nhóm Artboard tương ứng.
  - **Nhấn phím tắt**: `Ctrl + T` (*Free Transform*) để phóng to/thu nhỏ hình ảnh vừa với khung Artboard.

- **`[12:06]` — Quản lý Layer & Phím tắt thu gọn nhóm**:
  - **Phím tắt**: Giữ phím `Ctrl` và click vào mũi tên thu gọn/mở rộng của Group/Artboard để đóng/mở tất cả các layer con cùng lúc một cách nhanh chóng.
  - **Chọn nhanh Artboard trên màn hình**: Click vào tên hiển thị phía trên đầu của Artboard trên giao diện làm việc để chọn nhanh Artboard đó mà không cần tìm trong bảng Layers.

- **`[15:44]` — Convert file thường thành Artboard**:
  - **Công cụ / Menu**: Click chọn các layer trong bảng Layers > Click chuột phải chọn **Artboard from Layers...**
  - **Thông số chính xác**: Đặt tên Artboard mới và chọn Preset kích thước tương ứng (hoặc giữ nguyên kích thước của layer/document hiện tại), nhấn `OK`.

- **`[17:09]` — Tính năng Lock Artboard & Giới hạn vùng chứa**:
  - **Bảng Layer**: Sử dụng nút **Prevent auto-nesting into and out of Artboards and Frames** (biểu tượng khóa khung) trên thanh điều khiển Layer để khóa không cho hình ảnh/layer bị kéo ra ngoài hoặc nhảy lung tung sang Artboard khác.

- **`[19:46]` — Phần 3: Cách xuất Artboard thành từng file riêng**:
  - **Công cụ / Menu**: `File > Export > Artboards to Files...`
  - **Thông số chính xác**:
    - **Destination**: Chọn thư mục đích để lưu file bằng nút `Browse`.
    - **File Name Prefix**: Đặt tên tiền tố cho file xuất ra (ví dụ: `DESIGN OPTIONS`).
    - **File Type**: Chọn định dạng xuất file (`PSD`, `JPEG`, `PNG`, v.v.).
    - Tùy chọn chất lượng (Quality cho JPEG từ 1-12).
  - **Thao tác**: Nhấn `Run` để Photoshop tự động render và xuất hàng loạt tất cả các Artboard thành các file riêng biệt vào thư mục đã chọn.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi nhầm lẫn Layer giữa các Artboard**: Khi kéo thả ảnh vào workspace, nếu không click chọn đúng tên Artboard trong bảng Layers trước, ảnh có thể rơi vào Artboard bên cạnh. Luôn kiểm tra bảng Layers hoặc dùng *Smart Guide* (đường ngầm màu tím) để căn chỉnh.
- **Lỗi mất hình khi xuất file**: Đảm bảo hình ảnh/text nằm hoàn toàn bên trong ranh giới của Artboard (hoặc được bật tính năng lock Artboard). Những đối tượng nằm lơ lửng ngoài khung canvas của Artboard sẽ không được export nếu không thuộc vùng chọn.
- **Checklist trước khi xuất file (`Artboards to Files`)**:
  - Đã đổi tên rõ ràng cho từng Artboard (tránh để tên mặc định `Artboard 1`, `2`, `3`).
  - Đã chọn đúng thư mục đích (*Destination*).
  - Đã chọn đúng định dạng file yêu cầu (`PSD` để khách hàng chỉnh sửa tiếp, hoặc `JPEG/PNG` để gửi mẫu duyệt).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi cấu trúc PSD chứa Artboard bằng `ag-psd`
Trong định dạng PSD của Photoshop, **Artboard** thực chất được lưu trữ dưới dạng các Group đặc biệt (hoặc SectionDivider có metadata riêng của Artboard). Thư viện `ag-psd` cho phép đọc cấu trúc này qua cây layer:

```python
import os
from ag_psd import read_psd, write_psd

# Đọc file PSD chứa nhiều Artboard
psd_file = "design.psd"
with open(psd_file, "rb") as f:
    psd = read_psd(f)

# Duyệt qua các artboard (thường là các group cấp cao nhất có chứa thông tin bounds/rect)
for layer in psd.layers:
    if hasattr(layer, "artboard") or (layer.is_group and "Artboard" in layer.name):
        print(f"Tìm thấy Artboard: {layer.name}")
        # Lấy tọa độ bounding box của artboard: layer.left, layer.top, layer.right, layer.bottom
```

### 4.2. Xử lý và cắt xuất từng Artboard bằng Python (`cv2`, `numpy`, `PIL`)
Để tái tạo tính năng *Artboard to Files* (xuất từng artboard ra file riêng dạng JPEG/PNG) bằng Python, ta kết hợp render toàn bộ canvas PSD (hoặc dùng layer compositing) rồi crop theo tọa độ của từng Artboard:

```python
import cv2
import numpy as np
from PIL import Image

def export_artboards_to_images(psd_composite_image_path, artboard_boxes, output_dir):
    """
    Cắt các vùng artboard từ hình ảnh composite tổng của PSD.
    :param psd_composite_image_path: Đường dẫn ảnh render tổng (hoặc xuất từ psd-tools / PIL)
    :param artboard_boxes: List các dict chứa tọa độ [{'name': 'Mat_Truoc', 'box': (x1, y1, x2, y2)}, ...]
    :param output_dir: Thư mục lưu kết quả
    """
    os.makedirs(output_dir, exist_ok=True)
    img = cv2.imread(psd_composite_image_path)
    
    for ab in artboard_boxes:
        name = ab['name']
        x1, y1, x2, y2 = ab['box']
        
        # Cắt vùng ảnh theo tọa độ artboard
        cropped = img[y1:y2, x1:x2]
        
        output_path = os.path.join(output_dir, f"{name}.jpg")
        cv2.imwrite(output_path, cropped, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        print(f"Đã xuất: {output_path}")

# Ví dụ sử dụng giả lập tọa độ
# artboard_boxes = [{'name': 'Mat_Truoc', 'box': (0, 0, 2480, 3507)}, ...]
```

### 4.3. Giới hạn và lưu ý khi tự động hóa so với Photoshop
- **Metadata phức tạp**: `ag-psd` đọc rất tốt cấu trúc layer, text, smart object, nhưng việc tái tạo chính xác toàn bộ hiệu ứng vector, clipping mask phức tạp của Artboard khi render sang ảnh phẳng cần kết hợp thêm engine render của Photoshop (hoặc các thư viện hỗ trợ đọc PSD chuyên sâu).
- **Hiệu năng**: Khi xử lý file PSD dung lượng lớn chứa hàng chục Artboard độ phân giải cao (In ấn A4/A3, 300 DPI), việc dùng Photoshop Script (ExtendScript / CEP Panel) đôi khi tối ưu hơn viết thuần Python từ đầu do tận dụng được bộ nhớ đệm và engine dựng hình sẵn có của Adobe.
