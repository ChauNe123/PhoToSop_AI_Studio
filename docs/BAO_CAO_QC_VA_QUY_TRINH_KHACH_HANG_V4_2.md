# HỒ SƠ BÁO CÁO QC & QUY TRÌNH HOẠT ĐỘNG CHI TIẾT
## `PHÓ TỐ SỐP AI STUDIO V4.2` — TRỢ LÝ AI TÍCH HỢP TRỰC TIẾP ADOBE PHOTOSHOP 2024 LOCAL

> **Phiên bản nghiệm thu:** `V4.2 (Production Ready)` | **Ngày phát hành:** `14/12/2026`
> **Nền tảng lõi:** Adobe Photoshop 2024 Local (`v25.12.0` — Windows COM Automation, 100% Local)
> **Kết quả kiểm định QC Gatekeeper:** **GO 100% — `34/34` kịch bản kiểm thử sống PASS trên Photoshop 2024 thật**

---

## 1. TỔNG QUAN GIẢI PHÁP & GIÁ TRỊ KHÁC BIỆT

**Phó Tố Sốp AI Studio** là hệ thống trợ lý thiết kế AI chạy **100% Native Desktop Local** gắn trực tiếp vào phần mềm **Adobe Photoshop 2024** trên máy tính. Khác với các công cụ AI tạo ảnh phẳng trên web (khó sửa chữ, sai logo, không chỉnh lại được từng lớp), hệ thống mang lại 4 giá trị cốt lõi cho doanh nghiệp:

1. **100% File Thiết Kế Layer Sống (Non-Destructive `.PSD`):** Mọi sản phẩm AI tạo ra đều là **Smart Object, Adjustment Layer, Layer Mask, Clipping Mask và Editable Vietnamese Type Layer** thật trong Photoshop 2024 — đội ngũ thiết kế hoặc Quản lý có thể mở file ra sửa từng chữ, đổi màu, dịch chuyển vật thể hay hoàn tác trọn gói chỉ bằng **1 phím `Ctrl+Z`**.
2. **An Toàn & Bảo Mật Dữ Liệu Thương Hiệu:** Hoạt động cục bộ trên máy trạm qua Windows COM nội bộ, **không sửa file hệ thống Adobe**, **không phụ thuộc Adobe Cloud**; tách nền vật thể chạy hoàn toàn Offline 0đ bằng mô hình AI ONNX (`RMBG-1.4`).
3. **Cô Lập 100% Theo Từng Dự Án & Thương Hiệu:** Mỗi dự án và mỗi Brand Guideline nằm trong thư mục riêng biệt — tuyệt đối không rò rỉ màu sắc, font chữ hay tài sản giữa các khách hàng khác nhau.
4. **Quy Trình Tự Kiểm Soát Chất Lượng 2 Vòng (`Pass 1 Execute` → `Pass 2 Visual Self-QC`):** AI không chạy mù 1 chiều mà tự chụp lại ảnh kết quả sau khi thực thi để tự soi lỗi thị giác, tự hoàn tác và tinh chỉnh lại nếu chưa đạt chuẩn.

---

## 2. SƠ ĐỒ QUY TRÌNH HOẠT ĐỘNG KHÉP KÍN (END-TO-END)

```mermaid
flowchart TD
    S1["BƯỚC 1: Khởi chạy 1-Click\nDouble-click PhoToSop_AI_Studio.exe\n(0 cửa sổ đen CMD, tự mở Photoshop 2024 + AI Overlay)"] --> S2["BƯỚC 2: Tiếp nhận Ngữ cảnh & Chọn Phạm vi\n• Bám thẳng ảnh đang mở (RAW/JPG/PSD) hoặc chat tạo Project mới\n• Kéo thả / Dán ảnh trực tiếp từ Clipboard (Ctrl+V)\n• Tùy chọn 🎯 Khóa đúng 1 Layer đang chọn trong Photoshop"]

    S2 --> S3["BƯỚC 3: Nạp Bộ Nhớ & Đồng Bộ Sửa Tay (Live Sync)\n• Đọc 6–8 lượt hội thoại gần nhất (không quên mạch thiết kế)\n• PSStateWatcher quét mọi chỉnh sửa thủ công của Quản lý/Designer\n• Chụp ảnh canvas Before (1024px) & nạp ngầm tri thức Photoshop"]

    S3 --> S4["BƯỚC 4: Pass 1 — AI Lập Kế Hoạch & Thực Thi Trên Photoshop 2024\n• Tự phân luồng 5 chế độ: Thực thi (execute) | Kết hợp (hybrid) |\n  Hướng dẫn (tutorial) | Quản lý Project | Tư vấn\n• Chạy Action Manager thật trong 1x suspendHistory (1 phát Ctrl+Z)\n• Ưu tiên ~ SỬA trực tiếp Layer cũ, không tạo rác Layer mới"]

    S4 --> S5["BƯỚC 5: Pass 2 — Vòng Tự Soi Mắt (Visual Self-QC)\n• Tự xuất ảnh After so sánh trực tiếp với ảnh Before & yêu cầu\n• Nếu phát hiện lỗi (chói, lệch, vỡ hình) -> Tự Undo & sửa lại 1 vòng ngầm"]

    S5 --> S6["BƯỚC 6: Lưu Trữ An Toàn & Kiểm Chứng QC\n• Tự động Auto-Save xoay vòng 10 bản .psd + lưu mốc Snapshot\n• Lưu gói bằng chứng qc_audit/ (Before + After + JSON chi tiết)\n• Hiển thị '✓ Đã xong • Self-QC PASS' + nút '↩ Hoàn tác'"]
```

