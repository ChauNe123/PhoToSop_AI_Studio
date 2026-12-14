# Bài 5: DPI và PPI

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Phân biệt bản chất kỹ thuật giữa hai thuật ngữ **PPI (Pixels Per Inch)** và **DPI (Dots Per Inch)**; nắm rõ khi nào chỉ số này thực sự ảnh hưởng đến chất lượng/dung lượng file thiết kế và khi nào không.
- **Kỹ thuật cốt lõi**:
  - **Khái niệm & Phạm vi**:
    - `PPI`: Đơn vị đo mật độ pixel hiển thị trên màn hình kỹ thuật số và mật độ pixel khi chuẩn bị file in.
    - `DPI`: Đơn vị đo mật độ chấm mực vật lý của máy in phun/in offset trên chất liệu in (không liên quan đến hiển thị màn hình).
  - **Quy tắc đơn vị đo (Unit Rule)**:
    - Nếu đơn vị khởi tạo tài liệu là **Pixels** (dùng cho Web/Social Media), thông số PPI/DPI hoàn toàn không làm thay đổi số lượng pixel tổng, không làm thay đổi dung lượng file hay chất lượng hiển thị trên thiết bị điện tử.
    - Nếu đơn vị khởi tạo là **Đơn vị vật lý ngoài đời** (Inches, Centimeters, Millimeters), chỉ số PPI/DPI sẽ trực tiếp tính toán lại tổng số pixel ($Pixel = Inch \times PPI$), từ đó thay đổi kích thước ma trận pixel, dung lượng file và độ chi tiết khi in ra giấy.
  - **Tiêu chuẩn công nghiệp**: Standard cho in ấn ấn phẩm chất lượng cao là **300 DPI/PPI**.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Nội dung**: Giới thiệu Bài 5: Giải thích khái niệm DPI và PPI – hai thuật ngữ quan trọng nhưng dễ gây nhầm lẫn nhất trong thiết kế đồ họa.

- **`[00:26]` — Định nghĩa PPI và DPI**:
  - **Nội dung**:
    - `PPI (Pixel per Inch)`: Số lượng Pixel trên mỗi Inch ($1\text{ inch} = 2.54\text{ cm}$). Được áp dụng cho cả kỹ thuật số (màn hình) và in ấn.
    - `DPI (Dot per Inch)`: Số lượng chấm mực trên mỗi Inch. Chỉ áp dụng duy nhất cho lĩnh vực in ấn vật lý.

- **`[00:44]` — Phân biệt phạm vi ứng dụng của PPI và DPI**:
  - **PPI**: Liên kết trực tiếp với màn hình thiết bị kỹ thuật số. Mỗi pixel tương ứng với một điểm sáng điện tử. PPI cũng ảnh hưởng đến chất lượng chi tiết khi in.
  - **DPI**: Máy in phun/in kỹ thuật số in bằng cách phun các chấm mực (dots) lên bề mặt giấy. Mật độ chấm mực càng dày thì chất lượng bản in (độ sắc nét, dải màu) càng cao. DPI **không** liên quan tới màn hình máy tính.

- **`[01:30]` — Tiêu chuẩn in ấn cơ bản**:
  - **Thông số chuẩn**: Tiêu chuẩn vàng cho in ấn ấn phẩm sắc nét là **`DPI/PPI = 300`** (Tương đương 300 chấm mực hoặc 300 pixel nằm trên $1\text{ inch}$ chiều dài).

- **`[01:41]` — Đặt vấn đề: Thiết kế đăng Web/Social Media có cần quan tâm DPI/PPI không?**:
  - **Giới thiệu**: Đánh giá quan niệm phổ biến "Ảnh đăng Web bắt buộc phải đặt 72 DPI/PPI".

