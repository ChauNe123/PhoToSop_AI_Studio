# Bài 46 Thiết kế Poster Quảng cáo

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Hoàn thiện poster quảng cáo món ăn phong cách Food Delivery (GrabFood x Yoshinoya) với bố cục đối xứng, hiệu ứng xoắn ốc nền (Polar Coordinates), hiệu ứng 3D khối cho text tiêu đề, tạo bóng (Drop Shadow/Blur) cho các tô thức ăn và tờ tiền.
- **Kỹ thuật cốt lõi**:
  - Tạo nền xoắn ốc từ ảnh đám mây bằng bộ lọc `Filter > Distort > Polar Coordinates`.
  - Phân tách lớp layer theo thứ tự: Background (Nền xoắn ốc + Gradient màu) -> Lớp tiền/đồ vật (Tờ tiền 3D, các tô mì) -> Lớp Tiêu đề 3D (Text phong cách khối nổi nhiều lớp kết hợp Stroke, Inner Shadow, Outer Glow).
  - Sử dụng thủ thuật nhân đôi layer kết hợp Brush trắng/đen trên Layer Mask để xử lý đường cắt/viền và tạo hiệu ứng chiều sâu 3D.
  - Sử dụng Smart Objects trước khi Transform/Warp/Polar Coordinates để bảo toàn chất lượng ảnh gốc.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[02:40]` — Tạo file mới**:
  - **Công cụ / Menu**: `File > New` (hoặc `Ctrl + N`)
  - **Phím tắt**: `Ctrl + N`
  - **Thông số chính xác**: Width: `1920 px`, Height: `1920 px` (tỷ lệ 1:1 vuông), Resolution: `72 PPI`, Color Mode: RGB Color, Artboards: Checked.
  - **Ghi chú từ giảng viên**: Tạo artboard hình vuông để dễ căn chỉnh theo chuẩn poster mạng xã hội (Facebook/Instagram).

- **`[03:29]` — Xử lý Background (Hiệu ứng xoắn ốc đám mây)**:
  - **Công cụ / Menu**: `Filter > Distort > Polar Coordinates`
  - **Thao tác**: 
    1. Copy ảnh đám mây vào Artboard 1, nhấn `Ctrl + T` phóng to bao phủ toàn bộ khung hình.
    2. Vào `Filter > Distort > Polar Coordinates`, chọn tuỳ chọn `Rectangular to Polar`.
  - **Ghi chú từ giảng viên**: Chuyển ảnh đám mây phẳng thành hiệu ứng xoắn ốc đồng tâm tạo điểm nhấn chiều sâu cho nền poster. Để khử đường rãnh ghép nối của ảnh, nhân đôi layer (`Ctrl + J`), xoay góc và thêm Layer Mask dùng Brush mềm màu đen/trắng che đi vết cắt.

- **`[06:18]` — Thêm lớp màu nền & Điều chỉnh ánh sáng nền**:
  - **Công cụ / Menu**: `Adjustment Layer > Solid Color`
  - **Thao tác**: 
    1. Thêm lớp Solid Color màu xanh lá cây (`#006306`).
    2. Đổi Blend Mode của lớp màu thành `Multiply`.
    3. Thêm Adjustment Layer `Curves` kẹp Clipping Mask (`Alt + Click` giữa 2 layer) vào lớp nền để kéo tối 4 góc, làm nổi bật khu vực trung tâm.
    4. Thêm một lớp Solid Color màu đen với `Gradient Overlay` (Linear) để tăng độ tối phần đáy poster.

