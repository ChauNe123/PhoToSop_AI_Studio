# Tài liệu & Tài nguyên Bổ trợ — Khóa Photoshop Quạ HD & Diều Hâu

Tài liệu này tổng hợp toàn bộ thành phần **không phải video** (`.txt`, `.png` sơ đồ/cheat-sheet, tài nguyên `.zip`/`.rar`, PSD mẫu và bộ Font Việt hóa) trong khóa học để bổ sung phần ngữ cảnh mà pipeline quét video (`ingest_home.py`) và giải phẫu PSD (`analyze_psds_home.mjs`) chưa tự động bao phủ hết.

---

## 1. Ghi chú sư phạm từ giảng viên (`BÀI HỌC BONUS\LƯU Ý.txt`)

- **Nội dung gốc**:
  > *"Các bạn xem bài 1 và 2 bonus mà thấy mình làm bên phần mềm A.Illustrator thì cũng đừng lo nha tại vì lý thuyết y chang nhau cho nên là những kiến thức mình làm bên AI cũng có thể áp dụng qua PTS được bình thường nhé."*
- **Ý nghĩa cho AI/Pipeline**:
  - Khi học và trích xuất kiến thức từ `Bài Bonus 1` và `Bài Bonus 2` (dùng Adobe Illustrator), các nguyên lý về bố cục, thị giác, phân cấp thông tin (visual hierarchy), phối màu và typography đều áp dụng trực tiếp sang Photoshop.

---

## 2. Sơ đồ kiến thức & Cheat-Sheet dạng ảnh (`.png`)

Các file ảnh dưới đây chứa bảng tóm tắt lý thuyết cô đọng mà video chỉ lướt qua hoặc dùng làm slide tóm tắt (được trích xuất nội dung chi tiết bằng `ingest_supplements.py` -> `VISUAL_CHEATSHEETS.md`):

| Hạng mục | Đường dẫn trong khóa học | Nội dung bổ trợ |
|---|---|---|
| Save vs Export | `CHƯƠNG 1_ GIỚI THIỆU CƠ BẢN\Bài 8.1 Khi nào nên Save và Export.png` | Quy tắc quyết định khi nào dùng `Save`/`Save As` vs `Export` |
| File Formats | `CHƯƠNG 1_ GIỚI THIỆU CƠ BẢN\Bài 9 Một số Format File thường gặp.png` | So sánh công dụng & đặc tính các định dạng (`PSD`, `JPG`, `PNG`, `TIFF`, `PDF`, v.v.) |
| 6 Nhóm Blending Mode | `TAI_NGUYEN\Bài 26 Giới thiệu về Blending Modes\6 Nhóm của Blending Modes.png` | Phân nhóm chức năng: Normal, Darken, Lighten, Contrast, Inversion, Component |
| Cơ chế Blending Mode | `TAI_NGUYEN\Bài 26 Giới thiệu về Blending Modes\Cách hoạt động của Blending Modes.png` | Nguyên lý toán học/điểm ảnh trung tính (50% gray, đen, trắng) |

---

## 3. Bản đồ Tài nguyên Thực hành theo Bài học (`.zip` / `.rar` đã giải nén vào `TAI_NGUYEN`)

### Chương 3 — Bài 26: Giới thiệu về Blending Modes
- Nguồn: `CHƯƠNG 3_ BLENDING MODES\Bài 26 Giới thiệu về Blending Modes.rar` -> `TAI_NGUYEN\Bài 26 Giới thiệu về Blending Modes\`
- Gồm: `Ví dụ.psd` (đã giải phẫu trong `PSD_ANATOMY.md`), `Ví dụ.jpg`, `6 Nhóm của Blending Modes.png`, `Cách hoạt động của Blending Modes.png`.

### Chương 3 — Bài 27: Ứng dụng của Blending Mode
- Nguồn: `CHƯƠNG 3_ BLENDING MODES\Bài 27 Ứng dụng của Blending Mode.rar` -> `TAI_NGUYEN\Bài 27 Ứng dụng của Blending Mode\`
- **Bộ texture overlay thực hành** (rất hữu ích khi quy đổi sang OpenCV/NumPy):
  - `Grain.jpeg` (nhiễu hạt / film grain — thường dùng `Overlay`/`Soft Light`)
  - `Purple Smoke.jpg` (khói ánh sáng nền đen — dùng nhóm `Lighten` / `Screen`)
  - `Snow.jpg` (hiệu ứng tuyết nền đen — dùng nhóm `Lighten` / `Screen`)
  - `Background.jpg` + 6 ảnh bài tập `Ví dụ 1.jpg` đến `Ví dụ 6.jpg`.

### Bài Bonus 3 — Thực hành làm Poster
- Nguồn: `BÀI HỌC BONUS\Bài Bonus 3 - Tài nguyên.zip` -> `TAI_NGUYEN\Bài Bonus 3 - Tài nguyên\BÀI THỰC HÀNH LÀM POSTER\`
- **13 asset tách nền/texture compositing** (nhân vật, khói/mây, `lens-flare-png-46205.png`, `space-storm-purple-black-wallpaper.jpg`, v.v.) + **ảnh thành phẩm tham chiếu `Artboard 2.png`**.

### Bài Bonus 4 — Thiết kế Poster Trung Thu
- Nguồn: `BÀI HỌC BONUS\Bài Bonus 4 - Bonus Thiết kế Poster Trung Thu.rar` -> `TAI_NGUYEN\Bài 4 - Bonus Thiết kế Poster Trung Thu\`
- **File PSD gốc**: `poser test.psd` (1280x1280 px, 25 layers — đã giải phẫu trong `PSD_ANATOMY.md`).
- **Ảnh thành phẩm tham chiếu**: `Artboard 1.png`.
- **7 asset thành phần**: `tra_dao.png` (sản phẩm chính), `black-white-details-moon-texture-concept.jpg` (mặt trăng), `starry-night-sky.jpg` (nền trời sao), `purepng.com-cloudnaturecloudsmok.png` (mây), `kisspng-paper-lantern-...png` (đèn lồng), `64baabf18c1f0.png`, `AdobeStock_287702706.jpeg`.

### Bài Bonus 5 — Thiết kế Thumbnail như Quạ HD
- Nguồn: `BÀI HỌC BONUS\Bài Bonus 5 Thiết kế Thumbnail như Quạ HD.rar` -> `TAI_NGUYEN\`
- Gồm: `background.png` (nền gốc) và **`demo.png`** (thumbnail thành phẩm mẫu chuẩn phong cách Quạ HD).

---

## 4. Bộ Font Việt hóa đi kèm (`TÀI NGUYÊN\FONT VIỆT HÓA\`)

Các font dưới đây dùng cho phần Typography trong các bài thiết kế Poster / Thumbnail (cần biết tên font khi dựng lại layout hoặc tự động hóa text layer):

- **`FONT VINTAGE.rar`**:
  - `Classique_Saigon_Typeface.zip`
  - `Cotdien Typeface.rar`
  - `LNTH-PETEROBSCURE-BOLD.rar`
  - `L_Hanoienne.rar`
  - `SAIGON 1985.rar`
- **`FONTS.rar`**:
  - `Bộ iCiel.rar`
  - `Bộ SVN.rar`
  - `Bộ UTM.rar`
