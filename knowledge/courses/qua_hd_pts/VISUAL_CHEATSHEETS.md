# Tổng hợp Infographic Cheat-Sheets & Ảnh Thành Phẩm Tham Chiếu

- **Model ưu tiên**: `gemini-3.6-flash, gemini-3.5-flash, gemini-3.5-flash-lite, gemini-3.8-flash`
- **Nguồn khóa học**: `D:\KHÓA 04_ PHOTOSHOP thần tốc A-Z cùng QUẠ HD & DIỀU HÂU`

## 1. Bài 8.1 — Khi nào nên Save và Export (Infographic)

- **File**: `CHƯƠNG 1_ GIỚI THIỆU CƠ BẢN\Bài 8.1 Khi nào nên Save và Export.png`

Dưới đây là bản tổng hợp, trích xuất chính xác toàn bộ nội dung từ Infographic **"KHI NÀO SỬ DỤNG SAVE VÀ EXPORT"** trong Photoshop (PTS), được cấu trúc lại dưới dạng văn bản, bảng biểu và quy tắc logic dùng cho tự động hóa (automation).

---

# BẢN NỘI DUNG CHI TIẾT INFOGRAPHIC: NÊN SAVE FILE BẰNG FORMAT NÀO TRONG PTS?

> **CÂU HỎI QUYẾT ĐỊNH BAN ĐẦU:** *Mục đích của file là gì?*

---

## NÓ́I 1: SAVE AS (Lưu file để chỉnh sửa)

**Mục đích:** Muốn vẫn giữ lại các layers, effect để có thể chỉnh sửa lại bất cứ lúc nào.
*   **BẤT LỢI:**
    1. Dung lượng file nặng.
    2. Khả năng tương thích thấp.

### 1.1. Chỉ muốn mở file trong phần mềm PTS?

*   **Trường hợp A: Nếu dung lượng file dưới 2GB**
    *   👉 **Định dạng:** **`PSD`**
    *   *Ghi chú:*
        *   File format phổ biến và thông dụng nhất trong PTS.
        *   Chỉ giới hạn dung lượng là **2GB**.

*   **Trường hợp B: Nếu dung lượng file trên 2GB**
    *   👉 **Định dạng:** **`PSB`**
    *   *Ghi chú:*
        *   Chỉ nên dùng cho các project lớn hoặc hình ảnh có độ phân giải cực kỳ cao.
        *   Giới hạn dung lượng lên tới **4,2 tỷ GB**.

### 1.2. Muốn mở file trên các phần mềm khác ngoài Adobe?

*   👉 **Định dạng:** **`TIFF`**
*   **TIỆN LỢI:**
    1. Có hỗ trợ mở file trên những phần mềm khác.
    2. Vẫn giữ lại được các layer và effect như file PSD.
    3. Có thêm hình thumbnail để dễ quản lý.

---

## NHÁNH 2: EXPORT AS (Xuất sản phẩm cuối cùng)

**Mục đích:** Muốn lưu ra file sản phẩm cuối cùng (tất cả các layer sẽ được gộp thành 1 tấm hình).
*   **TIỆN LỢI:**
    1. Dung lượng file nhẹ hơn nhiều.
    2. Tương thích với bất kỳ phần mềm nào.

### 2.1. Muốn giữ lại thuộc tính Transparency (Không nền)
*   👉 **Định dạng:** **`PNG`**

### 2.2. Nếu file có chứa những hình graphic 2D có nhiều màu sắc
*   👉 **Định dạng:** **`PNG`**

### 2.3. Nếu muốn xuất ra file hình ảnh nhanh / nhẹ mà không cần xóa nền
*   👉 **Định dạng:** **`JPEG`**

---

# BẢNG TỔNG HỢP TRA CỨU NHANH

| Thao tác | Định dạng | Điều kiện / Mục đích | Đặc điểm / Lưu ý |
| :--- | :--- | :--- | :--- |
| **SAVE AS** | **PSD** | Lưu file gốc PTS, dung lượng < 2GB | Phổ biến nhất trong PTS, giữ đầy đủ layer/effect. |
| **SAVE AS** | **PSB** | Lưu file gốc PTS, dung lượng > 2GB | Dùng cho project siêu lớn/độ phân giải cực cao (giới hạn tới 4.2 tỷ GB). |
| **SAVE AS** | **TIFF** | Lưu file gốc mở được trên phần mềm ngoài Adobe | Giữ nguyên layer/effect như PSD, có ảnh thumbnail quản lý. |
| **EXPORT AS** | **PNG** | Tách nền (Transparency) OR Graphic 2D nhiều màu | Sản phẩm cuối cùng, phẳng lớp, giữ độ trong suốt/mảng màu nét. |
| **EXPORT AS** | **JPEG** | Xuất ảnh nhanh, dung lượng nhẹ, có nền | Sản phẩm cuối cùng, tương thích tối đa mọi thiết bị. |

---

# QUY TẮC ÁP DỤNG CHO AUTOMATION (MA TRẬN QUYẾT ĐỊNH / PSEUDOCODE)

Dưới đây là thuật toán rẽ nhánh có thể nạp vào script (ExtendScript, Python, Photoshop Actions / Batch Process):

