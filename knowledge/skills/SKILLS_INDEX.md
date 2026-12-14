# SKILLS_INDEX — Bản đồ Tra cứu Skill Photoshop cho `AI_Design_Studio_V2`

> **Quy tắc bắt buộc cho AI Coding Agent**: Trước khi viết hoặc sửa bất kỳ module xử lý ảnh Python (`OpenCV` / `NumPy` / `Pillow`) hoặc xuất file `.psd` (`ag-psd`), **phải tra bảng bên dưới và đọc các Skill tương ứng** để lấy đúng quy trình, thông số thực chiến và checklist QC.

---

## 1. Bản đồ định tuyến Tác vụ -> Skill bắt buộc

| Tác vụ xử lý ảnh / thiết kế | Skill BẮT BUỘC mở đọc | Bài học tham chiếu gốc | Công cụ / Primitives cốt lõi |
|---|---|---|---|
| Tách nền sản phẩm / người / tóc, tạo Layer Mask, xử lý viền trắng/xám (`halo`), co biên (`erode`), `feather` | **[Skill 01: Selection & Masking](skill_01_selection_masking.md)** | Bài 11, 16, 24, 43, 44 | Alpha matte `0..255`, `cv2.erode`, `GaussianBlur`, `cv2.inpaint` RGB halo bleed, `layer.mask` |
| Ghép vật thể vào nền mới, xếp Blend Mode (`Screen`, `Multiply`, `Overlay`, `Soft Light`), tạo bóng tiếp xúc & bóng đổ, `Rim Light`, `Blend If` | **[Skill 02: Blending & Lighting](skill_02_blending_lighting.md)** | Bài 26, 27, 43, 44, 45, 46 | Công thức `float32` Blend Modes, Contact + Cast Shadow, lớp check xám 50% (`color` mode) |
| Làm mờ hậu cảnh (DoF), `High Pass` làm nét, phủ `Film Grain`, hiệu ứng `Polar Coordinates`, `Drop Shadow` / `Stroke` / `Outer Glow` / `Bevel` (`lmfx`) | **[Skill 03: Filters & Effects](skill_03_filters_effects.md)** | Bài 12, 19.2, 21, 27, 32, 36, 46 | `GaussianBlur`, `addWeighted` High Pass, `warpPolar`, `cv2.dilate`, `layer.effects` |
| Làm đẹp da/sản phẩm, xóa mụn/bụi/vật thể thừa, `Frequency Separation` (`LF`/`HF`), `Dodge & Burn` tạo khối 3D | **[Skill 04: Retouch Non-Destructive](skill_04_retouch_non_destructive.md)** | Bài 6, 22, 37, 38, 39, 40, 41 | `LF`/`HF` (`Scale=2, Offset=128`, `linear light`), `inpaint`, `seamlessClone`, `Fade` opacity |
| Chỉnh sáng/màu (`Curves`, `Hue/Sat`, `Vibrance`, `Selective Color`), Color Grading, dựng cấu trúc Group/Layer chuẩn PSD | **[Skill 05: Color Grading & PSD Structure](skill_05_color_grading_psd_structure.md)** | Bài 10, 28, 29, 30, 31, 43–46 | `cv2.LUT`, `LAB` Luminosity curves, `HSV` Vibrance phi tuyến, `clipping: true`, `layer.adjustment` |

---

## 2. Quy trình phối hợp chuẩn cho một Poster / Banner trọn gói

Khi pipeline `AI_Design_Studio_V2` thực hiện ghép ảnh thương mại từ đầu đến cuối, thứ tự thực thi các Skill là:

1. **Dựng nền & chiều sâu** -> `Skill 03` (DoF Blur / Polar) + `Skill 05` (Cây Group `Background`).
2. **Tách nền & khử viền chủ thể** -> `Skill 01` (Refine + Feather + Decontaminate RGB halo).
3. **Retouch bề mặt trước khi hòa trộn** -> `Skill 04` (Xóa bụi/khuyết điểm, giữ texture).
4. **Đặt bóng & đồng bộ ánh sáng/màu** -> `Skill 02` (Contact/Cast shadow, `Rim Light`, `Screen`/`Multiply`) + `Skill 05` (`Curves` `clipping: true`, `Hue/Sat`).
5. **Chữ, Layer Style, Grain & Color Grading cuối** -> `Skill 03` (`Stroke`/`Drop Shadow`/`Grain` 35% + `High Pass`) + `Skill 05` (`Color Lookup` / `Vibrance` + xuất cấu trúc PSD chuẩn `ag-psd`).
6. **Chạy Checklist QC** của từng Skill đã dùng trước khi xuất thành phẩm cuối.

---

## 3. Tài liệu nền trong bộ tri thức (`../courses/qua_hd_pts/`)

- [Mục lục 59 bài học (`INDEX.md`)](../courses/qua_hd_pts/INDEX.md)
- [Giải phẫu PSD mẫu (`PSD_ANATOMY.md`)](../courses/qua_hd_pts/PSD_ANATOMY.md)
- [Infographic Cheat-Sheets & Ảnh mẫu (`VISUAL_CHEATSHEETS.md`)](../courses/qua_hd_pts/VISUAL_CHEATSHEETS.md)
- [Tài nguyên, Ghi chú & Bộ Font (`SUPPLEMENTS_AND_ASSETS.md`)](../courses/qua_hd_pts/SUPPLEMENTS_AND_ASSETS.md)
