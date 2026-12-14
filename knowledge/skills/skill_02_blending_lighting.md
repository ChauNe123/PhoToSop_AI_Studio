# Skill 02: Blending Modes, Shadows & Lighting Match (Hòa trộn, Bóng đổ & Khớp ánh sáng)

- **Phạm vi áp dụng**: Xếp lớp Blend Mode (khói, tuyết, texture, grain, ánh sáng), tạo bóng tiếp xúc (Contact Shadow) + bóng đổ (Cast Shadow), đồng bộ hướng sáng & màu môi trường (Rim Light, Ambient Light, `Blend If`) trong `AI_Design_Studio_V2`.
- **Bài học nguồn**: `Bài 26 Giới thiệu về Blending Modes`, `Bài 27 Ứng dụng của Blending Mode`, `Bài 43 Mask Nâng Cao`, `Bài 44 Tách tóc Nâng Cao`, `Bài 45 Matching chủ thể với Background`, `Bài 46 Thiết kế Poster Quảng cáo`, `PSD_ANATOMY.md` (`poser test.psd`, `Ví dụ.psd`).

---

## (a) Quy trình chuẩn từng bước (Standard Operating Pipeline)

1. **Chọn đúng nhóm Blend Mode theo giá trị nền trung tính của asset**:
   - **Nền đen thuần (`#000000`)** — khói, tuyết, lens flare, ánh sáng: dùng nhóm **Lighten** (`Screen`, `Color Dodge`, `Linear Dodge (Add)`).
   - **Nền trắng thuần (`#FFFFFF`)** — bóng đổ, texture giấy/vải trắng, chữ tối: dùng nhóm **Darken** (`Multiply`).
   - **Nền xám 50% (`#808080`)** — film grain, High Pass sharpening, Dodge & Burn: dùng nhóm **Contrast** (`Overlay`, `Soft Light`, `Linear Light`).
   - **Tách riêng Sáng / Màu**: dùng nhóm **Component** (`Color` hoặc `Luminosity`).
2. **Làm sạch điểm trung tính của asset trước khi Blend**:
   - Nếu ảnh khói/flare có nền xám đen (`RGB > 0`), phải kéo Levels/Curves ép vùng tối về `0` trước khi dùng `Screen`; nếu texture nền trắng bị ngả xám (`RGB < 255`), ép về `255` trước khi dùng `Multiply`.
3. **Kiểm tra độ sáng tương đối (Lightness Check)**:
   - Phủ tạm lớp `Solid Color` xám 50% (`#808080`) với `blendMode: 'color'` ở trên cùng để triệt màu, so khớp độ sáng/tối (`Luminosity`) giữa chủ thể và nền.
4. **Dựng 2 tầng bóng cho vật thể ghép nền**:
   - **Tầng 1 — Contact Shadow (Bóng tiếp xúc)**: Rất đậm, hẹp, nằm sát chân đế vật thể (`Multiply`, opacity `55%–85%`, blur nhỏ).
   - **Tầng 2 — Ambient / Cast Shadow (Bóng đổ mềm)**: Rộng hơn, lệch theo hướng ngược nguồn sáng, opacity thấp (`15%–40%`), blur lớn.
5. **Khớp hướng sáng & màu môi trường**:
   - Phía **khuất sáng** của chủ thể: gắn `Curves` (Clipping Mask) kéo tối + mask mềm hướng ngược nguồn sáng.
   - Phía **hướng sáng**: thêm vệt sáng `Gradient` (`Screen`, `Opacity 30%–70%`) và `Rim Light` ở viền tóc/cạnh sản phẩm (kèm `Blend If` để không bệt vùng tối).

---

## (b) Bảng thông số thực chiến trích từ khóa học

| Hiệu ứng / Tác vụ | Blend Mode | Opacity / Fill | Thông số bổ sung trong khóa | Nguồn bài |
|---|---|---|---|---|
| Ghép khói, tuyết nền đen | `Screen` (`screen`) | `100%` | Ép nền về `#000000` nếu bị đục | Bài 26, 27 |
| Ánh sáng rực / Flare vàng (`poser test.psd`) | `Color Dodge` / `Screen` | `60%–70%` (hoặc `30%` cho nắng nhẹ) | Radial Gradient vàng → đen | Bài 43, 44, `poser test.psd` |
| Texture vải lên nền | `Multiply` (`multiply`) | `100%` (tách chủ thể lên trên) | Tách nền chủ thể đặt trên texture để không lẹm | Bài 27 |
| Film Grain / Noise Vintage | `Overlay` hoặc `Soft Light` | `32%–37%` | Nền trung tính 50% Gray (`#808080`) | Bài 27 |
| Lớp phủ màu hòa trộn nền (`Ví dụ.psd`) | `Soft Light` (`soft light`) | `100%` | Giữ contrast tự nhiên | `Ví dụ.psd` |
| Bóng tiếp xúc chân tô/sản phẩm | `Multiply` (`multiply`) | Flow `15%`, Opacity `30%–70%` | Brush đen mềm `Hardness 0%` | Bài 43, 46 |
| Lớp kiểm tra ánh sáng (Check Lighting) | `Color` (`color`) | `100%` | `Solid Color` xám 50% (`#808080`) | Bài 44, 45 |
| Khóa sắc màu khi chỉnh sáng Curves | `Luminosity` (`luminosity`) | `100%` | Chỉ chỉnh độ sáng, không đổi Saturation | Bài 28 |

---

## (c) Bảng ánh xạ sang Python/OpenCV/NumPy & `ag-psd`