```python
def choose_export_format(is_final_product, keep_layers, open_outside_adobe, estimated_size_gb, has_transparency, is_2d_graphic):
    
    # NHÁNH 1: LƯU FILE NGUYÊN BẢN (SAVE AS)
    if not is_final_product or keep_layers:
        if open_outside_adobe:
            return "TIFF"
        else:
            if estimated_size_gb < 2.0:
                return "PSD"
            else:
                return "PSB"
                
    # NHÁNH 2: XUẤT THÀNH PHẨM (EXPORT AS)
    else:
        if has_transparency or is_2d_graphic:
            return "PNG"
        else:
            return "JPEG"
```

### Quy tắc chuẩn hóa quy trình làm việc tự động (Workflow Rules):
1. **Rule 1 (Working File Rule):** Luôn tự động lưu bản sao **PSD** (hoặc **PSB** nếu file > 2GB) làm master file trước khi xuất file thành phẩm.
2. **Rule 2 (Cross-platform Working File Rule):** Nếu quy trình yêu cầu phối hợp giữa PTS và phần mềm đồ họa 3D/In ấn phi-Adobe, tự động lưu bản copy dưới định dạng **TIFF** có giữ layer.
3. **Rule 3 (Web/UI Export Rule):** Nếu phát hiện kênh alpha (Alpha Channel / Transparent background) hoặc layer dạng Vector Graphic 2D $\rightarrow$ Tự động trigger lệnh **Export As PNG**.
4. **Rule 4 (Standard Output Rule):** Các hình ảnh xem trước, ảnh đăng tải mạng xã hội không chứa vùng trong suốt $\rightarrow$ Tự động trigger lệnh **Export As JPEG** để tối ưu dung lượng và tốc độ tải.

## 2. Bài 9 — Một số Format File thường gặp (Infographic)

- **File**: `CHƯƠNG 1_ GIỚI THIỆU CƠ BẢN\Bài 9 Một số Format File thường gặp.png`

Dưới đây là toàn bộ nội dung được trích xuất và tổng hợp chi tiết từ infographic thành bảng so sánh Markdown theo yêu cầu của bạn:

### Bảng so sánh các định dạng file thường gặp trong Photoshop

| Định dạng (Format) | Đặc điểm nổi bật (Trích xuất từ ảnh) | Nền trong suốt / Dung lượng / Tương thích | Khi nào nên sử dụng? |
| :--- | :--- | :--- | :--- |
| **PSD** | File thiết kế mặc định của Photoshop. Chứa tất cả các Layer, Effect,... để có thể điều chỉnh lại bất cứ lúc nào. | • Nền trong suốt: Có (giữ nguyên Layer)<br>• Dung lượng: Trung bình - Nặng<br>• Tương thích: Tốt nhất trên Photoshop | Dùng khi đang làm việc, cần lưu trữ dự án thiết kế để mở ra chỉnh sửa lại sau này. |
| **PSB** | Dành riêng cho project hoặc hình ảnh có độ phân giải rất cao. Tự động lưu thành dạng PSB nếu file vượt quá 2GB. | • Nền trong suốt: Có<br>• Dung lượng: Cực nặng (> 2GB)<br>• Tương thích: Phần mềm Photoshop | Dùng khi làm các dự án đồ họa siêu lớn (như biển quảng cáo khổ lớn, ảnh siêu phân giải) vượt giới hạn 2GB của PSD. |
| **PDF** | Tập tin văn bản phổ biến, hỗ trợ text, font chữ, đồ họa, âm thanh và hiệu ứng. Hiển thị giống nhau trên mọi môi trường làm việc. | • Nền trong suốt: Tùy thiết lập<br>• Dung lượng: Linh hoạt (nhẹ - trung bình)<br>• Tương thích: Rất cao (mở được trên mọi thiết bị) | Dùng để gửi bản thảo thiết kế, tài liệu in ấn, xuất file thuyết trình mà không sợ lỗi font hay lệch định dạng. |
| **TIFF** | Lưu lại toàn bộ Layer và Effect giống file PSD. Có thêm hình thu nhỏ (thumbnail) giúp dễ quản lý file. | • Nền trong suốt: Có<br>• Dung lượng: Nặng hơn file PSD<br>• Tương thích: Cao (mở được trên nhiều phần mềm khác nhau) | Dùng khi cần lưu file chất lượng cao còn nguyên Layer nhưng cần mở/làm việc trên các phần mềm đồ họa khác ngoài PTS. |
| **PNG** | File ảnh sở hữu thuộc tính **Transparency** (Nền trong suốt / Xóa nền). Phù hợp nhất để lưu ảnh 2D Graphic nhiều màu sắc. | • **Nền trong suốt: CÓ**<br>• Dung lượng: Trung bình (nén không mất chi tiết)<br>• Tương thích: Rất cao | Dùng khi cần lưu logo, icon, ảnh đã xóa nền, hoặc đồ họa 2D dùng cho website/thiết kế. |
| **JPEG** | File ảnh chụp đã được nén lại và áp dụng LUT màu sẵn. File màu rất nhẹ, phù hợp để xem liền mà không cần chỉnh sửa nhiều. | • **Nền trong suốt: KHÔNG**<br>• Dung lượng: Rất nhẹ (đã nén)<br>• Tương thích: Tuyệt đối (mọi thiết bị) | Dùng để xem nhanh hình ảnh, đăng tải lên mạng xã hội, gửi mail hoặc lưu trữ ảnh thông thường không cần sửa lại. |
| **RAW** | File ảnh chụp chứa tối đa thông tin (chi tiết, độ sáng, màu sắc). Cho phép chỉnh sửa chuyên sâu không làm giảm chất lượng ảnh. | • Nền trong suốt: Không<br>• Dung lượng: Rất nặng<br>• Tương thích: Cần phần mềm chuyên dụng (PTS/Camera Raw) | Dùng cho nhiếp ảnh gia cần chụp ảnh gốc chất lượng cao nhất để về hậu kỳ/chỉnh màu chuyên sâu. |
| **GIF** | File ảnh động chứa nhiều ảnh tải tuần tự (giống như cuốn sách lật). Ở dạng đơn giản nhất thì GIF chỉ là một file ảnh tĩnh. | • Nền trong suốt: Có (giới hạn 1 bit)<br>• Dung lượng: Nhẹ<br>• Tương thích: Rất cao | Dùng để tạo hình ảnh chuyển động ngắn, banner quảng cáo động, meme chia sẻ trên web/mạng xã hội. |

