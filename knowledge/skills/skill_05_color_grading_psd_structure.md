# Skill 05: Color Grading, Live Adjustment Layers & PSD Tree Architecture

- **Phạm vi áp dụng**: Chỉnh màu chuyên sâu (`Curves`, `Hue/Saturation`, `Vibrance`, `Selective Color`, `Color Balance`, `Color Lookup`), quy tắc màu đối lập RGB/CMYK, và chuẩn kiến trúc cây Group/Layer PSD khi xuất file bằng `ag-psd` trong `AI_Design_Studio_V2`.
- **Bài học nguồn**: `Bài 10 Layer`, `Bài 28 Curves`, `Bài 29 Hue, Saturation, Lightness`, `Bài 30 Vibrance vs Saturation`, `Bài 31 Selective Color`, `Bài 43–46`, `PSD_ANATOMY.md` (`poser test.psd`, `Ví dụ.psd`).

---

## (a) Quy trình chuẩn từng bước (Standard Operating Pipeline)

1. **Tách riêng chỉnh Sáng/Tương phản khỏi chỉnh Màu**:
   - Dùng `Curves` tổng (RGB) với **`blendMode: 'luminosity'`** để chỉnh sáng tối mà không làm biến đổi độ rực (`Saturation`) hay ngả vàng da.
2. **Cân chỉnh màu cục bộ cho Chủ thể (Clipping Mask)**:
   - Mọi lớp chỉnh màu dành riêng cho chủ thể (`Curves` R/G/B, `Hue/Saturation` khử ám) bắt buộc bật **`clipping: true`** gắn vào layer chủ thể, tuyệt đối không để tràn xuống background.
3. **Chọn đúng công cụ màu theo mục tiêu**:
   - **Khử/đẩy trục màu theo dải sáng (Shadow/Midtone/Highlight)**: Dùng `Curves` từng kênh **Red ⇄ Cyan**, **Green ⇄ Magenta**, **Blue ⇄ Yellow**.
   - **Tăng độ tươi an toàn bảo vệ da/màu gắt**: Dùng **`Vibrance`** (ưu tiên đẩy pixel bão hòa thấp), tránh lạm dụng `Saturation` đều toàn ảnh.
   - **Chỉnh riêng 1 sắc màu hoặc tách dải `Whites`/`Neutrals`/`Blacks`**: Dùng **`Selective Color`** ở chế độ **`Relative`** (mặc định tự nhiên) kèm Mask bảo vệ chủ thể.
4. **Color Grading tổng thể (Global Look)**:
   - Đặt `Color Lookup` / `Curves` tổng ở tầng trên cùng (Group `LUT / Color Grading`, `Opacity 30%–72%`) để thống nhất tông màu giữa chủ thể và nền.
5. **Dựng cây Group/Layer PSD chuẩn sản xuất**:
   - Tổ chức theo thứ tự từ **dưới lên trên** (Bottom-to-Top trong mảng `psd.children` của `ag-psd`):
     1. `Background` (Nền gốc, Sky/Backdrop, DoF Blur, Gradient tối đáy/vignette)
     2. `Shadows & Ambient` (Contact Shadow + Cast Shadow đặt `Multiply` dưới chủ thể)
     3. `Subject / Product` (Chủ thể tách nền + `mask`, Smart Object, các Adjustment Layer `clipping: true`, `Rim Light`)
     4. `Effects & Lighting` (Khói/Tuyết/Flare đặt `Screen`/`Color Dodge`, Texture `Multiply`/`Soft Light`)
     5. `Typography & UI Badges` (Text layer + `Stroke`/`Drop Shadow`/`Outer Glow`, khung voucher/CTA)
     6. `Color Grading / LUT` (Adjustment Layers toàn cục, `Film Grain` `32%–37%`)
     7. *(Tùy chọn, tắt mắt `hidden: true`)* `QC Guides` (`Solid Color #808080` mode `color`, nền đen/trắng kiểm tra viền).

---

## (b) Bảng thông số thực chiến trích từ khóa học

| Công cụ / Quy tắc | Thông số & Quy luật cốt lõi | Mục đích | Nguồn bài |
|---|---|---|---|
| **Curves — Luminosity Mode** | `blendMode: 'luminosity'` | Chỉnh tương phản không làm bệt/ám màu | Bài 28 |
| **Curves — Màu đối lập (RGB)** | **Red** ↑Đỏ / ↓Cyan; **Green** ↑Lá / ↓Magenta; **Blue** ↑Dương / ↓Vàng | Cân màu Shadow/Highlight chuẩn xác | Bài 28, 43, 44 |
| **Vibrance vs Saturation** | `Vibrance +50..+100` (an toàn da) vs `Saturation -15` (vintage) hoặc `-100` (trắng đen) | Tránh bệt vùng đỏ/da mặt | Bài 28, 30 |
| **Hue/Saturation (Khử ám da)** | Kênh `Reds`: `Saturation -20` đến `-40` | Giảm da đỏ gắt khi ghép nền | Bài 45 |
| **Selective Color — Đối lập CMYK** | Red⇄Cyan, Green⇄Magenta, Blue⇄Yellow; `Black` tăng/giảm độ sâu; Mode **`Relative`** | Đổi màu cỏ cây/hoàng hôn (`Greens: Magenta -56%, Yellow +10%`) | Bài 31 |
| **Global Color Lookup (LUT)** | `Crisp_Warm.look` / `DropBlues.icc`, `Opacity 30%–40%` (hoặc `72%` Spotlight) | Thống nhất tông màu cuối | Bài 36, 43, 45 |
| **Group Organization (`Bài 44`)** | `Background`, `Model + Lighting`, `LUT`, `SunShine` (gắn mã màu `color`) | Quản lý PSD sạch sẽ | Bài 44, `poser test.psd` |

