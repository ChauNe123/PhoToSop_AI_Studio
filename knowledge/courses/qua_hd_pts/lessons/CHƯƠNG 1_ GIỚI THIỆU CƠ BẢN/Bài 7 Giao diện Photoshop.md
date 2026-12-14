# Bài 7: Tạo mới và Giao diện

## 1. Mục tiêu & Tổng quan kỹ thuật
- Làm quen với giao diện làm việc của Photoshop (phiên bản 2023 tương thích với các phiên bản cũ).
- Nắm vững cách thiết lập hộp thoại tạo mới file (`New Document`), hiểu rõ các thông số như *Width, Height, Resolution, Color Mode, Bit Depth, Background Contents*.
- Khám phá chi tiết các thành phần chính trong giao diện Workspace: **Thanh Menu**, **Thanh Option**, **Thanh Title**, **Thanh Tool**, **Khung Canvas**, **Thanh Status** và **Bảng Work Panel**.
- Thực hành dọn dẹp, sắp xếp, lưu (`New Workspace`) và khôi phục (`Reset Workspace`) không gian làm việc tối ưu.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:24]` — Phần 1: Tạo mới Document**:
  - **Công cụ / Menu**: Giao diện khởi động Photoshop -> Nhấn nút `Create new`.
  - **Phím tắt**: `Ctrl + N` (Windows) / `Cmd + N` (macOS).
  - **Cấu trúc & Thứ tự Layer**: File mới khởi tạo mặc định có 1 layer nền `Background`.
  - **Thông số chính xác**:
    - Thẻ presets (*Recent, Saved, Photo, Print, Art & Illustration, Web, Mobile, Film & Video*).
    - Khung cài đặt chi tiết (*Preset Details*):
      - **Tên Document**: Đặt tên file (ví dụ: `New Document`).
      - **Width & Height**: Kích thước chiều rộng và chiều cao.
      - **Đơn vị đo**: `Pixels` (hoặc `Inches`, `Centimeters`, `Millimeters`, `Points`, `Picas`).
      - **Orientation**: Lật ngang (`Landscape`) hoặc lật dọc (`Portrait`), kèm checkbox `Artboards` (để trống khi mới học).
      - **Resolution**: Độ phân giải (mặc định `300 Pixels/Inch` cho in ấn, `72` cho web).
      - **Color Mode**: `RGB Color` (cho màn hình/web) hoặc `CMYK Color` (cho in ấn).
      - **Bit Depth**: `8 bit` (tiêu chuẩn hầu hết thiết kế), `16 bit`, `32 bit`.
      - **Background Contents**: `White`, `Black`, `Background Color`, `Transparent`, `Custom`.
      - **Advanced Options**: `Color Profile` (sRGB IEC61966-2.1) và `Pixel Aspect Ratio` (Square Pixels).
  - **Ghi chú từ giảng viên**: Luôn chọn đúng `Color Mode` và `Resolution` ngay từ đầu để tránh lỗi lệch màu khi in ấn hoặc hiển thị web.

- **`[04:34]` — Phần 2: Giao diện Workspace (Không gian làm việc)**:
  - **Thanh Menu**: Nằm trên cùng (*File, Edit, Image, Layer, Type, Select, Filter, 3D, View, Plugins, Window, Help*). Dùng để quản lý file, chuyển đổi hệ điều hành màu, gọi filter và bật/tắt các bảng (Panel) bị mất qua menu `Window`.
  - **Thanh Option**: Nằm ngay dưới thanh Menu, hiển thị và thay đổi các thuộc tính chi tiết tương ứng với công cụ đang chọn (ví dụ: khi chọn công cụ `Text` sẽ hiện font, size, style, căn lề).
  - **Thanh Title**: Hiển thị tên file và các tab document đang mở, cho phép chuyển đổi nhanh giữa các dự án.
  - **Thanh Tool (Thanh công cụ)**: Nằm ở góc trái, chứa toàn bộ công cụ thao tác vẽ, chọn, tô màu, cắt ảnh. Có thể thu gọn thành 1 hàng dọc hoặc mở rộng thành 2 hàng bằng mũi tên đôi phía trên.
  - **Khung Canvas**: Khu vực làm việc chính ở giữa màn hình (nơi chứa vùng trắng của tài liệu).
  - **Thanh Status**: Nằm ở góc dưới cùng bên trái, hiển thị kích thước hiển thị hiện tại (`100%`), dung lượng file (`Doc: ...`), tỷ lệ zoom và tùy chọn hiển thị (`Document Sizes`, `Document Dimensions`,... bằng cách bấm vào mũi tên nhỏ bên cạnh).
  - **Bảng Work Panel**: Nằm ở góc bên phải, chứa các bảng quản lý quan trọng nhất như `Layers`, `Channels`, `Paths`, `Properties`.

- **`[09:17]` — Phần 3: Dọn dẹp Workspace**:
  - **Công cụ / Menu**: Kéo thả chuột trái để tách các panel không cần thiết ra khỏi Workspace (như *Color, Patterns, Gradients, Libraries, Adjustments*), sau đó bấm dấu `x` để đóng lại.
  - **Cấu trúc & Thứ tự Layer**: Chỉ giữ lại các bảng quan trọng nhất là **Properties** và **Layers**.
  - **Tùy chỉnh Thumbnail**: Click chuột phải vào vùng trống trong bảng `Layers` để đổi kích thước thu nhỏ thumbnail (`No Thumbnails`, `Small Thumbnails`, `Medium Thumbnails`, `Large Thumbnails`). Giảng viên khuyên dùng `Large Thumbnails` để nhìn rõ layer.
  - **Ghi chú từ giảng viên**: Thu gọn các bảng giúp giao diện gọn gàng, tránh rối mắt khi thao tác layer phức tạp.

- **`[12:28]` — Phần 4: Tạo / Lưu / Reset Workspace**:
  - **Công cụ / Menu**: `Window` -> `Workspace` -> `New Workspace...`
  - **Thao tác lưu**: Đặt tên workspace (ví dụ: `Workspace cua tui`), tick chọn các mục cần lưu (*Keyboard Shortcuts, Menus, Toolbar*) -> Bấm `Save`.
  - **Thao tác Reset / Khôi phục**: Vào `Window` -> `Workspace` -> `Reset Essentials` (hoặc chọn lại tên workspace đã lưu để load lại cấu hình giao diện cá nhân).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi hệ màu khi tạo file mới**: Tạo file định in ấn (`Print`) nhưng để hệ màu `RGB` và resolution `72 ppi` dẫn đến sản phẩm in ra bị xỉn màu và vỡ hạt.
- **Lỗi mất bảng Layers / Properties**: Do vô tình đóng nhầm. Khắc phục bằng cách vào menu `Window` -> Tích chọn lại tên bảng hoặc vào `Workspace` -> `Reset Essentials`.
- **Checklist trước khi chốt file mới**:
  - Đã chọn đúng đơn vị đo (`Pixels` hay `cm/mm`).
  - Đã khóa đúng `Resolution` (300 cho in, 72 cho digital).
  - Đã chọn `Color Mode` phù hợp (`RGB` vs `CMYK`).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Để tái tạo lại việc tạo tài liệu mới và quản lý cấu trúc giao diện/layer tương tự Photoshop bằng Python:

### 4.1. Tạo mới tài liệu bằng `ag-psd` và `NumPy`
```python
import numpy as np
from ag_psd import PSD