---

## 3. CHI TIẾT GIAO DIỆN & DEMO THỰC TẾ TỪNG BƯỚC

### 3.1. Giao diện AI Overlay V4.2
- **Zero-Clutter:** Kích thước gọn `460×760px` (mở rộng `↔ 660px`), tự động neo sát mép phải cạnh bảng Layers Photoshop — không che vùng ảnh ở giữa.
- **Ẩn/Hiện thông minh:** Phím **`Ctrl + \``** hoặc bấm **`×` / `—`** thu gọn thành nút nổi **`✦ AI`** (bấm là mở lại ngay; tự tắt sạch khi đóng Photoshop).
- **Tương tác tự nhiên:** Thanh **`🎯 Khóa Layer`** bám theo Layer đang chọn trong Photoshop; hỗ trợ **`Ctrl+V`** dán ảnh trực tiếp vào khung chat; thanh tiến trình hiển thị sống 2 vòng (`Pass 1` → `Pass 2 Self-QC`).

### 3.2. Demo Thực Tế 1 — Thiết Kế Poster Quảng Cáo 21 Layer Sống
- **File `.PSD` thật:** `projects/2026_12_09_SafeDrive_Taxi_FullTest/SafeDrive_Taxi_FullTest_Main.psd`
- **Ảnh xuất từ PS 2024:** `projects/2026_12_09_SafeDrive_Taxi_FullTest/exports/SafeDrive_Poster_Final_From_PS2024.png`
- **Kết quả:** Tách xe Taxi bằng ONNX `RMBG-1.4` (`4.12s`), dựng đủ **6 Group chuẩn (`[01]..[06]`)** gồm nền Dark Tech, Contact Shadow (`Multiply`), Smart Object xe + `Curves` + `Hue/Sat` + `Outer Glow #00FF76`, 7 Editable Vietnamese Type Layers, và Global Color Grading — tất cả trong **1 bước `Ctrl+Z`**.

### 3.3. Demo Thực Tế 2 — Editorial Beauty Retouch Chân Dung Studio
- **File `.PSD` thật:** `projects/2026_12_14_AoDai_Editorial_Retouch_02/AoDai_Editorial_Retouch_Main.psd`
- **Ảnh xuất từ PS 2024:** `projects/2026_12_14_AoDai_Editorial_Retouch_02/exports/AoDai_Editorial_Final_PS2024.png`
- **Kết quả:** Tách chủ thể sạch từng sợi tóc, thay phông giấy gồ ghề thành phông studio trắng ngọc mịn, Frequency Separation mịn da giữ nguyên kết cấu thật, vòng Self-QC tự bắt & sửa lỗi trim lệch tọa độ về khớp **100.00%**.

---

## 4. BẢNG KẾT QUẢ KIỂM ĐỊNH CHẤT LƯỢNG QC GATEKEEPER (`34/34` TEST SỐNG PASS)

| Giai đoạn kiểm định | Hạng mục kiểm chứng sống trên Adobe Photoshop 2024 | Kết quả |
| :--- | :--- | :---: |
| **Chặng 1 (Lõi COM & Workspace)** | COM, 6 Group chuẩn, `suspendHistory()` (`1x Ctrl+Z`), Auto-Save, `PSStateWatcher`, Brand Isolation | **PASS (9/9)** |
| **Chặng 2 (ONNX & Multi-Asset)** | 5 file tri thức `knowledge/ps2024/`, `RMBG-1.4` thật, ghép 4 ảnh -> 27 Layer sống, tôn trọng Human Diff | **PASS (6/6)** |
| **Chặng 3 (Overlay & Tutorial)** | Zero-Clutter UI (`0` slider), Trước/Sau theo yêu cầu, Win32 `WS_EX_TRANSPARENT` xuyên chuột, Hotkey | **PASS (6/6)** |
| **Chặng 4 (Đóng gói & MCP)** | `PhoToSop_AI_Studio.exe` WinExe GUI (0 CMD, Mutex, 0 tiến trình sót), MCP Server 13 tools | **PASS (4/4)** |
| **Đại tu V4.1 (AI Brain Thật)** | Xóa 100% fallback cứng, Multimodal AI thật, dán ảnh `Ctrl+V`, bám ảnh đang mở, chat quản lý Project | **PASS (4/4)** |
| **Nâng cấp V4.2 (Memory & Self-QC)** | Bộ nhớ lịch sử liên lượt, Khóa chỉnh 1 Layer (`11 → 11` layer, 0 rác), Pass 2 Self-QC, `qc_audit/`, fix `full_frame` & `clipping_mask` | **PASS (5/5)** |
| **TỔNG CỘNG** | **Toàn bộ hệ thống End-to-End trên Adobe Photoshop 2024** | **GO 100% (`34/34`)** |

---

## 5. KẾT LUẬN NGHIỆM THU
Hệ thống **Phó Tố Sốp AI Studio V4.2** đã hoàn thiện đầy đủ toàn bộ quy trình từ khởi chạy 1-Click, thiết kế/retouch Layer sống, tự kiểm soát chất lượng 2 vòng (`Self-QC`), theo dõi chỉnh sửa tay của Quản lý (`Live Sync`), hướng dẫn trực quan xuyên chuột (`Tutorial Overlay`), đến lưu trữ bằng chứng kiểm định (`qc_audit/`). **Đạt chuẩn GO 100% để bàn giao và vận hành thực tế.**