---

## (c) Bảng ánh xạ sang Python/OpenCV/NumPy & `ag-psd`

| Tính năng | Công thức Python (`cv2` / `numpy`) | Live Adjustment Layer trong `ag-psd` (`layer.adjustment`) |
|---|---|---|
| **Curves (RGB / Kênh đơn)** | Tạo bảng tra `lut = np.interp(np.arange(256), xs, ys).astype(np.uint8)` và gọi `cv2.LUT(ch, lut)`; giữ độ sáng thuần thì áp dụng trên kênh `L` của `LAB` | `adjustment: { type: 'curves', rgb: [{x, y}, ...], red: [...], green: [...], blue: [...] }` |
| **Vibrance (Phi tuyến)** | `s_norm = s / 255.0; weight = (1.0 - s_norm) ** 1.5; s_new = np.clip(s + boost * weight, 0, 255)` trên ảnh `HSV` | `adjustment: { type: 'vibrance', vibrance: 50, saturation: 0 }` |
| **Hue / Saturation (Theo kênh)** | Chuyển `BGR -> HSV`, tạo mask dải Hue mục tiêu (vd Reds `H in [0..15] \| [165..180]`), nhân/cộng kênh `S` và `L/V` theo mask | `adjustment: { type: 'hue/saturation', master: { hue, saturation, lightness }, reds: { ... } }` |
| **Color Balance** | Cộng/trừ trọng số lên 3 vùng Luminance (`shadow_w`, `mid_w`, `high_w`) theo 3 cặp trục `(R-C, G-M, B-Y)` | `adjustment: { type: 'color balance', shadows: [r, g, b], midtones: [r, g, b], highlights: [r, g, b], preserveLuminosity: true }` |
| **Selective Color** | Tính trọng số kênh dựa trên `max(R,G,B) - min(R,G,B)` hoặc `Neutrals/Whites/Blacks` rồi dịch `C, M, Y, K` theo chế độ `relative`/`absolute` | `adjustment: { type: 'selective color', mode: 'relative', reds: { cyan, magenta, yellow, black }, greens: { ... }, neutrals: { ... } }` |
| **Color Lookup (3D LUT)** | Trilinear interpolation trên mảng `.cube` / `.3dl` chuẩn hóa `[0, 1]` | `adjustment: { type: 'color lookup', ... }` hoặc bake kết quả ở layer có `opacity: 0.35` |
| **Group & Clipping PSD** | Không có trong ảnh phẳng; phải xuất qua JSON/bridge sang Node `ag-psd` | `{ name: 'Subject', children: [subjectLayer, { clipping: true, adjustment: ... }] }` |

### Snippet chuẩn hóa chạy offline (Curves `Luminosity` + Color Balance + Vibrance)
```python
import cv2
import numpy as np


def apply_luminosity_curves(img_bgr: np.ndarray, points: list[tuple[int, int]]) -> np.ndarray:
    """Chinh Curves chi tac dong do sang (tuong duong Blend Mode Luminosity)."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    lut = np.interp(np.arange(256), xs, ys).astype(np.uint8)
    l_adj = cv2.LUT(l, lut)
    return cv2.cvtColor(cv2.merge([l_adj, a, b]), cv2.COLOR_LAB2BGR)


def apply_vibrance(img_bgr: np.ndarray, vibrance: float = 40.0) -> np.ndarray:
    """Tang do tuoi thong minh, uu tien vung bao hoa thap de bao ve da/vung ruc."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)
    s_norm = s / 255.0
    weight = (1.0 - s_norm) ** 1.5
    s_new = np.clip(s + vibrance * weight, 0.0, 255.0)
    return cv2.cvtColor(cv2.merge([h, s_new, v]).astype(np.uint8), cv2.COLOR_HSV2BGR)
```

---

## (d) Checklist QC bắt lỗi Color Grading & Cấu trúc PSD

- [ ] **Không bị Clipping vùng sáng/tối**: Điểm đầu/cuối Curves không bị ép bệt mất chi tiết highlight (mây, áo trắng) hay shadow (tóc, áo tối).
- [ ] **Bảo vệ Skin Tone**: Không bị ám đỏ/cam gắt do kéo `Saturation`; kiểm tra kênh `Reds` hoặc chuyển sang `Vibrance`.
- [ ] **Đúng phạm vi Clipping Mask**: Các Adjustment Layer khớp riêng cho chủ thể phải có `clipping: true`, không làm biến màu nền phía dưới.
- [ ] **Cấu trúc PSD sạch sẽ**: Có Group rõ ràng (`Background`, `Shadows`, `Subject`, `Effects`, `Text`, `LUT`), đặt tên có nghĩa, mọi Adjustment Layer giữ dạng live để chỉnh lại được trong Photoshop.