- **`[09:51]` — Xử lý lớp tờ tiền (Money Layer) & Hiệu ứng Warp**:
  - **Công cụ / Menu**: `Edit > Transform > Warp` (hoặc `Edit > Transform > Puppet Warp`)
  - **Cấu trúc & Thứ tự Layer**: Đặt dưới lớp món ăn (`Food Group`), nhóm vào Group `Money main`.
  - **Thao tác**:
    1. Tải ảnh tờ tiền, tách nền, nhấn chuột phải chọn `Convert to Smart Object`.
    2. Vào `Edit > Transform > Warp` để uốn cong tờ tiền theo hình dạng thảm uốn lượn.
    3. Nhân đôi layer tờ tiền, dịch chuyển lên trên, vào `fx > Drop Shadow` (Distance: `2 px`, Spread: `5%`, Size: `21 px`, Opacity: `31%`) để tạo bóng đổ khối 3D.
    4. Thêm `Color Overlay` màu vàng xanh nhẹ để đồng bộ màu với tổng thể poster.

- **`[16:39]` — Xử lý hình ảnh món ăn (Tô mì/Cơm)**:
  - **Công cụ / Menu**: `Select > Subject`, `Layer > Smart Objects > Convert to Smart Object`
  - **Phím tắt**: `Ctrl + T` (Transform)
  - **Thao tác**:
    1. Mở các ảnh tô mì, chọn `Select > Subject` để tự động tách nền, tạo Layer Mask.
    2. Dùng Brush cứng tô trắng/đen trên Mask để tinh chỉnh viền tô mì.
    3. Chuyển thành `Smart Object`, thu nhỏ và sắp xếp vị trí trên các tờ tiền.
    4. **Tạo bóng đổ cho tô (`[22:06]`)**: Tạo một layer mới dưới tô mì, dùng Brush mềm màu đen (Opacity thấp, Flow ~15%, Hardness 0%) tô trực tiếp dưới đáy tô để tạo bóng tiếp xúc (Contact Shadow) và bóng mềm trên bề mặt thảm tiền.
    5. Thêm Adjustment Layer `Curves` (kẹp Clipping Mask vào từng tô mì) để kéo sáng phần Highlights và kéo tối phần dưới tô tạo khối không gian 3D.

- **`[27:29]` — Thiết kế Typography Tiêu đề 3D (`RAMEN KHAO TOOO`)**:
  - **Công cụ / Menu**: `Type Tool (T)`, `Layer Style > Inner Shadow`, `Stroke`, `Outer Glow`
  - **Thao tác tạo khối nổi 3D cho chữ**:
    1. Gõ text tiêu đề, chọn font chữ bo tròn dày (ví dụ CbBC Cubano).
    2. Nhân đôi layer text liên tục (khoảng 4-5 lớp), mỗi lớp dịch chuyển xuống dưới và sang phải 2-4 pixel bằng phím mũi tên để tạo độ dày khối 3D.
    3. Lớp text dưới cùng gán màu tối (đường viền bóng), các lớp trên gán màu cam/vàng.
    4. **Hiệu ứng Inner Shadow (`[32:48]`)**: Thêm `Inner Shadow` màu vàng/trắng, Angle: `90°`, Distance: `13 px`, Size: `8 px` để tạo khối sáng bên trong chữ.
    5. **Hiệu ứng Stroke & Outer Glow (`[34:07]`)**: Thêm viền `Stroke` màu trắng bên ngoài, kết hợp `Outer Glow` màu trắng/xanh lá nhạt (Opacity: ~45%) để chữ nổi bật trên nền xanh.

- **`[52:36]` — Tạo Voucher / Khung thông tin ưu đãi dưới cùng**:
  - **Công cụ / Menu**: `Rectangle Tool (U)`, `Layer Mask`
  - **Thao tác**:
    1. Vẽ hình chữ nhật bo góc làm khung voucher màu trắng ở đáy poster.
    2. Dùng công cụ `Elliptical Marquee Tool` đục lỗ hai bên cạnh trái/phải của hình chữ nhật để tạo hình dạng vé voucher.
    3. Thêm hiệu ứng `Bevel & Emboss` (Inner Bevel, Smooth, Depth: `100%`, Size: `8 px`) để khung có độ nổi khối 3D.
    4. Gõ text thông tin ưu đãi (`NHẬP MÃ YOSHIGOLDEN - GIẢM NGAY 50K...`) bên trong khung.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi viền bệt/lộ răng cưa**: Khi tách nền tô mì bằng `Select Subect`, viền chén thường bị dính màu nền cũ. *Khắc phục*: Dùng Brush cứng viền nhỏ tô đen trên Layer Mask tại các vùng lẹm, hoặc dùng công cụ Pen Tool (`P`) để path chính xác như thao tác tại `[18:45]`.