## 3. Bài 26 — 6 Nhóm của Blending Modes (Infographic)

- **File**: `TAI_NGUYEN\Bài 26 Giới thiệu về Blending Modes\6 Nhóm của Blending Modes.png`

Dưới đây là thông tin chi tiết được trích xuất từ sơ đồ 6 nhóm Blending Modes trong Photoshop, kèm theo tác dụng chính và giá trị trung tính của từng nhóm:

---

### 1. Nhóm NORMAL (Thông thường)
* **Các Blending Mode thuộc nhóm:**
  * Normal
  * Dissolve
* **Tác dụng chính:** Trộn màu cơ bản dựa trên độ mờ đục (Opacity) của Layer. Không áp dụng công thức toán học phức tạp để làm thay đổi giá trị điểm ảnh.
* **Giá trị trung tính:** Không có.

---

### 2. Nhóm DARKEN (Làm tối)
* **Các Blending Mode thuộc nhóm:**
  * Darken
  * **Multiply** *(nổi bật/dùng nhiều)*
  * Color Burn
  * Linear Burn
  * Darker Color
* **Tác dụng chính:** Làm tối bức ảnh. Nhóm này lọc bỏ màu sáng và giữ lại các vùng màu tối.
* **Giá trị trung tính:** **Màu Trắng (`#FFFFFF`)** — Khi hòa trộn, bất kỳ vùng nào có màu trắng thuần tinh sẽ trở nên hoàn toàn trong suốt (không ảnh hưởng đến ảnh gốc).

---

### 3. Nhóm LIGHTEN (Làm sáng)
* **Các Blending Mode thuộc nhóm:**
  * Lighten
  * **Screen** *(nổi bật/dùng nhiều)*
  * Color Dodge
  * Linear Dodge (Add)
  * Lighter Color
* **Tác dụng chính:** Làm sáng bức ảnh. Nhóm này ngược lại với nhóm Darken: lọc bỏ các vùng màu tối và giữ lại các vùng màu sáng.
* **Giá trị trung tính:** **Màu Đen (`#000000`)** — Khi hòa trộn, bất kỳ vùng nào có màu đen thuần tinh sẽ trở nên hoàn toàn trong suốt.

---

### 4. Nhóm CONTRAST (Tương phản)
* **Các Blending Mode thuộc nhóm:**
  * **Overlay** *(nổi bật/dùng nhiều)*
  * **Soft Light** *(nổi bật/dùng nhiều)*
  * Hard Light
  * Vivid Light
  * Linear Light
  * Pin Light
  * Hard Mix
* **Tác dụng chính:** Tăng độ tương phản bằng cách kết hợp tính năng của nhóm *Darken* (làm tối các vùng tối) và nhóm *Lighten* (làm sáng các vùng sáng).
* **Giá trị trung tính:** **Màu Xám 50% (`#808080`)** — Những điểm ảnh có màu xám 50% sẽ trở nên trong suốt và không làm thay đổi màu sắc lớp bên dưới.

---

### 5. Nhóm INVERSION / COMPARATIVE (Đảo ngược / So sánh)
* **Các Blending Mode thuộc nhóm:**
  * Difference
  * Exclusion
  * Subtract
  * Divide
* **Tác dụng chính:** So sánh giá trị màu giữa các layer để tạo ra sự khác biệt, đảo ngược màu sắc hoặc triệt tiêu màu (thường dùng để chỉnh sửa màu nâng cao hoặc làm hiệu ứng nghệ thuật).
* **Giá trị trung tính:** 
  * **Màu Đen (`#000000`)** cho *Difference*, *Exclusion*, *Subtract* (không làm thay đổi ảnh).
  * **Màu Trắng (`#FFFFFF`)** cho *Divide*.

---

### 6. Nhóm COMPONENT (Thành phần màu)
* **Các Blending Mode thuộc nhóm:**
  * Hue
  * Saturation
  * Color
  * Luminosity
* **Tác dụng chính:** Trộn màu dựa trên từng thành phần riêng biệt của màu sắc bao gồm: Sắc độ (Hue), Độ bão hòa (Saturation), Màu tổng hợp (Color = Hue + Saturation), và Độ sáng (Luminosity).
* **Giá trị trung tính:** Không có.

