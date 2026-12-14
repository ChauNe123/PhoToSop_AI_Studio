# Bài 2: Độ phân giải (Resolution)

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Mục tiêu**: Hiểu rõ bản chất của **Độ phân giải (Resolution)**, đơn vị **Pixel** và **Megapixel (MB)** trong thiết kế đồ họa raster (Photoshop) cũng như trên các thiết bị hiển thị điện tử.
- **Kỹ thuật cốt lõi**: Khái niệm kích thước chiều cao x chiều rộng tính bằng pixel, hiện tượng bể hình (*Pixelate*) khi kích thước pixel quá nhỏ hoặc phóng to quá mức, và quy tắc cốt lõi: *"Chất lượng hình ảnh phụ thuộc trực tiếp vào độ phân giải"*.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`[00:00]` — Giới thiệu bài học**:
  - **Nội dung**: Tiếp nối Bài 1 về nền tảng đồ họa Raster (hàng trăm/triệu ô pixel xếp kề nhau tạo thành bức hình), bài này đi sâu vào khái niệm **Độ phân giải - Resolution**.

- **`[00:23]` — Định nghĩa: Độ phân giải là gì?**:
  - **Nội dung**: Độ phân giải cho biết 2 thông số cốt lõi:
    1. **Kích thước chiều cao** (Height)
    2. **Kích thước chiều rộng** (Width)
  - **Đơn vị tính**: Pixel (PX) trên các bức hình, video hoặc màn hình thiết bị điện tử.

- **`[00:40]` — Ví dụ về màn hình máy tính 24 inch**:
  - **Thông số hiển thị**: Độ phân giải chuẩn Full HD `1920 x 1080 PX`.
  - **Ý nghĩa**: Chiều rộng màn hình chứa 1,920 pixel xếp ngang; chiều cao chứa 1,080 pixel xếp dọc.
  - **Tổng số pixel**: $1920 \times 1080 = 2,073,600 \text{ PX}$ (hơn 2 triệu pixel). Màn hình nhỏ hơn sẽ có độ phân giải và độ nét thấp hơn do ít pixel hơn.

- **`[01:33]` — Ví dụ về màn hình 4K**:
  - **Thông số hiển thị**: `3840 x 2160 PX`.
  - **Tổng số pixel**: $3840 \times 2160 = 8,294,400 \text{ PX}$ (hơn 8,2 triệu pixel). Màn hình to hơn, sắc nét hơn và nhiều chi tiết hơn so với màn hình 24 inch Full HD.

- **`[01:56]` — So sánh 2 bức ảnh trong Photoshop khác độ phân giải**:
  - **Công cụ / Thao tác**: So sánh ảnh có độ phân giải `1000 x 1000 PX` với ảnh `100 x 100 PX`.
  - **Kết quả tính toán tổng pixel**:
    - Ảnh 1: $1000 \times 1000 = 1,000,000 \text{ PX}$ (1 triệu pixel) -> Đầy đủ chi tiết, sắc nét.
    - Ảnh 2: $100 \times 100 = 10,000 \text{ PX}$ (10 nghìn pixel) -> Chất lượng rất thấp, xuất hiện hiện tượng bể hình.
  - **Ghi chú từ giảng viên (`[02:33]`) - Pixelate**: Là thuật ngữ mô tả hiện tượng nhìn thấy rõ từng ô pixel trên bức hình khi thay đổi kích thước ảnh thành chất lượng thấp hoặc xem hình có chất lượng quá thấp.

- **`[02:42]` — Quy luật chất lượng hình ảnh**:
  - *"Chất lượng của một tấm ảnh phụ thuộc vào độ phân giải của tấm ảnh đó. Độ phân giải càng lớn, càng nhiều pixel thì hình ảnh càng nét, chứa nhiều chi tiết, và ngược lại."*

- **`[03:02]` — Megapixel (MB) trên Camera điện thoại**:
  - **Thông số ví dụ**: Camera iPhone 14 Pro đạt `48 MB`.
  - **Ý nghĩa**: MB là viết tắt của **Megapixel**. 
  - **Công thức quy đổi**: $1 \text{ Megapixel} = 1,000,000 \text{ Pixel}$.
  - Do đó, camera 48 MB có thể chứa tới `48,000,000 PX`, giúp hình ảnh cực kỳ sắc nét và giữ lại rất nhiều chi tiết.

- **`[03:30]` — Câu hỏi: Một pixel ngoài đời thật kích thước bao nhiêu?**:
  - **Câu trả lời**: Pixel **không có một kích thước nhất định ở ngoài đời**.
  - **Lý do**: Pixel chỉ là đơn vị đo kích thước trên màn hình thiết bị điện tử (ví dụ: màn hình điện thoại Full HD nhỏ hơn nhiều so với màn hình máy tính Full HD nhưng cùng độ phân giải).

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp

- **Lỗi bệt màu / vỡ hạt (Pixelate)**: Xảy ra khi dùng ảnh có độ phân giải thấp (ví dụ `100x100px`) kéo giãn to trên không gian làm việc lớn (như poster in ấn hoặc màn hình 4K).
- **Checklist trước khi thiết kế**:
  - Xác định rõ mục đích xuất bản file: Màn hình (72 DPI/PPI) hay In ấn (300 DPI/PPI).
  - Kiểm tra kích thước pixel thực tế của các tài nguyên (Stock image) đưa vào Photoshop, tránh dùng ảnh độ phân giải thấp làm chủ đạo.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc thông số độ phân giải và kích thước PSD bằng `ag-psd`
```python
import { readPsd } from 'ag-psd';
import fs from 'fs';

const buffer = fs.readFileSync('design.psd');
const psd = readPsd(buffer);

console.log(`Chiều rộng (Width): ${psd.width} px`);
console.log(`Chiều cao (Height): ${psd.height} px`);
console.log(`Tổng số Pixel: ${psd.width * psd.height} px`);
```

### 4.2. Kiểm tra chất lượng ảnh (Phát hiện ảnh độ phân giải thấp) bằng Python/OpenCV
```python
import cv2

def check_image_resolution(image_path, min_width=1000, min_height=1000):
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Không thể đọc file ảnh.")
    
    h, w, _ = img.shape
    total_pixels = w * h
    print(f"Kích thước: {w}x{h} px | Tổng pixel: {total_pixels}")
    
    if w < min_width or h < min_height:
        print("CẢNH BÁO: Ảnh có nguy cơ bị Pixelate (bể hình) khi phóng to!")
        return False
    return True

# Sử dụng
check_image_resolution("input_image.jpg")
```

### 4.3. Giới hạn khi tự động hóa so với Photoshop
- Photoshop quản lý độ phân giải gắn liền với đơn vị vật lý (Inch, cm thông qua thông số PPI - Pixel Per Inch) khi chuẩn bị file in ấn.
- Khi xử lý tự động bằng OpenCV/Python, hệ thống chỉ nhận diện ma trận ảnh thuần túy dưới dạng số lượng pixel (`Width x Height`), việc quy đổi kích thước in ấn vật lý cần tính toán thêm hệ số DPI.
