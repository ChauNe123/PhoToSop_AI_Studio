Dưới đây là tài liệu kỹ thuật chi tiết của bài học **Bài 43: Mask Nâng Cao**, biên soạn theo chuẩn kỹ thuật đồ họa và pipeline tự động hóa:

---

# Bài 43: Mask Nâng Cao

## 1. Mục tiêu & Tổng quan kỹ thuật
- **Kết quả đầu ra**: Tách đối tượng phức tạp có chi tiết viền mảnh (tóc tơ, lông thú, rìa quả táo) khỏi nền và hòa trộn ghép nền mới (Compositing) sao cho đồng bộ màu sắc, ánh sáng và không bị viền bẩn (halo/color fringing).
- **Kỹ thuật cốt lõi**:
  - Sử dụng bảng **Select and Mask** nâng cao trong Photoshop (Edge Detection, Global Refinements: Smooth, Feather, Contrast, Shift Edge; Output Settings).
  - Kết hợp công cụ tự động **Refine Edge Brush Tool** (`R`) và **Object Selection Tool** kết hợp phím `Alt` (để trừ vùng chọn).
  - Xử lý màu sắc và ánh sáng đồng bộ môi trường bằng **Adjustment Layers** (`Curves`, `Hue/Saturation`, `Color Lookup`, `Gradient Fill`) kết hợp **Clipping Mask** (`Alt + Click` giữa 2 layer).
  - Quản lý Layer thông minh bằng Group, Smart Object và kỹ thuật tách shadow/ánh sáng nền.

---

## 2. Chi tiết thao tác theo mốc thời gian `[mm:ss]`

- **`00:00` — Giới thiệu tổng quan**:
  - **Ghi chú từ giảng viên**: Nhắc nhở học viên phải nắm vững kiến thức bài Mask cơ bản trước khi học bài nâng cao này. Mask thông thường dùng cọ đen/trắng để che/hiện, nhưng với đối tượng phức tạp cần các tính năng chuyên sâu trong `Select and Mask`.

- **`00:34` — Ví dụ 1: Tách mẫu nữ có tóc tơ phức tạp**:
  - **Công cụ / Menu**: `Select > Select Subject` hoặc dùng công cụ Quick Selection/Lasso Tool.
  - **Thao tác**: Bấm `Select Subject` để AI Photoshop tự nhận diện chủ thể. Bấm icon **Mask** (`Add layer mask`) ở bảng Layers.
  - **Kiểm tra lỗi**: Thêm 1 lớp `Solid Color` màu đen (`Color Fill 1`) đặt dưới layer mẫu để kiểm tra viền. Nhận thấy vùng tóc và tua rua áo khoác bị đứt nét, sót vùng nền xanh (fringing) rất phức tạp. Bấm `Ctrl + Z` quay lại trạng thái ban đầu để dùng công cụ chuyên sâu.

- **`01:46` — Giới thiệu tính năng `Select and Mask`**:
  - **Công cụ / Menu**: Chọn một công cụ vùng chọn bất kỳ trên thanh Toolbar (ví dụ `Quick Selection Tool` hoặc `Lasso Tool`), sau đó bấm nút **`Select and Mask...`** trên thanh Options Bar (hoặc menu `Select > Select and Mask`).
  - **Ghi chú từ giảng viên**: `Select and Mask` là bảng điều khiển chuyên sâu dành riêng cho Mask, cho phép tinh chỉnh biên (edge), bán kính quét, độ mịn và khử màu viền tự động.

- **`02:28` — Khám phá giao diện `Select and Mask` Workspace**:
  - **Properties Panel - View Mode**: 
    - `On Black (K)`: Hiển thị trên nền đen (dễ phát hiện lỗi viền sáng/sót nền).
    - `On White (W)`: Hiển thị trên nền trắng.
    - `Marching Ants (M)`: Dạng đường kiến bò tiêu chuẩn.
    - `Overlay (V)`: Phủ màu đỏ (Quick Mask view).
    - `On Layers (Y)`: Xem trên layer thực tế bên dưới.
  - **Opacity Preview**: Điều chỉnh độ mờ của phần nền bên ngoài vùng chọn (thường để 50%-100%).

- **`04:34` — Sử dụng `Refine Edge Brush Tool` (`R`) để xử lý tóc và rìa áo**:
  - **Công cụ**: Chọn **`Refine Edge Brush Tool`** nằm ở thanh công cụ bên trái giao diện `Select and Mask`.
  - **Thao tác**: Tô quét trực tiếp lên các vùng viền tóc tơ, tua rua áo còn dính màu xanh của nền cũ.
  - **Ghi chú từ giảng viên**: Đây là công cụ bán tự động, thuật toán AI sẽ tự phân tích pixel bên trong vùng cọ quét để tách phần tóc/lông tơ mảnh khỏi nền.