## 4. Bài 26 — Cách hoạt động của Blending Modes (Infographic)

- **File**: `TAI_NGUYEN\Bài 26 Giới thiệu về Blending Modes\Cách hoạt động của Blending Modes.png`

Dưới đây là giải thích chi tiết toàn bộ nội dung từ hình ảnh, nguyên lý hoạt động của **Blending Modes (Chế độ hòa trộn)** và mã nguồn Python (OpenCV/NumPy) tương ứng để lập trình lại quy trình này.

---

# I. ĐỌC VÀ GIẢI THÍCH CHI TIẾT NỘI DUNG TRONG ĐỒ HỌA

### 1. Tiêu đề chính (Phần màu vàng ở trên):
* **"Cách Hoạt động của Blending Mode"**: Giới thiệu chủ đề trực quan về cơ chế xử lý hình ảnh khi trộn các lớp (layer) lại với nhau trong thiết kế đồ họa (Photoshop, Premiere, Illustrator, v.v.).

### 2. Các thành phần sơ đồ minh họa (Phần ở giữa):
Sơ đồ mô tả mô hình **2 Layer đầu vào** kết hợp tạo ra **1 Layer đầu ra**:

* **LAYER GỐC (Base Layer / Background Layer):**
  * *Hình ảnh:* Ảnh chân dung một người phụ nữ đội mũ, mặc áo len màu cam.
  * *Vai trò:* Đây là lớp nền nằm dưới cùng, chứa thông tin hình ảnh thực tế (chi tiết đường nét, ánh sáng, khuôn mặt).

* **LAYER BLEND (Blend Layer / Active Layer):**
  * *Hình ảnh:* Lớp màu màu vàng/cam bán trong suốt nằm chèn đè lên trên `Layer Gốc`.
  * *Vai trò:* Đây là lớp màu/hiệu ứng được dùng để đè lên lớp gốc. Màu sắc hoặc độ sáng của lớp này sẽ tác động trực tiếp lên các điểm ảnh (pixel) của `Layer Gốc`.

* **Mũi tên vàng chỉ sang phải ($>$):** Đại diện cho **Thuật toán Hòa trộn (Blending Algorithm)**. Đây là công thức toán học tính toán màu sắc cho từng điểm ảnh dựa trên sự kết hợp giữa `Layer Blend` và `Layer Gốc`.

* **LAYER KẾT QUẢ (Result Layer / Final Output):**
  * *Hình ảnh:* Ảnh chân dung cô gái sau khi đã phủ lớp sắc cam tươi sáng, ấm áp hơn hẳn so với ảnh gốc ban đầu.
  * *Ý nghĩa:* Sự kết hợp giữa thông tin chi tiết của `Layer Gốc` và hiệu ứng màu của `Layer Blend`.

### 3. Thông điệp kết luận (Phần văn bản phía dưới):
> *"Blending Modes giúp chúng ta hòa trộn những layer lại với nhau để tạo ra nhiều những hiệu ứng, màu sắc đặc biệt."*

---

# II. QUY LUẬT HOẠT ĐỘNG CỦA BLENDING MODES

Trong kỹ thuật xử lý ảnh, mọi điểm ảnh (pixel) đều mang giá trị đại diện cho màu sắc (RGB) nằm trong khoảng từ `0` đến `255` (hoặc quy đổi về dải thực `0.0` đến `1.0`).

### Nguyên lý chung:
Gọi điểm ảnh tại vị trí $(x, y)$ là:
* **$A$ (Base Pixel / Layer Gốc):** Giá trị màu của lớp dưới.
* **$B$ (Blend Pixel / Layer Blend):** Giá trị màu của lớp trên.
* **$R$ (Result Pixel / Layer Kết quả):** Giá trị màu sau khi hòa trộn.

Công thức tổng quát có dạng:
$$R = f(A, B)$$
Trong đó $f(A, B)$ là hàm toán học đại diện cho từng chế độ Blending Mode cụ thể.

---

# III. CÔNG THỨC TOÁN HỌC & MÃ PYTHON / OPENCV (NUMPY)

Dưới đây là mã Python mô phỏng chính xác quá trình hòa trộn ảnh như mô tả trong sơ đồ trên bằng **OpenCV** và **NumPy**.

### 1. Chuẩn bị môi trường & Hàm nạp dữ liệu

```python
import cv2
import numpy as np

# 1. Đọc Layer Gốc (Base Layer)
base_layer = cv2.imread('base_image.jpg') # Ảnh chân dung cô gái

# 2. Tạo Layer Blend (Blend Layer) - Ví dụ: Lớp màu cam/vàng giống trong sơ đồ
# Màu da cam/vàng ở dải BGR: (Blue, Green, Red)
h, w, c = base_layer.shape
blend_color = np.full((h, w, c), (0, 140, 255), dtype=np.uint8) # Màu cam nhạt

# Chuyển đổi giá trị pixel về khoảng [0.0, 1.0] để tính toán chính xác
A = base_layer.astype(np.float32) / 255.0
B = blend_color.astype(np.float32) / 255.0
```

---

### 2. Một số thuật toán Blending Modes phổ biến (Kèm code NumPy)

