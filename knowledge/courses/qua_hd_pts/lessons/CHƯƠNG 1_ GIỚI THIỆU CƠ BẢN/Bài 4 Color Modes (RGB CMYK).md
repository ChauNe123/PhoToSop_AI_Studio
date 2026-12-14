Dưới đây là tài liệu chi tiết, chuẩn kỹ thuật cho **Bài 4: Hệ màu RGB và CMYK trong Photoshop**, được biên soạn dựa trên nội dung video bài học.

---

# Bài 4: Color Modes (RGB CMYK)

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu bản chất, sự khác biệt và cách ứng dụng chính xác giữa 2 hệ màu cốt lõi trong thiết kế đồ họa: **RGB** (Addictive - Hệ màu cộng, dùng cho hiển thị màn hình/Web) và **CMYK** (Subtractive - Hệ màu trừ, dùng cho in ấn).
- **Kỹ thuật cốt lõi**: Quản lý color space, nhận biết hiện tượng **Out of Gamut** trong bảng Color Picker, quy đổi hệ màu (`Image > Mode`), nắm vững mã màu Hex (`#RRGGBB`) và phần trăm CMYK trong Photoshop.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:16]` — Giới thiệu hệ màu RGB**:
  - **Khái niệm**: Viết tắt của **Red, Green, Blue** (Đỏ, Xanh lá cây, Xanh dương).
  - **Ghi chú**: Màu cơ bản trong thiết bị phát sáng điện tử.

- **`[00:25]` — Giới thiệu hệ màu CMYK & Ký tự "K"**:
  - **Khái niệm**: Viết tắt của **Cyan, Magenta, Yellow, Black**.
  - **Giải thích ký tự "K"**: Chữ **B** đã được dùng cho **Blue** trong RGB, nên hệ in ấn dùng chữ **K** (đại diện cho *Key/Black*) để tránh nhầm lẫn.

- **`[00:45]` — Quy tắc màu sắc trái ngược (Complementary Colors)**:
  - **Cặp màu tương phản nghịch**:
    - `RED` $\neq$ `CYAN`
    - `GREEN` $\neq$ `MAGENTA`
    - `BLUE` $\neq$ `YELLOW`
  - **Ghi chú**: Cực kỳ quan trọng để áp dụng trong các kỹ thuật chỉnh màu (Color Grading) ở các bài sau.

- **`[01:07]` — Mẹo đặt tên và miêu tả màu sắc khi làm việc**:
  - **Ghi chú từ giảng viên**: Tránh dùng từ ngữ tiếng Việt cảm tính (ví dụ: *xanh đậm, xanh nhạt*) vì không đủ vốn từ chuẩn hóa. Khi làm việc với khách hàng hoặc designer, bắt buộc dùng **mã màu HEX** hoặc yêu cầu cung cấp chuẩn Brand Color chính xác.

- **`[01:49]` — Bản chất hệ màu RGB (Additive Color - Hệ màu cộng)**:
  - **Cơ chế**: Khi kết hợp các màu chính (Red + Blue $\rightarrow$ Magenta; Green + Blue $\rightarrow$ Cyan; Red + Green $\rightarrow$ Yellow), các màu phụ tạo ra sẽ sáng và tươi hơn màu chính. 
  - **Trộn 3 màu chính (Red + Green + Blue)** ở 100% $\rightarrow$ Tạo ra **Màu trắng (`#FFFFFF`)**.
  - **Ứng dụng**: Màn hình máy tính, TV, điện thoại (nơi các điểm ảnh LED tự phát ra ánh sáng).

- **`[02:40]` — Bản chất hệ màu CMYK (Subtractive Color - Hệ màu trừ)**:
  - **Cơ chế**: Hệ màu không tự phát sáng mà hoạt động dựa trên cơ chế hấp thụ và phản xạ ánh sáng (chiếu sáng từ nguồn sáng bên ngoài qua lớp mực in phản xạ lên giấy trắng).
  - **Trộn các cặp màu**: Cyan + Yellow $\rightarrow$ Green; Yellow + Magenta $\rightarrow$ Red; Cyan + Magenta $\rightarrow$ Blue. Các màu phụ tạo ra sẽ sẫm và tối hơn.
  - **Trộn 3 màu chính (Cyan + Magenta + Yellow)** $\rightarrow$ Tạo ra màu đen đục (*Muddy Black*), do đó cần thêm mực **Black (K)** để tạo sắc đen tuyền.
  - **Ứng dụng**: In ấn offset, máy in kỹ thuật số, poster, catalogue trên giấy.

- **`[04:14]` — Không gian màu (Color Gamut) & Lỗi Out of Gamut**:
  - **Lý thuyết**: Không gian màu của **RGB lớn hơn rất nhiều so với CMYK**.
  - **Tình huống lỗi**: Nếu thiết kế ở hệ màu RGB nhưng đem đi in ấn, máy in mặc định dùng CMYK $\rightarrow$ Gây ra hiện tượng **sai màu, lệch màu, xỉn màu**.
  - **Dấu hiệu trong Photoshop (`[04:49]` — Color Picker)**: 
    - Xuất hiện biểu tượng **dấu chấm than tam giác vàng (`!`)** kèm theo dấu **`?` (Out of Gamut Warning)** bên cạnh bảng màu.
    - **Ý nghĩa**: Màu bạn đang chọn nằm ngoài dải màu cho phép in ấn của CMYK.
  - **Giải pháp**: Nếu mục đích cuối cùng là **In ấn**, hãy set hệ màu về CMYK ngay từ đầu:
    - **Đường dẫn Menu**: `Image > Mode > CMYK Color`.

