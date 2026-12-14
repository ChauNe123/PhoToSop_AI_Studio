# Skill 03: Filters, Sharpening, Grain & Layer Styles (`lmfx`)

- **Phạm vi áp dụng**: Áp dụng Filter không phá hủy (Smart Filter / tách layer), chiều sâu trường ảnh (`Gaussian` / `Field` / `Iris` / `Motion` Blur), làm nét `High Pass`, khớp nhiễu hạt (`Match Grain`), hiệu ứng xoắn ốc nền (`Polar Coordinates`), và Layer Styles (`Drop Shadow`, `Inner Shadow`, `Stroke`, `Outer Glow`, `Bevel & Emboss`) trong `AI_Design_Studio_V2`.
- **Bài học nguồn**: `Bài 12 Smart Object`, `Bài 19.2 Bảng Layer Style`, `Bài 21 Blur, Sharpen, Smudge`, `Bài 27 Ứng dụng của Blending Mode`, `Bài 32 Filter Gallery`, `Bài 34 Vanishing Point`, `Bài 36 Nhóm công cụ Blur`, `Bài 46 Thiết kế Poster Quảng cáo`, `PSD_ANATOMY.md` (`poser test.psd`).

---

## (a) Quy trình chuẩn từng bước (Standard Operating Pipeline)

1. **Nguyên tắc Non-Destructive trước khi chạy Filter**:
   - Không chạy Blur/Distort/Sharpen trực tiếp lên layer gốc duy nhất; luôn nhân bản hoặc chuyển sang Smart Object (khi xuất PSD) để giữ khả năng hoàn tác.
2. **Tạo chiều sâu trường ảnh cho Background (DoF)**:
   - Giữ nét 100% ở mặt phẳng chủ thể (`Blur = 0 px`), chỉ làm mờ nền hậu cảnh theo khoảng cách (`Field Blur` / `Iris Blur`) để tách chủ thể nổi bật khỏi nền.
3. **Làm nét chi tiết cuối quy trình (High Pass Sharpening)**:
   - Thực hiện **sau khi** đã scale xong kích thước cuối (`Ctrl + T`): tạo bản sao, tách tần số cao bằng `High Pass`, đặt `Overlay` hoặc `Soft Light`.
4. **Đồng bộ nhiễu hạt (Match Grain / Noise)**:
   - Khi ghép chủ thể sạch/mịn vào ảnh nền có hạt (hoặc poster phong cách film), thêm 1 lớp Noise xám trung tính (`#808080`) phủ lên trên cùng với `Overlay`/`Soft Light` (`Opacity 32%–37%`) để gắn kết bề mặt pixel giữa các nguồn ảnh.
5. **Áp dụng Layer Styles (`effects` / `lmfx`) thống nhất góc sáng**:
   - Mọi `Drop Shadow`, `Inner Shadow`, `Bevel & Emboss` trong cùng một bố cục phải dùng chung `Angle` (hoặc `useGlobalLight: true`). Khi thay đổi kích thước chữ/shape, nhớ scale cả thông số hiệu ứng theo tỷ lệ (`Scale Effects`).

---

## (b) Bảng thông số thực chiến trích từ khóa học

| Kỹ thuật / Filter / Style | Thông số Photoshop chuẩn trong khóa | Ghi chú áp dụng | Nguồn bài |
|---|---|---|---|
| **High Pass Sharpening** | `Radius: 5.0 px` + `Overlay` (hoặc `Soft Light`), `Opacity 100%` (giảm nếu gắt) | Nên dùng `1.5–3.0 px` cho ảnh web nhỏ, `5.0 px` cho chân dung lớn | Bài 27 |
| **Field Blur (DoF Background)** | Chủ thể `0 px`; hậu cảnh `15–27 px` | Mờ dần theo chiều sâu | Bài 36, 43, 44 |
| **Iris Blur / Tilt-Shift** | Iris `33–51 px`; Tilt-Shift `67–91 px` | Giữ nét vùng tâm elip/dải trung tâm | Bài 36 |
| **Spin Blur / Path Blur** | Spin `15°–57°`; Path `Speed 50%, Taper 0%` | Tạo chuyển động cho bánh xe/hành động | Bài 36 |
| **Film Grain Overlay** | Noise trên nền xám 50%, `Overlay`/`Soft Light`, `Opacity 32%–37%` | Chống cảm giác ảnh ghép quá "nhựa" | Bài 27 |
| **Drop Shadow (Chung / Thẻ)** | `Blend: Normal`, `#000000`, `Opacity 47%`, `Angle 90°`, `Distance 28 px`, `Spread 75%`, `Size 25 px` | `Size` lớn = bóng mềm; `Size 0` = bóng sắc | Bài 19.2 |
| **Drop Shadow (Tờ tiền 3D)** | `Distance 2 px`, `Spread 5%`, `Size 21 px`, `Opacity 31%` | Bóng tách lớp mỏng giữa các tờ tiền | Bài 46 |
| **Stroke + Outer Glow (Text/Badge)** | Stroke: `10 px`, `Outside`, `Opacity 45%`; Outer Glow: `Opacity 27%–45%` | Giữ chữ nổi trên nền rối | Bài 19.2, 46 |
| **Inner Shadow + Bevel (Chữ/Voucher 3D)** | Inner Shadow: `Angle 90°`, `Distance 13 px`, `Size 8 px`; Bevel: `Inner Bevel`, `Depth 100%`, `Size 8 px` | Kết hợp nhân đôi 4–5 lớp text dịch `2–4 px` tạo khối 3D | Bài 46 |
| **Polar Coordinates (Nền xoắn ốc)** | `Rectangular to Polar` + layer nhân đôi xoay mask che rãnh nối | Tạo tia/mây xoắn hướng vào tâm poster | Bài 46 |