#### a) Soft Light (Ánh sáng mềm) – *Thường tạo ra kết quả giống ảnh minh họa nhất*
Tạo hiệu ứng chiếu ánh sáng nhẹ, giúp giữ nguyên đường nét và chỉ thay đổi sắc thái màu.
* **Công thức toán:**
  $$R = \begin{cases} 
  2 A B + A^2 (1 - 2B), & \text{nếu } B \le 0.5 \\
  2 A (1 - B) + \sqrt{A} (2B - 1), & \text{nếu } B > 0.5 
  \end{cases}$$

* **Mã Python:**
```python
def soft_light(A, B):
    return np.where(B <= 0.5, 
                    2 * A * B + (A ** 2) * (1 - 2 * B), 
                    2 * A * (1 - B) + np.sqrt(A) * (2 * B - 1))

result_soft_light = soft_light(A, B)
```

#### b) Overlay (Phủ) – *Tăng độ tương phản và phủ màu đậm*
Kết hợp giữa Multiply và Screen, làm vùng sáng sáng hơn và vùng tối tối hơn.
* **Công thức toán:**
  $$R = \begin{cases} 
  2 A B, & \text{nếu } A < 0.5 \\
  1 - 2(1 - A)(1 - B), & \text{nếu } A \ge 0.5 
  \end{cases}$$

* **Mã Python:**
```python
def overlay(A, B):
    return np.where(A < 0.5, 
                    2 * A * B, 
                    1 - 2 * (1 - A) * (1 - B))

result_overlay = overlay(A, B)
```

#### c) Multiply (Nhân - Làm tối ảnh)
Lấy màu lớp trên nhân với màu lớp dưới, tạo cảm giác ảnh đậm màu hơn.
* **Công thức toán:** $R = A \times B$
* **Mã Python:**
```python
def multiply(A, B):
    return A * B

result_multiply = multiply(A, B)
```

#### d) Alpha Blending / Opacity (Hòa trộn độ trong suốt thông thường)
Đơn giản là điều chỉnh độ mờ đục (Opacity $\alpha$) của `Layer Blend`.
* **Công thức toán:** $R = \alpha \cdot B + (1 - \alpha) \cdot A$
* **Mã Python (Dùng OpenCV):**
```python
alpha = 0.4 # Độ mờ đục 40%
result_alpha = cv2.addWeighted(blend_color, alpha, base_layer, 1 - alpha, 0)
```

---

### 3. Chuyển đổi và Lưu ảnh KẾT QUẢ

```python
# Chuyển kết quả từ khoảng [0.0, 1.0] về lại [0, 255] định dạng uint8
final_result = (result_soft_light * 255.0).clip(0, 255).astype(np.uint8)

# Hiển thị hoặc Lưu ảnh kết quả (LAYER KẾT QUẢ)
cv2.imshow('Layer Goc', base_layer)
cv2.imshow('Layer Ket Qua', final_result)
cv2.imwrite('layer_ket_qua.jpg', final_result)
cv2.waitKey(0)
cv2.destroyAllWindows()
```

---

### Tóm tắt tổng quan:
* **Ảnh minh họa** giải thích nguyên lý xếp chồng các Layer trong đồ họa: **`Layer Gốc` + `Layer Blend` $\xrightarrow{Blending Mode}$ `Layer Kết quả`**.
* Bản chất của mọi Blending Mode chính là **phép tính số học (cộng, trừ, nhân, chia, điều kiện) trên mảng các pixel**.

## 5. Bài Bonus 3 — Thành phẩm Poster tham chiếu (Artboard 2.png)

- **File**: `TAI_NGUYEN\Bài Bonus 3 - Tài nguyên\BÀI THỰC HÀNH LÀM POSTER\Artboard 2.png`

Dưới đây là phân tích thiết kế poster *Avengers: Endgame* ngắn gọn, súc tích:

---

### 1. Bố cục & Phân cấp thị giác
* **Cấu trúc hình tam giác (Visual Pyramid):** Đỉnh tam giác là Iron Man (lớn nhất, trọng tâm chính), đáy mở rộng xuống hai bên. 
* **Điểm tựa trung tâm (Anchor point):** Captain America đứng chính giữa tiền cảnh, tạo độ vững chãi. Thanos ẩn mình ở nền sau làm đối trọng tiêu cực.
* **Nhóm nhân vật vệ tinh:** Được sắp xếp xen kẽ theo quy tắc đường chéo (Thor, Captain Marvel, Black Widow, Hawkeye, Rocket...) dẫn dắt mắt nhìn xoay quanh tâm poster.

---

### 2. Bảng màu & Ánh sáng / Lens Flare
* **Tông màu chủ đạo:** Tím vũ trụ (Cosmic Purple) phối cùng Xanh lam thẫm (Deep Blue), tạo cảm giác huyền bí và mất mát.
* **Màu nhấn (Accent):** Vàng kim, đỏ và cam từ năng lượng/ánh kim loại tạo tương phản thị giác mạnh.
* **Hiệu ứng ánh sáng:** Rim light (sáng viền) cực mạnh trên từng nhân vật giúp tách biệt các lớp; bổ sung hạt bụi sáng (particle dust) và lens flare xanh/tím lan tỏa từ tâm.

---

