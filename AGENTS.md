# AGENTS.md — QUY TẮC VẬN HÀNH DỰ ÁN `PHÓ TỐ SỐP AI STUDIO`

> **Workspace chính thức:** `D:\PhoToSop_AI_Studio`
> **Phần mềm thiết kế lõi:** `D:\KBDobe_Hub_Windows_x64\KBDobe_Hub\Apps\PhoToSop\PhoToSop.exe` (PhotoCraft Rust + GPU)
> **Kế hoạch gốc bắt buộc đọc trước khi code:** `D:\PhoToSop_AI_Studio\MASTER_PLAN.md`

---

## 1. QUY TRÌNH ĐỌC KHI MỞ PHIÊN MỚI (TIẾT KIỆM TOKEN)
1. Đọc `AGENTS.md` (file này).
2. Đọc `MASTER_PLAN.md` để nắm đúng 4 nguyên tắc sắt, luồng 3 bước Figma V4 và kiến trúc 5 module Python (`agent_photocraft/`).
3. Chỉ đọc các file trong `knowledge/skills/` hoặc `knowledge/courses/` khi cần trích xuất công thức nghiệp vụ PTS vào `knowledge_retriever.py` — **KHÔNG** đọc toàn bộ 59 bài cùng lúc.

## 2. 4 NGUYÊN TẮC SẮT (CẤM VI PHẠM)
1. **100% Native Desktop App:** Không tạo Web App clone Photoshop trên trình duyệt. Mọi thao tác thiết kế diễn ra trên `Phó Tố Sốp` (`Control Port` NDJSON `127.0.0.1:<PORT>`).
2. **Zero-Clutter UI:** Giao diện AI **tuyệt đối KHÔNG có** nút Combo 1-Click, nút Soi bài Leader, thanh kéo slider hay thẻ gia sư. Toàn bộ `knowledge/` (59 bài PTS + 5 Skills + DVF 2022) chạy **100% ngầm** trong đầu AI.
3. **Sandbox Trước — Apply Sau:** Sau mỗi prompt, mở Popup **Full Preview sạch** + **Cây Layer thay đổi** + **Chat sửa tiếp** (tệp chính chưa thay đổi). Chế độ `Trước / Sau` chỉ bật **khi người dùng yêu cầu**. Chỉ khi bấm **`✓ Apply vào tệp chính`** mới gửi lệnh ghi vào `Phó Tố Sốp`.
4. **Cô lập 100% theo từng Project:** Mỗi Project lưu độc lập trong `projects/<YYYY_MM_DD_TenProject>/` (chứa `project_meta.json`, `chat_history.json`, `sandbox_cache/`). Không để dữ liệu hay Brand (như SafeDrive) bị gắn cứng mặc định sang Project khác.

## 3. AN TOÀN DỮ LIỆU & KIỂM CHỨNG
- Toàn bộ tài liệu trong `knowledge/courses/`, `knowledge/skills/`, `knowledge/brands/` là **READ-ONLY** (không sửa/xóa).
- Không tự kết luận chất lượng thị giác ("PASS" / "đẹp rồi") thay người dùng; luôn kiểm chứng bằng code/test chạy thật và để người dùng duyệt mắt trực tiếp trong `Phó Tố Sốp`.
- Không lưu API Key (Gemini / OpenAI / Flux) dạng rõ trong file code/JSON; dùng Windows Credential Manager hoặc biến môi trường.