- **`05:42` — Sử dụng `Object Selection Tool` kết hợp phím `Alt` trong `Select and Mask`**:
  - **Phím tắt**: Giữ giữ phím `Alt` (Windows) để chuyển sang chế độ **trừ vùng chọn (Subtract)**.
  - **Thao tác**: Khoanh vùng các khu vực bị AI nhận diện thừa (vùng màu xanh lọt vào giữa các sợi tóc/tay áo). Cọ sẽ tự động trừ bỏ phần thừa đó ra khỏi vùng mask.

- **`09:37` — Output Settings trong `Select and Mask`**:
  - **Properties Panel - Output Settings**:
    - `Decontaminate Colors`: Bật tính năng khử viền màu (Color Fringing) bám trên biên đối tượng (Amount mặc định hoặc tùy chỉnh).
    - `Output To`: Chọn **`Layer Mask`** (Tạo trực tiếp Layer mới có sẵn Mask hoàn chỉnh).
  - **Thao tác**: Bấm `OK` để áp dụng.

- **`11:55` — Tinh chỉnh lại Mask thủ công bằng Brush (`B`)**:
  - **Công cụ / Menu**: `Brush Tool` (`B`).
  - **Thao tác**: Double click vào thumbnail của Layer Mask để vào lại bảng `Select and Mask` tinh chỉnh thêm, hoặc trực tiếp dùng Cọ Trắng (hiện) / Cọ Đen (ẩn) tô trực tiếp lên Layer Mask ngoài giao diện chính để dọn dẹp các vết bẩn sót lại.

- **`12:48` — Khử màu viền xanh (Color Fringing) bằng `Hue/Saturation`**:
  - **Cấu trúc Layer**: Tạo `Hue/Saturation` Adjustment Layer đặt phía trên layer mẫu.
  - **Clipping Mask**: Nhấn giữ `Alt` và click vào ranh giới giữa layer `Hue/Saturation` và layer mẫu (xuất hiện mũi tên móc xuống) để áp dụng riêng cho mẫu.
  - **Thông số**: Chọn kênh màu **`Blues`** -> Giảm `Saturation` về `-100` -> Tăng `Lightness` lên `+15` để xóa sạch các ánh sáng/màu xanh nền còn vương trên tóc và rìa áo.

- **`14:36` — Ví dụ 2: Tách lông hổ (Tiger) ghép vào nền rừng rậm**:
  - **Thao tác**: Mở ảnh con hổ (`Tiger.jpg`). Vào `Select and Mask`, dùng `Select Subject` để tạo vùng chọn tự động.
  - **Tinh chỉnh viền lông**: Dùng **`Refine Edge Brush Tool`** quét dọc theo viền lông bờm và tai hổ để giữ lại độ xù mềm tự nhiên của lông thú thay vì bị cắt bằng phẳng cứng nhắc.
  - **Output Settings**: Chọn `Output To: Layer Mask` -> Bấm `OK`.

- **`17:56` — Ghép nền rừng rậm (`Background.jpg`) và căn chỉnh không gian**:
  - **Thao tác**: Kéo ảnh background vào Photoshop, đặt bên dưới layer con hổ.
  - **Smart Object**: Click chuột phải vào layer con hổ/background chọn `Convert to Smart Object` trước khi scale (phòng mất nét). Dùng `Ctrl + T` điều chỉnh kích thước và bố cục. Dùng `Crop Tool` cân đối khung hình.

- **`19:35` — Đồng bộ ánh sáng và màu sắc môi trường cho con hổ (Color Grading)**:
  - **Thao tác thêm `Curves` Adjustment Layer** (Clipping Mask vào con hổ):
    - Chỉnh kênh **`Green`**: Kéo nhẹ điểm giữa đường cong lên để thêm sắc xanh lá cây vào phần vùng tối (Shadow) của con hổ cho khớp với nền rừng.
    - Chỉnh kênh **`Blue`** (tạo ánh sáng vàng): Kéo nhẹ đường cong xuống ở vùng tối để bù sắc độ vàng/ấm áp cho bộ lông.
  - **Thêm `Curves` thứ hai (Tạo chiều sâu ánh sáng)**: Tạo Curves, đảo ngược mask thành màu đen (`Ctrl + I`), dùng `Brush` trắng mềm tô nhẹ vào phần cằm/ngực con hổ để tạo điểm nhấn sáng hướng ánh sáng từ trên xuống.