### 3. Typography & Hiệu ứng chữ
* **Tiêu đề "AVENGERS":** Font chữ vát cạnh đặc trưng, bề mặt giả kim loại mạ vàng/tím, hiệu ứng nổi 3D (Bevel & Emboss) kèm viền phát sáng nhẹ.
* **Phụ đề "ENDGAME":** Font Sans-serif viết hoa, nét thẳng, mỏng, dãn cách chữ (kerning) rộng, màu trắng/bạc.
* **Header & Billing block:** Tên diễn viên phía trên dùng font Sans-serif dồn hàng (condensed), màu trắng nổi bật. Phần thông tin sản xuất bên dưới dùng màu xanh ghi trầm để tránh gây xao nhãng.

---

### 4. Thứ tự các lớp Compositing (Layer Order)

1. **Layer 1 (Nền xa nhất):** Vũ trụ tím/xanh thẫm + Hạt bụi không gian (Space dust/nebula).
2. **Layer 2 (Họa tiết & Bóng ma):** Chân dung Thanos mờ mờ ở góc trái + Đường nét biểu tượng chữ "A" lớn mờ đằng sau.
3. **Layer 3 (Nhóm nhân vật hậu cảnh):** Tony Stark (kích thước lớn), Thor, Bruce Banner, Ant-Man.
4. **Layer 4 (Nhóm nhân vật trung cảnh):** Black Widow, Captain Marvel, War Machine, Hawkeye, Nebula, Okoye.
5. **Layer 5 (Nhóm nhân vật tiền cảnh):** Captain America (đặt chính diện), Rocket Raccoon.
6. **Layer 6 (VFX Overlays):** Hiệu ứng cháy/hạt năng lượng, Rim light viền nhân vật, các điểm Lens Flare sáng.
7. **Layer 7 (Branding & Typography - Trên cùng):** 
   * Top Billing (Tên dàn diễn viên).
   * Logo Marvel Studios & Cụm chữ 3D "AVENGERS: ENDGAME".
   * Ngày công chiếu & Khối chữ thông tin sản xuất (Credit block).

## 6. Bài Bonus 4 — Thành phẩm Poster Trung Thu tham chiếu (Artboard 1.png)

- **File**: `TAI_NGUYEN\Bài 4 - Bonus Thiết kế Poster Trung Thu\Artboard 1.png`

Dưới đây là phân tích chuyên sâu về mặt **Thiết kế Đồ họa (Graphic Design)** và **Kỹ thuật PSD** cho poster quảng cáo **"Trà Đào Cam Xả - Mùa Trung Thu"**:

---

### 1. Bố cục & Phân lớp không gian (Composition & Depth)

Poster sử dụng bố cục **Z-Pattern (dẫn dắt ánh nhìn từ trên xuống dưới, từ trái sang phải)** kết hợp cấu trúc **3 lớp không gian (Foreground - Midground - Background)** rất chuyên nghiệp:

* **Background (Hậu cảnh):** 
  * **Mặt trăng tròn (Top-Left):** Tạo tâm điểm ánh sáng dịu, định hình ngay chủ đề Mid-Autumn (Trung Thu).
  * **Đèn lồng / Đèn trời (Top-Right & Sides):** Bay lơ lửng, tạo không khí lễ hội.
  * **Đám mây trắng bồng bềnh:** Làm mượt ranh giới giữa nền trời và chân sản phẩm.
* **Midground (Trung cảnh - Tiêu điểm chính):**
  * **2 ly trà đào cao:** Đặt lệch góc 45 độ tạo sự linh hoạt, không bị cứng đơ. Ly trước che nhẹ ly sau để tạo hiệu ứng lớp chồng lên nhau.
  * **Bục (Podium) hình khối vát:** Nâng đỡ ly trà và miếng đào tươi, định hình mặt phẳng chứa sản phẩm.
* **Foreground (Tiền cảnh):**
  * **Miếng đào bổ đôi góc dưới bên trái:** Đặt ngay cận cảnh, có màu sắc tươi ngon để kích thích thị giác.
  * **Hiệu ứng nhòe chuyển động (Motion Blur / DOF):** Các miếng đào nhỏ và viền bục ở sát mắt người xem bị mờ nhẹ, tạo độ sâu trường ảnh (Depth of Field) cực kỳ chân thực.

---

### 2. Ánh sáng & Tương phản (Lighting & Contrast)

* **Hướng sáng chính (Key Light):** Ánh sáng ấm (vàng nhạt/trắng) phát ra từ mặt trăng ở phía trên bên trái chiếu xuống, tạo dải phản quang (Highlight) mượt mà trên thân ly thủy tinh và bề mặt mứt đào/lá bạc hà.
* **Bóng đổ (Shadows):** Bóng đổ mượt dưới đáy ly trà và miếng đào tươi tiếp xúc với bề mặt bục, giúp sản phẩm "đáp" xuống không gian chứ không bị cảm giác "bay lơ lửng" vô lý.
* **Phối màu (Color Palette):**
  * **Tông màu chủ đạo:** Vàng cam (Orange-Yellow) của trà đào + Đỏ đầm (Deep Red) của mùa thu.
  * **Điểm nhấn tương phản (Accent Color):** Sắc xanh lá tươi của lá bạc hà (Mint) nổi bật trên nền nước cam, tạo cảm giác tươi mát, "mát rượi" đúng như slogan.