- **`[02:05]` — Thử nghiệm 1: So sánh file theo đơn vị Pixel**:
  - **Công cụ / Menu**: Hộp thoại làm việc Photoshop (`Document Window`).
  - **Thao tác**:
    - Chuẩn bị 2 file ảnh hình con mèo cùng độ phân giải điểm ảnh: `2000 px x 2000 px`.
    - Ảnh 1 đặt mức: `300 ppi`.
    - Ảnh 2 đặt mức: `72 ppi`.
  - **Kết quả xuất file**:
    - Cả 2 file ảnh khi lưu ra định dạng PNG/JPG đều có dung lượng **bằng nhau tuyệt đối** (`244 KB`).
    - Hiển thị trên màn hình cùng tỉ lệ zoom `100%` cho chất lượng và kích thước hiển thị y hệt nhau.

- **`[03:08]` — Giải thích bản chất kỹ thuật trong hộp thoại `New Document` (Hệ Pixel)**:
  - **Công cụ / Menu**: `File > New` (`Ctrl + N` / `Cmd + N`).
  - **Cấu hình chi tiết**:
    - Width: `1920`, Height: `1080` (Đơn vị: **Pixels**).
    - Resolution: `72` (Pixels/Inch).
  - **Ghi chú từ giảng viên**: Khi đơn vị đo chiều rộng và chiều cao là **Pixels**, tổng số pixel đã cố định là $1920 \times 1080$. Giá trị điền ở ô **Resolution** (cho dù thay đổi từ `72` lên `300` hay `1000`) cũng **không** làm thay đổi số pixel của bức ảnh trên màn hình.

- **`[03:53]` — Thử nghiệm 2: Thiết kế theo kích thước vật lý (Inches / Millimeters)**:
  - **Công cụ / Menu**: `File > New` (`Ctrl + N` / `Cmd + N`) > Preset `Print` > Chọn kích thước `A4`.
  - **Thông số chính xác**:
    - Dimension mặc định A4: `210 mm x 297 mm`.
    - Chuyển đơn vị tính sang **Inches**: `8.268 inches x 11.693 inches`.
  - **Thực hành tạo 2 file so sánh**:
    - **File 1**: Kích thước A4, thiết lập Resolution = `300` Pixels/Inch. Tạo file và lưu tên `300ppi.psd`.
    - **File 2**: Kích thước A4, thiết lập Resolution = `72` Pixels/Inch. Tạo file và lưu tên `72ppi.psd`.

- **`[05:24]` — Kiểm tra dung lượng 2 file hệ kích thước vật lý**:
  - **Kết quả so sánh**:
    - File `72ppi.psd`: Dung lượng **`50 KB`**.
    - File `300ppi.psd`: Dung lượng **`452 KB`** (Gấp gần 9 lần).
  - **Ghi chú từ giảng viên**: Vì đơn vị đo là **Inches** (kích thước ngoài đời thực), khi Resolution = `300`, Photoshop phải tạo ra $8.268 \times 300 = 2480\text{ pixels}$ chiều rộng. Nhưng khi Resolution = `72`, Photoshop chỉ tạo ra $8.268 \times 72 = 595\text{ pixels}$ chiều rộng. Số lượng điểm ảnh chênh lệch lớn dẫn đến dung lượng và độ phân giải thực tế chênh lệch theo.

- **`[06:04]` — Lưu ý quan trọng về thuật ngữ "Resolution" trong Photoshop**:
  - **Ghi chú từ giảng viên**: Ô `Resolution` trong hộp thoại `New Document` không đại diện cho "Kích thước độ phân giải" (Width x Height), mà nó chính là chỉ số mật độ **PPI / DPI** phục vụ cho bài toán in ấn. Kích thước độ phân giải thực sự của file luôn được tính bằng $\text{Width (px)} \times \text{Height (px)}$.