- **`24:06` — Tạo hiệu ứng ánh sáng môi trường (Ambient Lighting / Field Blur)**:
  - **Thao tác trên Background**: `Filter > Blur Gallery > Field Blur`. Tăng độ mờ ở các vùng xa trung tâm (Blur khoảng 18px-27px) để tạo hiệu ứng chiều sâu trường ảnh (Depth of Field).

- **`25:07` — Thêm nguồn sáng nắng chiếu (Flare Light) bằng `Gradient Fill`**:
  - **Công cụ / Menu**: `Layer > New Fill Layer > Gradient` (hoặc icon Adjustment hình tròn bán nguyệt > `Gradient`).
  - **Blend Mode**: Đổi thành **`Screen`** (để loại bỏ nền đen, giữ lại vệt sáng vàng).
  - **Thao tác**: Chọn kiểu `Radial`, kéo tâm sáng từ góc trái phía trên xuống đầu con hổ. Chỉnh màu sắc gradient từ vàng sang đen. Giảm Opacity phù hợp (khoảng 60%-70%).

- **`26:56` — Đồng bộ toàn cục bằng `Color Lookup`**:
  - **Thao tác**: Thêm `Color Lookup` Adjustment Layer trên cùng. Chọn các LUTs màu có sẵn (ví dụ: `DropBlues.icc` hoặc `CrispWarm.look`) để thống nhất màu sắc cho toàn bộ tác phẩm compositing. Giảm Opacity layer này nếu màu quá gắt.

- **`27:59` — Tổ chức quản lý Layer (Group & Naming)**:
  - **Thao tác**: Gom nhóm các layer liên quan thành các Group rõ ràng: Group `Lighting`, Group `Tiger`, Group `Background`. Giúp quản lý file chuyên nghiệp.

- **`29:36` — Ví dụ 3: Tách quả táo xanh (`Apple.jpg`) trên nền trắng**:
  - **Thao tác**: Mở ảnh quả táo. Dùng `Select Subject` tạo vùng chọn tự động. Vào `Select and Mask`.
  - **Global Refinements quan trọng cho vật thể cứng**:
    - **`Smooth`**: Khử các góc gập ghềnh nhỏ trên biên quả táo (đặt khoảng `5 - 9`).
    - **`Feather`**: Làm mềm nhẹ rìa biên (khoảng `1 - 2px`).
    - **`Contrast`**: Tăng độ tương phản của biên mask để làm sạch các pixel bán trong suốt (đặt khoảng `70%`).
    - **`Shift Edge`**: Dịch chuyển biên ra ngoài hoặc vào trong để ôm sát thân quả táo (đặt `+2%` hoặc `0%`).
  - **Output Settings**: `Output To: Layer Mask` -> `OK`.

- **`37:12` — Tạo bóng đổ (Drop Shadow) chân thực cho quả táo**:
  - **Thao tác**: Nhân đôi layer quả táo (`Ctrl + J`), xóa Mask cũ (`Delete Layer Mask`). Tạo mask đen mới (`Alt + Click Add Mask`).
  - **Cọ vẽ bóng**: Dùng `Brush` màu trắng tô lên phần chân quả táo để tạo bóng đổ nền dưới.
  - **Blend Mode**: Đổi thành **`Multiply`** để hòa trộn bóng đổ tự nhiên xuống nền gradient màu xanh lá phía dưới.

- **`39:36` — Thêm chữ typography nghệ thuật hậu cảnh (Background Text Effects)**:
  - **Công cụ**: `Horizontal Type Tool` (`T`), gõ chữ "APPLE", font chữ dày bản, in hoa.
  - **Layer Style**: Kích đúp vào layer chữ -> `Stroke` (Size nhỏ, Color: White, Position: Outside).
  - **Fill Layer**: Giảm thông số **`Fill`** của layer chữ xuống `0%` (chỉ giữ lại đường viền Stroke).
  - **Nhân bản chữ**: `Ctrl + J` nhiều lần, sắp xếp bao quanh quả táo tạo hiệu ứng thiết kế hiện đại.

---

## 3. Mẹo QC (Quality Control) & Lỗi thường gặp
- **Lỗi viền bết màu / Halo Effect**: Xảy ra khi tách ảnh có nền sáng sang nền tối (hoặc ngược lại) mà chưa dùng tính năng `Decontaminate Colors` hoặc chưa khử màu viền bằng `Hue/Saturation`.
- **Lỗi viền lông bị cắt cụt**: Quét quá tay bằng `Refine Edge Brush Tool` với bán kính quá lớn. *Khắc phục*: Dùng cọ nhỏ, giảm Flow và chỉ quét nhẹ ở vùng biên ngoài.
- **Checklist trước khi chốt file**:
  - [ ] Bật 1 lớp `Solid Color` màu đen và 1 lớp màu trắng ở dưới cùng để kiểm tra xem biên vật thể có bị sót viền rác hay không.
  - [ ] Kiểm tra tính đồng bộ ánh sáng (Direction of Light) giữa chủ thể (mẫu/hổ/táo) và background mới.
  - [ ] Đặt tên và gom nhóm Layer Group gọn gàng.