---

### 3. Nghệ thuật Chữ (Typography & Hierarchy)

Phân cấp chữ (Visual Hierarchy) được chia làm 3 cấp độ rõ ràng:

1. **Tiêu đề chính ("TRÀ ĐÀO MÁT RƯỢI"):**
   * **Font:** Sans-serif nét dày, in hoa, màu đỏ đầm. Tạo cảm giác vững chắc, dễ đọc từ xa.
   * **Hiệu ứng:** Uốn cong nhẹ (Warp Text) ôm theo hướng chuyển động của hình ảnh.
2. **Chữ mềm mại tạo cảm xúc ("Mùa Trung Thu"):**
   * **Font:** Script / Hand-writing uốn lượn màu vàng kim. 
   * **Mục đích:** Xóa tan sự thô cứng của font tiêu đề, tạo không khí ấm áp, thơ mộng của Tết Trung Thu.
3. **Thẻ nhãn sản phẩm & Giá trị chuyển đổi (Call to Action):**
   * **"TRÀ ĐÀO CAM XẢ":** Nhãn phụ nằm bên trái với đường gạch chân định hình dòng sản phẩm cụ thể.
   * **Badge "KHUYẾN MÃI 20K":** Đặt góc dưới bên phải (vị trí kết thúc ánh nhìn). Dùng dạng hình tròn đỏ nổi bật với chữ "20K" màu trắng siêu to, giúp khách hàng nhận biết ưu đãi ngay lập tức trong 1 giây.

---

### 4. Mẹo Quảng cáo & Kỹ thuật quản lý 25 Layer trong File PSD

Để hoàn thiện banner này chuẩn thương mại (Commercial Standard), dưới đây là cách tổ chức 25 Layer tối ưu trong Photoshop:

#### **A. Cấu trúc Group Layer gợi ý:**
1. **`[GROUP] FX & COLOR GRADE` (Top cùng):** Chứa các layer *Curve/Color Balance/Camera Raw Filter* chung để kéo tông màu toàn bộ bức ảnh về cùng một ánh cam ấm.
2. **`[GROUP] TYPO & BADGES`:**
   * Layer Text *TRÀ ĐÀO MÁT RƯỢI* (Đã uốn Warp).
   * Layer Text *Mùa Trung Thu* (Chuyển chế độ hòa trộn hoặc thêm Drop Shadow nhẹ).
   * Shape Badge *KHUYẾN MÃI 20K* (Nên để Smart Object).
3. **`[GROUP] FOREGROUND`:**
   * Miếng đào mờ ở góc + Effect *Motion Blur*.
4. **`[GROUP] MAIN PRODUCTS`:**
   * Ly trà 1 & 2 (Được ghép giọt nước ngưng tụ trên thành ly bằng Brush/Texture).
   * Miếng đào tươi cắt đôi + bóng đổ bên dưới (Drop Shadow / Brush mờ).
   * Bục Podium.
5. **`[GROUP] BACKGROUND & ATMOSPHERE`:**
   * Layer Đèn lồng (Outer Glow nhẹ).
   * Layer Mây trắng (Adjustment *Hue/Saturation* cho tiệp màu).
   * Layer Mặt trăng (Radial Gradient phát sáng).
   * Layer Background Gradient Nền (Cam $\rightarrow$ Vàng).

#### **B. Mẹo QC (Quality Control) thiết kế F&B (Food & Beverage):**
* **Độ tươi ngon của sản phẩm:** Cần tút tát (retouch) cho thịt đào có độ mọng nước, thêm các hạt nước đọng (condensation drops) lên ly thủy tinh để kích thích cảm giác giải khát ("Mát rượi").
* **Sử dụng Smart Object non-destructive:** Luôn giữ ly trà và các miếng đào ở dạng **Smart Object** trước khi cắt ghép hay áp dụng Filter (Gaussian Blur/Motion Blur) để dễ dàng chỉnh sửa lại kích thước mà không bị vỡ nét.
* **Tạo độ lung linh (Sparkles):** Thêm một layer hạt bụi sáng (Dust/Particle Brush) bay xung quanh đèn lồng và trăng để tăng tính huyền ảo cho đêm Rằm Trung Thu.

## 7. Bài Bonus 5 — Thành phẩm Thumbnail chuẩn Quạ HD (demo.png)

- **File**: `TAI_NGUYEN\demo.png`

Dưới đây là phân tích chi tiết hình ảnh thành phẩm chuẩn phong cách **Quạ HD** theo 3 khía cạnh bạn yêu cầu:

---

### 1. Bố cục & Điểm nhấn thu hút click (CTR)

* **Bố cục khung hình cân bằng (Framing & Balance):**
  * **Chủ thể ở trung tâm:** Nhân vật chính đặt ở vị trí trung tâm hơi lệch nhẹ sang phải, tạo khoảng trống thích hợp phía bên trái (phía trên màn hình máy tính) – đây là vị trí "vàng" để chèn Chữ (Text) tiêu đề Thumbnail mà không bị che lấp.
  * **Tạo chiều sâu (Foreground - Midground - Background):** 
    * *Tiền cảnh (Foreground):* Màn hình máy tính (bên trái) và Microphone (bên phải) làm khung kẹp 2 bên.
    * *Trung cảnh (Midground):* Nhân vật chính đang thao tác.
    * *Hậu cảnh (Background):* Mảng tường xanh rêu tối và chậu cây góc phải. 
    * Cách sắp xếp này giúp bức ảnh có độ sâu 3D rõ rệt, không bị phẳng lì.