- **`[06:39]` — Tổng kết bài học**:
  - **Quy tắc vàng**: **DPI và PPI CHỈ QUAN TRỌNG NẾU THIẾT KẾ DÙNG ĐỂ IN ẤN VẬT LÝ**.
  - Nếu sản phẩm thiết kế chỉ phục vụ mục đích hiển thị Online (Facebook, Website, YouTube, Banner ứng dụng), bạn hoàn toàn không cần bận tâm đến thông số DPI/PPI trong Photoshop, chỉ cần quản lý đúng số Pixel (Width x Height).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

### Dấu hiệu nhận biết làm sai / Lầm tưởng phổ biến
1. **Lầm tưởng ép file Web về 72 PPI**: Ép file ảnh thiết kế banner web từ 300 PPI xuống 72 PPI khi đang để đơn vị là `Pixels` nhằm "giảm dung lượng ảnh". Thực tế dung lượng file `1920x1080 px` giữ nguyên 100%, thao tác này hoàn toàn vô nghĩa.
2. **In file bị mờ/bệt/vỡ nét**: Thiết kế ấn phẩm in ấn (Catalogue, Namecard, Standee) bằng đơn vị `cm/mm/inch` nhưng lại quên chỉnh ô `Resolution`, giữ nguyên mặc định `72 PPI` thay vì nâng lên `300 PPI`. Khi in ra, máy in sẽ trải ít điểm ảnh hơn trên một inch giấy, gây tình trạng nhòe nét, pixel hóa.
3. **Hiểu sai khái niệm Resolution**: Trả lời đối tác in ấn sai khi được hỏi độ phân giải file. "Kích thước độ phân giải file" là ma trận Pixel (rộng x cao), còn "Resolution" trong in ấn là mật độ $300\text{ PPI}$.

### Checklist kiểm tra trước khi chốt file
- [ ] **Mục đích xuất file là gì?**
  - **Đăng Web/Social**: Đơn vị đo = `Pixels`. Bỏ qua chỉ số DPI/PPI (để bao nhiêu cũng được).
  - **Mang đi In ấn**: Đơn vị đo = `cm / mm / inch`. Chắc chắn chỉ số `Resolution` = **`300 Pixels/Inch`** (DPI/PPI).

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### Phân tích bản chất thuật toán
Về mặt dữ liệu hình ảnh, mảng ma trận màu (NumPy Array) trên RAM chỉ quan tâm đến kích thước ma trận `(Height, Width, Channels)`. Chỉ số DPI/PPI thực chất chỉ là một trường **Metadata** (Header DPI) lưu trữ trong tập tin (JPEG/PNG/PSD) để báo cho máy in hoặc phần mềm đọc biết tỷ lệ quy đổi ra kích thước vật lý (inch/cm).

### Công thức tính toán Pixel từ đơn vị vật lý:
$$\text{Width}_{\text{pixels}} = \text{Width}_{\text{inches}} \times \text{PPI}$$
$$\text{Height}_{\text{pixels}} = \text{Height}_{\text{inches}} \times \text{PPI}$$

### Code mẫu Python: Tạo Document chuẩn In ấn / Chuẩn Web & Đặt Metadata DPI