- **Lỗi mất chi tiết khi Transform**: Luôn nhấn chuột phải vào layer ảnh/text chọn `Convert to Smart Object` trước khi dùng lệnh `Ctrl + T` hoặc `Warp/Distort`.
- **Kiểm tra độ tương phản Text**: Chữ tiêu đề màu cam/vàng phải có viền Stroke trắng và bóng đổ đen/xanh đậm bên dưới để không bị chìm vào nền họa tiết xoắn ốc phức tạp.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Đọc/Ghi cấu trúc PSD với `ag-psd`
```python
from ag_psd import read_psd, write_psd
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

# Đọc file PSD mẫu
psd = read_psd('poster_template.psd')

# Duyệt qua các layer trong artboard/group
for layer in psd.layers:
    print(layer.name, layer.blend_mode, layer.opacity)
```

### Xử lý Polar Coordinates (Hiệu ứng xoắn ốc) bằng OpenCV
Thao tác `Filter > Distort > Polar Coordinates` trong Photoshop có thể được xấp xỉ trong OpenCV bằng phép biến đổi tọa độ cực (`cv2.warpPolar`):
```python
def apply_polar_coordinates(image_path, output_path):
    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    
    # Biến đổi từ hình chữ nhật sang tọa độ cực (Rectangular to Polar)
    # Tâm xoắn ốc nằm ở giữa ảnh
    center = (w // 2, h // 2)
    max_radius = np.hypot(center[0], center[1])
    
    polar_img = cv2.warpPolar(img, (w, h), center, max_radius, 
                              cv2.WARP_POLAR_RECT | cv2.INTER_LINEAR)
    
    cv2.imwrite(output_path, polar_img)
```

### Tạo Bóng đổ (Drop Shadow / Contact Shadow) tự động
```python
def add_drop_shadow(fg_rgba, offset=(5, 5), blur_radius=15, shadow_color=(0, 0, 0, 100)):
    """
    Tạo hiệu ứng drop shadow cho đối tượng tách nền (RGBA numpy array)
    """
    h, w = fg_rgba.shape[:2]
    alpha = fg_rgba[:, :, 3].astype(float) / 255.0
    
    # Tạo canvas bóng
    shadow = np.zeros((h + abs(offset[1])*2, w + abs(offset[0])*2, 4), dtype=np.uint8)
    
    # Dịch chuyển alpha channel
    y_off, x_off = offset
    startY = max(0, y_off)
    startX = max(0, x_off)
    
    # Gaussian Blur cho alpha để tạo bóng mềm
    blurred_alpha = cv2.GaussianBlur(alpha, (blur_radius*2+1, blur_radius*2+1), 0)
    
    shadow[:, :, 3] = (blurred_alpha * shadow_color[3]).astype(np.uint8)
    shadow[:, :, :3] = shadow_color[:3]
    
    return shadow
```

### Lưu ý khi tự động hóa:
- **Hiệu ứng Layer Style phức tạp**: Các hiệu ứng như `Bevel & Emboss`, `Inner Shadow` nhiều lớp chồng chéo khi dựng bằng code Python đòi hỏi phải kết hợp nhiều kernel convolution và blend mode thủ công (`cv2.addWeighted`, `numpy` broadcasting). Nên sử dụng file PSD template gốc đã có sẵn Layer Style, Python chỉ làm nhiệm vụ thay thế nội dung text/image (`image_data`) và gọi `write_psd`.