| Chế độ Blend | Công thức Python (`A` = base `[0,1]`, `B` = blend `[0,1]` float32) | `ag-psd` `blendMode` |
|---|---|---|
| **Normal + Alpha/Opacity** | `out = A * (1 - a*op) + B * (a*op)` | `'normal'`, `opacity: 0..1` |
| **Multiply** (Xóa `#FFFFFF`) | `out = A * B` | `'multiply'` |
| **Screen** (Xóa `#000000`) | `out = 1.0 - (1.0 - A) * (1.0 - B)` | `'screen'` |
| **Color Dodge** | `out = np.where(B >= 1.0, 1.0, np.minimum(1.0, A / np.maximum(1.0 - B, 1e-6)))` | `'color dodge'` |
| **Linear Dodge (Add)** | `out = np.clip(A + B, 0.0, 1.0)` | `'linear dodge'` |
| **Overlay** (Xóa `#808080`) | `np.where(A < 0.5, 2*A*B, 1 - 2*(1-A)*(1-B))` | `'overlay'` |
| **Soft Light** (Pegtop/W3C) | `(1 - 2*B)*(A**2) + 2*B*A` (hoặc công thức PS chuẩn dùng $\sqrt{A}$ khi $B > 0.5$) | `'soft light'` |
| **Linear Light** (High Pass/FS) | `np.clip(A + 2.0 * B - 1.0, 0.0, 1.0)` | `'linear light'` |
| **Darken / Lighten** | `np.minimum(A, B)` / `np.maximum(A, B)` | `'darken'` / `'lighten'` |
| **Color / Luminosity** | Tách `LAB` (`cv2.COLOR_BGR2LAB`): `Color` giữ `L(A)` + lấy `a,b(B)`; `Luminosity` lấy `L(B)` + giữ `a,b(A)` | `'color'` / `'luminosity'` |
| **Blend If (Underlying Layer)** | Tạo weight theo Luminance của `A`: `w = np.clip((lum_A - lo) / (hi - lo), 0, 1)` nhân vào alpha của `B` | `layer.blendClippendElements` / `channelBlendingRestrictions` |

### Snippet chuẩn hóa chạy offline (Blend + Bóng tiếp xúc/bóng đổ)
```python
import cv2
import numpy as np


def blend_layers(base_bgr: np.ndarray, top_bgr: np.ndarray, mode: str, opacity: float = 1.0, alpha_u8: np.ndarray | None = None) -> np.ndarray:
    A = base_bgr.astype(np.float32) / 255.0
    B = top_bgr.astype(np.float32) / 255.0

    if mode == "multiply":
        C = A * B
    elif mode == "screen":
        C = 1.0 - (1.0 - A) * (1.0 - B)
    elif mode == "overlay":
        C = np.where(A < 0.5, 2.0 * A * B, 1.0 - 2.0 * (1.0 - A) * (1.0 - B))
    elif mode == "soft light":
        C = np.where(
            B <= 0.5,
            2.0 * A * B + (A ** 2) * (1.0 - 2.0 * B),
            2.0 * A * (1.0 - B) + np.sqrt(np.clip(A, 0.0, 1.0)) * (2.0 * B - 1.0),
        )
    elif mode == "linear dodge":
        C = np.clip(A + B, 0.0, 1.0)
    elif mode == "linear light":
        C = np.clip(A + 2.0 * B - 1.0, 0.0, 1.0)
    else:
        C = B

    w = np.full(A.shape[:2], float(opacity), dtype=np.float32)
    if alpha_u8 is not None:
        w *= alpha_u8.astype(np.float32) / 255.0
    w = w[..., None]
    out = A * (1.0 - w) + C * w
    return np.clip(out * 255.0, 0, 255).astype(np.uint8)


def create_contact_and_cast_shadow(
    alpha_u8: np.ndarray,
    canvas_hw: tuple[int, int],
    contact_blur: int = 11,
    cast_offset: tuple[int, int] = (12, 18),
    cast_blur: int = 35,
) -> tuple[np.ndarray, np.ndarray]:
    """Tao 2 mat na bong (Contact + Cast) de blend Multiply len nen."""
    h, w = canvas_hw
    a_f = alpha_u8.astype(np.float32) / 255.0
    # Contact shadow: nen sat chan de
    k_c = contact_blur | 1
    contact = cv2.GaussianBlur(a_f, (k_c, k_c), 0)
    # Cast shadow: dich chuyen theo huong nguon sang + blur lon
    M = np.float32([[1, 0, cast_offset[0]], [0, 1, cast_offset[1]]])
    shifted = cv2.warpAffine(a_f, M, (w, h))
    k_s = cast_blur | 1
    cast = cv2.GaussianBlur(shifted, (k_s, k_s), 0)
    return (contact * 255).astype(np.uint8), (cast * 255).astype(np.uint8)
```

---

## (d) Checklist QC bắt lỗi ánh sáng & hòa trộn

- [ ] **Không lộ khung hộp asset**: Khói/tuyết/flare dùng `Screen` không để lại viền xám chữ nhật; texture dùng `Multiply` không làm sẫm bẩn nền sáng.
- [ ] **Check bằng lớp xám 50% (`Color` mode)**: Độ sáng chủ thể và vùng đứng trên background phải khớp nhau, không bị "nổi lềnh bềnh" (floating cutout).
- [ ] **Thống nhất hướng sáng**: Bóng đổ (`Cast Shadow`), góc `Drop Shadow` và hướng vệt `Rim Light` / `Gradient` phải cùng chiếu về một phía nhất quán.
- [ ] **Có bóng tiếp xúc**: Sản phẩm đặt trên mặt bàn/sàn bắt buộc có lớp bóng đậm mảnh ngay sát đáy (`Contact Shadow`) trước lớp bóng tỏa rộng.