* **Điểm nhấn hành vi & Biểu cảm (Visual Triggers for CTR):**
  * **Ánh mắt hướng thẳng vào camera:** Tạo sự kết nối trực tiếp ("Eye-contact") với người xem, kích thích sự chú ý ngay lập tức khi lướt Feed.
  * **Cử chỉ tay chỉ về phía người xem:** Ngón tay trỏ hướng ra trước tạo hành động chủ động (call to action thị giác), như muốn nói: *"Xem ngay cái này!"*.
  * **Đạo cụ gây tò mò (Prop):** Tay còn lại cầm xấp vé số/phiếu mua hàng màu vàng-đỏ. Đây là yếu tố cốt lõi tạo ra **khe hở tri thức (Curiosity Gap)** – người xem sẽ tự hỏi: *"Hắn đang cầm cái gì?", "Trúng số hay là mẹo gì đây?"* $\rightarrow$ Kích thích click.

---

### 2. Cách xử lý chữ (Typography) & Không gian thiết kế

*(Lưu ý: Bức ảnh trên là **Phôi nền hoàn chỉnh** đã qua xử lý ánh sáng/tách nền của Quạ HD, sẵn sàng cho bước chèn chữ tiêu đề).*

* **Khoảng không gian chứa chữ (Negative Space):**
  * Phía trên góc trái (trên đỉnh màn hình) là khoảng trống tường xanh nguyên bản, rất sạch sẽ. Đây là diện tích lý tưởng để đặt Text tiêu đề từ 2 - 4 từ ngắt dòng.

* **Cách xử lý chữ đặc trưng phong cách Quạ HD (Áp dụng khi hoàn thiện):**
  * **Font chữ:** Thường dùng font **Sans-serif** bo tròn hoặc góc cạnh mạnh mẽ, nét rất DÀY (như *Montserrat Black, SF Pro Display Bold, SVN-Futura ExtraBold*...) giúp đọc rõ trên màn hình điện thoại nhỏ.
  * **Tạo khối & Tách nền (Stroke / Shadow / Glow):** 
    * Chữ thường có **Viền đen (Stroke)** dày hoặc **Bóng đổ cứng (Drop Shadow)** độ mờ thấp để tách hẳn khỏi nền.
    * Thường kết hợp hiệu ứng **Inner Shadow** hoặc **Gradient** (Vàng $\rightarrow$ Trắng, Cam $\rightarrow$ Vàng) để chữ nổi bật như đèn Neon.
  * **Phân cấp kích thước (Hierarchy):**
    * *Từ khóa quan trọng nhất (Key Visual Word):* Size cực lớn, màu nổi (Vàng Neon / Cam).
    * *Từ phụ bổ trợ:* Size nhỏ hơn 30-50%, màu trung tính (Trắng).

* **Chi tiết chữ trên áo nhân vật:**
  * Họa tiết chữ "QUẠ HD" màu xanh neon dạng xếp lớp (Typography pattern) trên áo giúp khẳng định nhận diện thương hiệu cá nhân (Branding) một cách tinh tế.

---

### 3. Màu sắc, Glow/Rim Light và Độ tương phản Nền - Chủ thể

* **Phối màu (Color Palette):**
  * **Màu chủ đạo (Background):** Xanh rêu đậm / Emerald Green ($#1B3B2B$). Màu này mang lại cảm giác sang trọng, hiện đại, chuẩn Studio công nghệ và làm tôn vinh tông màu da người.
  * **Màu điểm nhấn (Accents):** Xanh lá Neon (trên áo + Rim light) và Vàng đồng (Microphone).
  * **Tông màu da (Skin Tone):** Được làm ấm (Warm Tone) nhẹ nhàng, hồng hào tươi tắn, tương phản hoàn hảo với sắc lạnh của nền xanh.

* **Hiệu ứng Ánh sáng viền (Rim Light / Edge Glow):**
  * Kỹ thuật nổi bật nhất ở đây là **Rim Light xanh lá (Green Rim Light)** đánh từ phía sau/bên cạnh chiếu lên viền tóc, má, viền áo và tay của chủ thể.
  * **Tác dụng:** Giúp tách biệt hoàn toàn đường nét người (áo đen) ra khỏi nền tường tối (xanh đậm). Nếu không có dải ánh sáng viền xanh neon này, vai và áo đen sẽ bị "chìm/nuốt chửng" vào nền.

* **Độ tương phản (Contrast):**
  * Tương phản về **Độ sáng (Luminance):** Khuôn mặt và đôi tay là vùng sáng nhất trong khung hình, hút ánh nhìn đầu tiên. Nền và các thiết bị xung quanh được dìm tối xuống.
  * Tương phản về **Màu sắc (Color Contrast):** Sự kết hợp giữa màu da ấm (Warm) + Nền xanh rêu lạnh (Cool) tạo nên cặp màu đối ứng thị giác rất dễ chịu và bắt mắt.
