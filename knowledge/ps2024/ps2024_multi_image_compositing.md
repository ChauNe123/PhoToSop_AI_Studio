# Quy Chuẩn Ghép Nhiều Ảnh (2–5+ Ảnh) & Đồng Bộ Ánh Sáng Trên Adobe Photoshop 2024

> **Mục đích:** Hướng dẫn tư duy mỹ thuật & kỹ thuật compositing chuyên nghiệp khi AI ghép nhiều ảnh nguồn (ảnh sản phẩm, nhân vật, mockup iPad/iPhone, nền, vật thể phụ) vào cùng 1 canvas Photoshop 2024 mà trông **thật, có chiều sâu, không bị giả ghép dán**.

---

## 1. QUY TẮC 6 TẦNG LAYER BẮT BUỘC (MODULAR NON-DESTRUCTIVE)

Mọi bản ghép nhiều ảnh phải tuân thủ tuyệt đối thứ tự từ dưới lên trên:

1. **`[01] BACKGROUND & ENVIRONMENT`**:
   - Nền chính đặt ở dạng **Smart Object** (hoặc Solid Color/Gradient nền).
   - Áp **Depth of Field** (Gaussian Blur Smart Filter `4–12px` tùy cự ly) để tách bạch chủ thể phía trước.
   - Chỉnh tối/hạ độ bão hòa nền (`Curves` giảm midtone 10–20% hoặc `Hue/Saturation` giảm Saturation `-10` đến `-25`) để chủ thể bật lên.
2. **`[02] SHADOWS (CONTACT & CAST)`**:
   - **Contact Shadow (Bóng tiếp xúc):** Đậm, sắc cạnh (`Opacity 65–85%`, `Multiply`, `Gaussian Blur 4–10px`), bám sát chân đế vật thể/mockup.
   - **Cast Shadow (Bóng đổ hướng):** Nhạt, dài theo hướng ngược nguồn sáng chính (`Opacity 25–45%`, `Multiply`, `Gaussian Blur 25–45px`).
   - Không bao giờ để chủ thể "bay lơ lửng" thiếu bóng tiếp xúc.
3. **`[03] MAIN SUBJECTS (SMART OBJECTS)`**:
   - Tách nền sạch bằng **ONNX `RMBG-1.4` + Khử viền Halo** (hoặc PS `Select Subject` + `Decontaminate Colors`) trước khi chèn.
   - Chèn bằng **Place Embedded Smart Object** (`Plc `) kèm **Layer Mask sống** (`Reveal All`).
   - Mỗi chủ thể phải có cụm **Clipping Mask (`↳`)** gắn trực tiếp lên nó:
     - `↳ Curves_Match_Light` (khớp độ sáng/tối và điểm đen với nền).
     - `↳ HueSat_Match_Color` hoặc `ColorBalance` (khớp nhiệt độ màu nóng/lạnh với môi trường).
     - `↳ RimLight_<Name>` (ánh sáng viền cùng màu đèn chính / màu nhấn Brand, Blend Mode `Screen` hoặc `Linear Dodge`).
4. **`[04] ATMOSPHERE & LIGHT EFFECTS`**:
   - Key Light glow, ánh sáng ven, lens flare, hạt bụi/sương mờ (`Screen` / `Linear Dodge (Add)`, `Opacity 20–55%`).
   - Nguồn sáng phải **thống nhất 1 hướng chính** (VD: trên-phải `120°` hoặc trên-trái `60°`) cho toàn bộ mọi vật thể trên canvas.
5. **`[05] TYPOGRAPHY & BADGES`**:
   - Luôn dùng **Editable Vietnamese Type Layer** (`LayerKind.TEXT`) — không rasterize chữ.
   - Phân cấp 3 tầng: Headline (lớn gấp 2.0–2.5× Subheadline), Subheadline, CTA/Badge/Logo.
   - Logo Brand đặt đúng phiên bản tương phản (`dark_bg` cho nền tối, `light_bg` cho nền sáng), không bóp méo tỷ lệ.
   - Giữ lề an toàn tối thiểu `6–8%` chiều rộng canvas.
6. **`[06] GLOBAL COLOR GRADING`**:
   - Tầng "keo dán màu" hợp nhất toàn bộ 5 ảnh khác nguồn thành 1 bức ảnh duy nhất:
     - `Curves` tổng (tạo tương phản chữ S nhẹ).
     - `Color Balance` tổng (đồng bộ tông Shadows/Highlights).
     - `Gradient Map` (`Opacity 10–25%`, `Soft Light`) theo tông Brand (nếu có).

---

## 2. LUẬT PHỐI CẢNH & TỶ LỆ KHI GHÉP 3–5+ ẢNH

| Vai trò vật thể | Tỷ lệ chiếm Canvas | Vị trí chuẩn (Rule of Thirds) | Độ nét (Depth of Field) |
| :--- | :--- | :--- | :--- |
| **Hero Subject** (Sản phẩm / Mockup chính) | `42% – 58%` chiều cao/rộng | Trung tâm hoặc giao điểm 1/3 phải/dưới | Sắc nét 100% (`0px` blur) |
| **Secondary Assets** (Phụ kiện, vật thể hỗ trợ) | `18% – 30%` | Cân bằng đối trọng 2 bên hoặc tiền cảnh/trung cảnh | Trung cảnh nét, tiền cảnh có thể blur nhẹ `2–4px` |
| **Logo / Badge** | `12% – 20%` chiều rộng | Góc trên-trái hoặc trên-phải, lề an toàn `≥ 6%` | Sắc nét 100% |
| **Background** | `100%` phủ kín (Cover) | Đường chân trời ở mức `1/3` dưới hoặc `1/2` | Mờ chiều sâu `4–12px` |

---

## 3. QUY TRÌNH KHỚP ÁNH SÁNG 4 BƯỚC (ANTI-FAKE CHECKLIST)

1. **Khớp Điểm Đen (Black Point Match):** Vật thể không bao giờ được đen hơn vùng tối nhất của nền (nâng điểm đầu Curves nếu bị bết đen) và không được xám đục khi nền đen sâu (kéo điểm đen Curves xuống).
2. **Khớp Độ Bão Hòa (Saturation Match):** Ảnh chụp điện thoại thường quá gắt hoặc quá nhạt → gắn `Hue/Saturation` Clipping Mask kéo trong biên độ `-20` đến `+20`.
3. **Khớp Nhiệt Độ Màu (Color Temp Match):** Nền lạnh/tối neon xanh (`#00FF76`) phải phủ ánh hắt xanh nhẹ lên viền vật thể; nền ấm hoàng hôn phải kéo Highlights về vàng/đỏ.
4. **Gói Toàn Bộ Trong 1 `suspendHistory()`:** Để người dùng/Quản lý chỉ cần bấm `Ctrl+Z` 1 phát là hoàn tác sạch cả bản ghép nếu muốn thử bố cục khác.