---

## (c) Bảng ánh xạ sang Python/OpenCV/Pillow & `ag-psd`

| Filter / Layer Style | Công thức Python (`cv2` / `numpy`) | Cấu trúc `ag-psd` (`effects` / `LayerEffectsInfo`) |
|---|---|---|
| **Gaussian / Field Blur** | `k = radius * 2 + 1`<br>`blur = cv2.GaussianBlur(img, (k, k), 0)`<br>Trộn theo mask elip/depth: `img*m + blur*(1-m)` | Render pixel vào `layer.imageData` hoặc giữ ảnh gốc trong Smart Object |
| **High Pass + Overlay** | `blur = cv2.GaussianBlur(gray, (0, 0), radius)`<br>`hp = cv2.addWeighted(gray, 1.0, blur, -1.0, 128)` -> blend `overlay` | Tạo layer `High Pass` với `blendMode: 'overlay'`, `opacity: 0.6..1.0` |
| **Match Film Grain / Noise** | `noise = np.random.normal(128, sigma, (h, w, 1)).astype(np.float32)` -> blend `soft light` / `overlay` với `opacity=0.35` | Layer `Grain` chứa ảnh noise xám, `blendMode: 'soft light'`, `opacity: 0.35` |
| **Polar Coordinates** | `cv2.warpPolar(img, (w, h), (w//2, h//2), np.hypot(w/2, h/2), cv2.WARP_POLAR_RECT \| cv2.INTER_LINEAR)` | Lưu kết quả vào layer nền `imageData` |
| **Drop Shadow** | Dịch alpha theo `(dx, dy)` tính từ `angle, distance` bằng `cv2.warpAffine`, sau đó `cv2.GaussianBlur` theo `size`, tô màu & alpha compositing sau layer gốc | `layer.effects = { dropShadow: [{ enabled: true, blendMode: 'multiply', color: { r:0, g:0, b:0 }, opacity: 0.47, angle: 90, distance: { value: 28, units: 'Pixels' }, size: { value: 25, units: 'Pixels' }, choke: { value: 75, units: 'Percent' } }] }` |
| **Stroke (Outside)** | `k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size*2+1, size*2+1))`<br>`dilated = cv2.dilate(alpha, k)`<br>`stroke_mask = np.clip(dilated.astype(int) - alpha.astype(int), 0, 255)` | `layer.effects.stroke = [{ enabled: true, style: 'outsetFrame', size: { value: 10, units: 'Pixels' }, blendMode: 'normal', opacity: 0.45, color: { r: 204, g: 0, b: 204 } }]` |
| **Outer Glow** | `glow_mask = cv2.GaussianBlur(alpha, (size*2+1, size*2+1), 0)` đặt dưới layer gốc với blend `screen`/`normal` | `layer.effects.outerGlow = { enabled: true, blendMode: 'screen', opacity: 0.45, size: { value: 15, units: 'Pixels' }, color: ... }` |

> **Lưu ý kiến trúc PSD thực chiến (`Bài 46` & `poser test.psd`)**: Các hiệu ứng phức tạp như `bevel` + `innerShadow` + `gradientOverlay` chồng lớp (`Effects: [dropShadow, innerShadow, outerGlow, bevel, stroke]`) nên giữ nguyên trong PSD template và cho `ag-psd` thay thế nội dung text/ảnh rồi xuất file, thay vì tự viết lại toàn bộ shader bevel bằng OpenCV.

---

## (d) Checklist QC bắt lỗi Filter & Layer Style

- [ ] **Không sharpen quá tay**: Vùng rìa tóc, chữ và cạnh sản phẩm không bị quầng trắng/đen (overshoot halo) do `High Pass` Radius quá lớn.
- [ ] **Chuyển mượt vùng DoF**: Vùng giao giữa chủ thể nét và nền `Field Blur` không bị vệt cắt gãy khúc.
- [ ] **Nhất quán góc sáng (`Angle`)**: Toàn bộ `Drop Shadow` và `Bevel` trên các đối tượng cùng một canvas dùng cùng một hướng sáng.
- [ ] **Độ tương phản chữ**: Khi chữ nằm trên nền phức tạp, kiểm tra bắt buộc có `Stroke` hoặc `Outer Glow` / `Drop Shadow` đủ tách bạch để đọc rõ ở kích thước thumbnail (`25%` zoom).