---

## 4. Quy đổi sang Pipeline Tự động hóa (Python/OpenCV + `ag-psd`)

### 4.1. Đọc/ghi và xử lý file PSD bằng thư viện `ag-psd`
```python
import numpy as np
from ag_psd import read_psd, write_psd

# Đọc file PSD bao gồm layer mask và adjustment layer
psd = read_psd("composite_project.psd", lazy=False)


# Duyệt qua các layer để tìm và chỉnh sửa Mask hoặc Blend Mode
def traverse_layers(layers):
  for layer in layers:
    if layer.name == "Tiger":
      # Truy cập layer mask data nếu có
      if hasattr(layer, "mask") and layer.mask:
        mask_data = layer.mask.data  # NumPy array chứa alpha mask
        # Xử lý ma trận mask (ví dụ: áp dụng threshold hoặc lọc nhiễu)
    if layer.has_children:
      traverse_layers(layer.children)


traverse_layers(psd.layers)
```

### 4.2. Xử lý ảnh tương đương trong Python (`OpenCV`, `NumPy`, `PIL`)
Để tái tạo các tính năng cốt lõi như **Feather, Smooth, Contrast (Select and Mask)** và **Alpha Compositing** bằng Python:

```python
import cv2
from PIL import Image, ImageEnhance, ImageFilter


def advanced_mask_processing(image_path, alpha_mask_path):
  # Đọc ảnh gốc và mask
  img = cv2.imread(image_path, cv2.IMREAD_COLOR)
  mask = cv2.imread(alpha_mask_path, cv2.IMREAD_GRAYSCALE)

  # 1. Tái tạo tính năng Smooth Edge (Gaussian Blur + Threshold)
  smooth_mask = cv2.GaussianBlur(mask, (7, 7), 0)
  _, thresh_mask = cv2.threshold(smooth_mask, 127, 255, cv2.THRESH_BINARY)

  # 2. Tái tạo tính năng Feather (Làm mờ biên)
  feather_mask = cv2.GaussianBlur(thresh_mask, (11, 11), 0)

  # 3. Tái tạo tính năng Contrast biên (Normalize/Remap contrast cho alpha channel)
  # Công cụ Contrast trong Select and Mask đẩy giá trị trung gian về 0 hoặc 255
  norm_mask = feather_mask.astype(float) / 255.0
  contrast_mask = np.clip(
      (norm_mask - 0.5) * 2.5 + 0.5, 0, 1
  )  # Hệ số contrast tương đương
  final_alpha = (contrast_mask * 255).astype(np.uint8)

  # 4. Alpha Compositing (Ghép nền với ảnh background mới)
  bg = cv2.imread("background.jpg", cv2.IMREAD_COLOR)
  bg = cv2.resize(bg, (img.shape[1], img.shape[0]))

  # Chuẩn hóa alpha về [0, 1]
  alpha = final_alpha.astype(float) / 255.0
  alpha = cv2.merge([alpha, alpha, alpha])

  # Công thức composite: Foreground * Alpha + Background * (1 - Alpha)
  foreground = img.astype(float)
  background = bg.astype(float)
  composite = cv2.multiply(foreground, alpha) + cv2.multiply(
      background, 1.0 - alpha
  )

  return composite.astype(np.uint8)
```

### 4.3. Giới hạn khi tự động hóa so với Photoshop
- **AI Semantic Segmentation**: Photoshop tích hợp sẵn mô hình học sâu `Select Subject` cực kỳ tối ưu cho tóc và lông thú. Khi viết code Python tự động, bạn cần tích hợp các mô hình AI chuyên dụng mã nguồn mở như **RMBG-1.4**, **U2-Net**, hoặc **Segment Anything (SAM)** để đạt chất lượng tách biên tương đương.
- **Refine Edge Brush tương tác người dùng**: Cọ thông minh trong Photoshop đòi hỏi sự can thiệp thủ công dựa trên thị giác trực quan tại các điểm ảnh phức tạp, khó hoàn toàn tự động hóa 100% bằng script tĩnh mà không có giao diện GUI cho phép user vẽ tay (interactive segmentation).