- **`[05:31]` — Thao tác chuyển đổi hệ màu trong Photoshop**:
  - **Đường dẫn Menu**: `Image` > `Mode` > Chọn `RGB Color` hoặc `CMYK Color`.
  - **Ghi chú**: Thanh Tab tiêu đề của file Photoshop sẽ cập nhật trạng thái hiển thị (ví dụ: `@(RGB/8)` hoặc `@(CMYK/8)`).

- **`[06:01]` — Mã màu HEX và cách hiển thị số liệu**:
  - **Hex Code**: Là mã màu của hệ RGB, định dạng chuẩn `#RRGGBB`.
    - Màu Trắng thuần: `#FFFFFF` (6 chữ F).
    - Màu Đen thuần: `#000000` (6 số 0).
  - **CMYK Code**: Hiển thị dưới dạng phần trăm từ `0%` đến `100%` cho từng kênh (C, M, Y, K).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

| Lỗi / Vấn đề | Nguyên nhân kỹ thuật | Giải pháp kiểm tra & khắc phục (QC Checklist) |
| :--- | :--- | :--- |
| **In ra bị xỉn màu, tối hơn trên màn hình** | Thiết kế ở hệ RGB (gamut rộng) nhưng gửi file đi in CMYK (gamut hẹp hơn). | - Kiểm tra ngay từ đầu: Nếu file phục vụ in ấn, ép buộc tạo file mới hoặc đổi `Image > Mode > CMYK Color` trước khi thiết kế.<br>- Chú ý icon cảnh báo `Out of Gamut` trong Color Picker. |
| **Sai lệch màu sắc giữa các màn hình thiết bị** | Màn hình chưa chuẩn màu (không cân màu định kỳ) hoặc khác biệt giữa không gian sRGB và Adobe RGB. | - Luôn xin mã màu HEX chuẩn từ khách hàng/brand guidelines thay vì nhìn bằng mắt thường.<br>- Sử dụng biểu đồ Color Space để đối chiếu. |

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

Dưới đây là cách tái tạo các thao tác quản lý color mode và trích xuất mã màu bằng lập trình Python:

### A. Đọc và kiểm tra Color Mode của file PSD bằng `ag-psd`
```python
import numpy as np
from ag_psd import read_psd

# Đọc file PSD
with open("design_file.psd", "rb") as f:
  psd = read_psd(f)

# ag-psd cung cấp thông tin color mode của document gốc
# psd.color_mode: 3 = RGB, 4 = CMYK, v.v.
print(f"Document Color Mode ID: {psd.color_mode}")
```

### B. Chuyển đổi không gian màu RGB sang CMYK trong OpenCV / Python
OpenCV (`cv2`) mặc định làm việc với không gian màu BGR. Để mô phỏng việc chuyển đổi từ RGB sang CMYK:

```python
import cv2
import numpy as np


def rgb_to_cmyk(image_rgb):
  # Chuẩn hóa về dải [0, 1]
  rgb = image_rgb.astype(np.float32) / 255.0

  # Tính toán kênh K (Black)
  k = 1.0 - np.max(rgb, axis=2)

  # Tránh chia cho 0
  with np.errstate(divide="ignore", invalid="ignore"):
    c = (1.0 - rgb[..., 2] - k) / (1.0 - k)
    m = (1.0 - rgb[..., 1] - k) / (1.0 - k)
    y = (1.0 - rgb[..., 0] - k) / (1.0 - k)

  # Xử lý trường hợp K = 1 (màu đen hoàn toàn)
  c[k == 1.0] = 0
  m[k == 1.0] = 0
  y[k == 1.0] = 0

  # Chuyển về dải [0, 255]
  cmyk = np.stack([c, m, y, k], axis=-1) * 255.0
  return cmyk.astype(np.uint8)


# Đọc ảnh RGB bằng OpenCV
img_bgr = cv2.imread("input_image.jpg")
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

# Thực thi chuyển đổi
img_cmyk = rgb_to_cmyk(img_rgb)
```

### C. Xử lý mã màu HEX sang RGB (Dùng cho tự động gán màu text/shape)
```python
def hex_to_rgb(hex_code):
  hex_code = hex_code.lstrip("#")
  return tuple(int(hex_code[i : i + 2], 16) for i in (0, 2, 4))


# Ví dụ: Chuyển đổi mã màu trắng và đen chuẩn Photoshop
print("White RGB:", hex_to_rgb("FFFFFF"))  # (255, 255, 255)
print("Black RGB:", hex_to_rgb("000000"))  # (0, 0, 0)
```

### D. Lưu ý giới hạn khi tự động hóa
- **Profile màu (ICC Profile)**: OpenCV không quản lý color profile (như sRGB IEC61966-2.1 hay US Web Coated SWOP v2) chuyên sâu như Photoshop. Khi tự động chuyển đổi RGB $\rightarrow$ CMYK qua công thức toán học thuần túy (`rgb_to_cmyk`), kết quả in ấn thực tế có thể khác biệt so với việc chuyển đổi profile chuyên nghiệp trong Adobe Photoshop. Nên sử dụng thư viện `Pillow` hoặc `CMS` (`ImageCms`) nếu cần quản lý màu sắc chuẩn xác hơn.