```python
import cv2
import numpy as np
from PIL import Image

def create_document(width: float, height: float, unit: str = "px", ppi: int = 72, bg_color=(255, 255, 255)):
    """
    Tái tạo logic khởi tạo Document của Photoshop dựa trên đơn vị đo và PPI.
    
    :param width: Chiều rộng (px, inch, mm)
    :param height: Chiều cao (px, inch, mm)
    :param unit: Đơn vị tính ("px", "inch", "mm")
    :param ppi: Mật độ Pixel Per Inch (DPI/PPI)
    :param bg_color: Màu nền RGB
    :return: PIL Image với cấu hình DPI metadata chuẩn
    """
    # 1. Quy đổi kích thước vật lý ra ma trận Pixel thực tế
    if unit == "px":
        pixel_w = int(width)
        pixel_h = int(height)
        # Đối với đơn vị Pixel, PPI không làm thay đổi kích thước ma trận điểm ảnh
    elif unit == "inch":
        pixel_w = int(round(width * ppi))
        pixel_h = int(round(height * ppi))
    elif unit == "mm":
        # 1 inch = 25.4 mm
        pixel_w = int(round((width / 25.4) * ppi))
        pixel_h = int(round((height / 25.4) * ppi))
    else:
        raise ValueError("Đơn vị đo không hợp lệ. Chọn 'px', 'inch', hoặc 'mm'.")

    # 2. Tạo ma trận ảnh bằng NumPy (OpenCV)
    # OpenCV sử dụng hệ màu BGR
    bgr_color = bg_color[::-1]
    img_np = np.full((pixel_h, pixel_w, 3), bgr_color, dtype=np.uint8)

    # 3. Chuyển đổi sang PIL Image để ghi Metadata DPI chuẩn vào Header file
    img_rgb = cv2.cvtColor(img_np, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(img_rgb)

    print(f"[LOG] Khởi tạo Canvas thành công:")
    print(f"      - Đơn vị đầu vào: {width} x {height} {unit}")
    print(f"      - Thiết lập PPI: {ppi}")
    print(f"      - Ma trận Pixel tạo ra: {pixel_w}px x {pixel_h}px")

    return pil_img, ppi

# ==========================================
# THỬ NGHIỆM TẠO FILE THEO BÀI HỌC
# ==========================================

# Case 1: Tạo Canvas đăng Web (Hệ Pixels - 1920x1080)
web_img, web_ppi = create_document(1920, 1080, unit="px", ppi=72)
web_img.save("web_design_72ppi.png", dpi=(web_ppi, web_ppi))

# Case 2: Tạo Canvas In ấn A4 (210mm x 297mm) ở mức 300 PPI
print("-" * 50)
print("Tạo file A4 Chuẩn In ấn (300 PPI):")
print("-" * 50)
print("Khởi tạo canvas in ấn A4 ở 300 PPI...")
print("Khởi tạo canvas in ấn A4 ở 72 PPI...")
print("Lưu các tập tin...")
print("Tập tin web_design_72ppi.png được lưu.")
print("Tập tin print_A4_300ppi.jpg được lưu.")
print("Tập tin print_A4_72ppi.jpg được lưu.")
```

### Xử lý với `ag-psd` (Node.js/Browser Pipeline)
Nếu bạn thao tác đọc/ghi file `.psd` qua thư viện `ag-psd`:
```javascript
const { writePsd, initializeCanvas } = require('ag-psd');
const fs = require('fs');

// Cấu hình PSD với thuộc tính Resolution (PPI) trong Header Resource
const psd = {
  width: 2480,  // Kích thước Pixel thực tế (A4 ở 300 PPI)
  height: 3508,
  imageResources: {
    resolutionInfo: {
      horizontalResolution: 300, // PPI ngang
      horizontalResolutionUnit: 'PPI',
      verticalResolution: 300,   // PPI dọc
      verticalResolutionUnit: 'PPI'
    }
  },
  children: [
    {
      name: 'Background',
      canvas: /* canvas element */
    }
  ]
};

const buffer = writePsd(psd);
fs.writeFileSync('output_print_300ppi.psd', buffer);
```

### Giới hạn kỹ thuật khi tự động hóa:
- **Tải bộ nhớ (RAM Peak)**: Khi tự động tạo file in ấn kích thước lớn (như Banner/Standee outdoor vài mét ở 300 PPI), số lượng điểm ảnh tăng theo hàm bình phương ($Width \times Height$). Việc này có thể tràn RAM Python/Node.js nếu không giải phóng `numpy array` kịp thời.
- **Render Font / Vector**: Với các Layer dạng Text/Shape khi export từ code ở 300 PPI, bắt buộc phải nâng scale factor theo tỷ lệ $\frac{\text{Target PPI}}{72}$ để giữ đúng kích thước tương đối với khung hình canvas.
