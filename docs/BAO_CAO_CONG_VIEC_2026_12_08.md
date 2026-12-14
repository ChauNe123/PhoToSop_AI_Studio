# BÁO CÁO CÔNG VIỆC NGÀY 08/12/2026
> **Dự án:** Phó Tố Sốp AI Studio (`D:\PhoToSop_AI_Studio`) | **Bộ phận:** Office | **Trạng thái:** Hoàn thành & QC GO 100% GĐ 1–3 + Master Plan V3 (Chặng A–C)

## 1. Các đầu việc đã hoàn thành trong ngày
- **Hoàn thiện & QC Giai đoạn 1–3 (`agent_photocraft/` + `PhoToSop_AI_Studio.exe`):**
  - `photocraft_bridge.py`: Kết nối sống TCP `127.0.0.1:45678` (NDJSON + token), truy vấn đủ **964 lệnh native** của `Phó Tố Sốp`, tạo Layer/Mask/Adjustment `< 60 ms`, Undo sạch.
  - `context_capturer.py` & `knowledge_retriever.py`: Chụp canvas sạch bằng `app.save` (không làm bẩn tệp gốc), nạp ngầm 59 bài PTS + 5 Skills (READ-ONLY, cô lập brand theo Project).
  - `sandbox_popup_app.py` + `ui/sandbox_overlay.html`: Giao diện PyWebView frameless chuẩn **Figma V4** (Zero-Clutter UI, Hotkey `Ctrl+K`, Popup 3 cột Full Preview sạch + Cây Layer Diff + nút mắt `👁` + so sánh Trước/Sau theo yêu cầu).
  - `project_manager.py` & `PhoToSop_AI_Studio.exe`: Cô lập 100% theo từng Project (tách cả 2 file cùng tên khác thư mục), đóng gói Launcher WinExe native mở chung `Phó Tố Sốp` + AI Overlay không hiện cửa sổ đen và tự tắt AI khi đóng `Phó Tố Sốp`.
- **Nâng cấp Master Plan V3 — Chặng A (Lõi Tư duy Modular & Ánh sáng):**
  - Hợp nhất **Master System Prompt 5 tầng** trong `designer_brain.py` (Hỏi–Đáp trung thực, Tư duy Modular 7 Group, 3 Quy tắc Đồng bộ Ánh sáng/Màu sắc, mở ~36 lệnh thiết kế PTS native gồm Editable Text, Vector Shape, Layer Styles, Groups).
  - Bổ sung 4 lệnh tổng hợp Ánh sáng/Bóng trong `tool_executor.py`: `ai.lighting.key_light` (`Screen`), `contact_shadow` (`Multiply`), `rim_light` (`Soft Light` + `Clipping Mask`), `vignette` (`Multiply`).
  - Thêm bộ nhớ `design_brief.json` cô lập theo từng Project.
- **Nâng cấp Master Plan V3 — Chặng B & C (Tự QC Bằng Mắt & 3 Model AI Local 0đ):**
  - Triển khai **Silent Self-QC Loop** (`DesignerBrain.self_qc_review`) dùng VLM tự soi ảnh Before/After + Layer Diff theo Rubric 5 điểm và tự sửa lỗi cấu trúc trước khi trình Popup; fix Top-Group Escape cho Vignette.
  - Dựng môi trường cô lập `.venv_onnx` (`Python 3.12.10` + `onnxruntime 1.32.0`) và `onnx_worker.py` chạy thật 3 model Offline 0đ: **`RMBG-1.4`** (`4.5s`), **`SlimSAM`** + **`LaMa ONNX`** (`~12–16s`); bổ sung auto-retry `HTTP 503/429` cho Gemini.
- **Nghiệm thu thực chiến & Kiểm duyệt 2 tầng (Poster ONEWAY Taxi Việt hóa):**
  - Bóc tách sạch 6 lớp đồ họa (nền vàng sạch, con đường 3D, bóng tiếp xúc, xe taxi, bàn tay iPhone, icon hotline) + tạo **4 Editable Type Layers tiếng Việt** (`TỪ HÔM NAY`, `ONEWAY`, `ĐÃ CÓ ỨNG DỤNG ĐẶT XE`, `1900 123 456`) kèm `Stroke` & `Drop Shadow` mở sống 11 Layer trong `Phó Tố Sốp` (`ONEWAY_VN_Final_Editable.psd`).

## 2. Kết quả kiểm thử & Lỗi đã xử lý
- **Tất cả 6 bộ test sống đều PASS 100%:** `test_phase1_bridge.py`, `test_phase2_pipeline.py` (với Gemini thật `gemini-3.5-flash-lite`), `test_phase3_overlay.py`, `test_stage1_companion.py`, `test_stage2_decompose.py` (`backend=onnx_worker`), `test_stage3_modular_sync.py`, `test_stageB_self_qc.py`, `test_stageC_onnx_worker.py`.
- **Các lỗi thật đã phát hiện & vá triệt để trong quá trình QC:**
  - Vá rò rỉ socket khi auth fail và đổi `sendall()` + kiểm tra RPC `id` trong `photocraft_bridge.py`.
  - Vá lỗi thứ tự stack ngược & `scope="project"` chèn nhầm dưới layer trên; khai báo `argtypes`/`restype` 64-bit cho Windows Credential Manager.
  - Vá lỗi đệ quy vô tận của PyWebView (`_PyWebViewBridgeAPI`), lỗi đồng bộ nút `Trước/Sau`, khóa phím `Enter` không bấm nhầm Apply, cập nhật model mặc định `gemini-3.5-flash-lite` và dọn tiến trình `PhoToSop` chạy ẩn.

## 3. Kế hoạch ngày tiếp theo
- Chạy nghiệm thu thực chiến **Chặng D** trên `PhoToSop_AI_Studio.exe` với nhiều ảnh thiết kế thực tế (giả lập 4 vòng quản lý sửa bài liên tiếp qua `Ctrl+K`).
- Tinh chỉnh tốc độ và độ mượt viền cắt ONNX (`SlimSAM + LaMa`) dựa trên phản hồi sử dụng thực tế.