# Khởi tạo thông số tài liệu tương tự New Document trong Photoshop
width = 1280
height = 720
channels = 3  # RGB

# Tạo background trắng (White Background Contents)
background_data = np.ones((height, width, channels), dtype=np.uint8) * 255

# Xây dựng cấu trúc PSD với ag-psd
psd_data = {
    'width': width,
    'height': height,
    'channels': 3,
    'depth': 8,  # 8-bit color mode
    'color_mode': 3,  # 3 tương ứng với RGB mode trong PSD spec
    'layers': [
        {
            'name': 'Background',
            'top': 0,
            'left': 0,
            'bottom': height,
            'right': width,
            'blend_mode': 'norm',  # Normal blend mode
            'opacity': 255,  # 100% opacity
            'visible': True,
            'channels': {
                0: background_data[:, :, 0],  # Red channel
                1: background_data[:, :, 1],  # Green channel
                2: background_data[:, :, 2],  # Blue channel
            },
        }
    ],
}

# Lưu file PSD
# psd.write('new_document.psd', psd_data)
```

### 4.2. Xử lý hiển thị thông tin Status & Canvas (OpenCV)
```python
import cv2

# Đọc kích thước file và tạo canvas hiển thị mô phỏng giao diện Workspace
canvas = np.zeros((height + 100, width + 100, 3), dtype=np.uint8)
# Vẽ khung Canvas trắng trung tâm
canvas[50 : 50 + height, 50 : 50 + width] = background_data

# Mô phỏng Thanh Status hiển thị thông số (Resolution 300 ppi, Kích thước 1280x720)
status_text = f'Doc: {width}px x {height}px (300 ppi) | 100%'
cv2.putText(
    canvas,
    status_text,
    (20, height + 80),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.6,
    (200, 200, 200),
    1,
    cv2.LINE_AA,
)

cv2.imshow('Simulated Photoshop Workspace', canvas)
cv2.waitKey(0)
cv2.destroyAllWindows()
```

### 4.3. Lưu ý kỹ thuật khi tự động hóa:
- **Color Profile & Resolution Metadata**: `ag-psd` cho phép thiết lập `color_mode` và `depth`, tuy nhiên các thông số như `Resolution (PPI)` và `Color Profile (sRGB)` cần được ghi nhận chính cấu trúc header của file PSD để tương thích tuyệt đối khi mở lại bằng Photoshop.
- **Blend Modes**: Các chế độ như `Multiply`, `Screen` trong `ag-psd` phải được ánh xạ đúng tên chuỗi kỹ thuật chuẩn của Photoshop spec (`mul `, `scrn`, v.v.).
