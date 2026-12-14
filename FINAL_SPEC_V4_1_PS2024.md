# FINAL SPEC V4.1 — `PHÓ TỐ SỐP AI STUDIO` × `ADOBE PHOTOSHOP 2024 LOCAL`

> **Trạng thái:** **CHỐT FINAL — ĐÃ DUYỆT TOÀN BỘ LUỒNG & GIAO DIỆN — SẴN SÀNG TRIỂN KHAI CODE**
> **Workspace duy nhất:** `D:\PhoToSop_AI_Studio\`
> **Phần mềm lõi:** `D:\photoshop\Adobe Photoshop 2024\Photoshop.exe` (`v25.12.0` / COM `v180` — 100% Local, **0 đụng chạm Adobe Cloud**, **0 sửa file Adobe**)
> **File khởi chạy duy nhất:** `D:\PhoToSop_AI_Studio\PhoToSop_AI_Studio.exe` (WinExe GUI, 0 cửa sổ đen CMD, tự mở PS 2024 + Overlay, đóng PS tự tắt sạch Overlay)
> **Kho giữ nguyên READ-ONLY:** `knowledge/courses/` (59 bài Quạ HD), `knowledge/skills/` (5 Skills 01–05), `knowledge/brands/`, `models/` (3 model ONNX Local `RMBG-1.4`, `SlimSAM`, `LaMa`), `.venv_onnx/` (Python 3.12).
> **Tham chiếu thẩm mỹ UI đã duyệt (chỉ xem layout/typography — KHÔNG hardcode dữ liệu demo vào code):** `docs/DEMO_TIMELINE_FULL_V4_1.html`, `docs/DEMO_TUTORIAL_OVERLAY_V4_1.html`.

---

## 1. 6 NGUYÊN TẮC SẮT (CẤM VI PHẠM DƯỚI MỌI HÌNH THỨC)

1. **ZERO HARDCODED DEMO / FALLBACK ROBOT:**
   - **XÓA SỔ 100%** mọi lệnh fallback cứng (như `Brand_Tone_Polish` trong `design_planner.py`) và mọi câu trả lời mẫu cứng (`"Đã áp dụng X chỉnh sửa Non-Destructive theo đúng Brand..."`).
   - **KHÔNG** để bất kỳ ảnh demo, tên hãng demo hay dữ liệu test nào dính trong source code `ps_studio/`.
   - Nếu AI Brain gặp lỗi mạng / API / chưa kết nối → **báo lỗi thật rõ ràng** để người dùng biết, **TUYỆT ĐỐI KHÔNG tự chạy lệnh bừa vào Photoshop**.
2. **CLEAN SLATE (TRỐNG HOÀN TOÀN KHI MỞ LÊN):**
   - Dọn sạch hoàn toàn các project test/dang dở cũ trong `D:\PhoToSop_AI_Studio\projects\` và đóng mọi tab cũ.
   - Khi mở `PhoToSop_AI_Studio.exe`, Photoshop 2024 mở ra **Trang chủ (`Home Screen`) trống sạch hoàn toàn**, không tự tạo file trắng `1080×1080` rác, để người dùng tự bắt đầu từ bức ảnh đầu tiên của mình.
3. **LUẬT SẮT VỀ BRAND GUIDELINE (TUỲ PROJECT — CẤM GỢI Ý & CẤM ĐÈ TONE):**
   - Mặc định mọi Project mới có **`active_brand = None`**.
   - **TUYỆT ĐỐI KHÔNG** gợi ý brand, **KHÔNG** tự ý áp tone màu/font của bất kỳ brand nào (như SafeDrive) vào Project khác.
   - Chỉ khi người dùng **chủ động đưa ảnh/file Brand Guideline vào và yêu cầu rõ** cho Project đó thì mới lưu vào `brands/<slug>/` và áp dụng **duy nhất trong Project đó**; không bao giờ tự đè tone brand khi người dùng chỉ yêu cầu retouch/chỉnh ảnh thông thường.
4. **ZERO-CLUTTER & ZERO-EXAMPLE UI:**
   - **KHÔNG** thanh kéo slider (`type="range"`), **KHÔNG** nút Combo 1-Click, **KHÔNG** nút gợi ý prompt, **KHÔNG** thẻ gia sư rác.
   - **BỎ HẾT TẤT CẢ CÂU VÍ DỤ** trong ô nhập prompt và khung chat (placeholder chỉ ghi ngắn gọn trung tính: **`Nhập yêu cầu...`** — không ghi `"VD: xem trước sau, đổi màu..."`).
5. **100% ĐIỀU KHIỂN CHỈ BẰNG KHUNG CHAT OVERLAY + FULL CÔNG CỤ PHOTOSHOP 2024:**
   - Mọi thao tác từ tạo/mở/xóa Project, mở/dán ảnh (`Ctrl+V`), tách nền ONNX, chỉnh màu/retouch/makeup/đổi màu tóc-áo-vật thể bằng **Layer sống thật của Photoshop 2024** (`suspendHistory` = 1 phát `Ctrl+Z`), đến bật Before/After hay Tutorial Highlight đều điều khiển trọn vẹn bằng ngôn ngữ tự nhiên ngay trong khung Prompt.
6. **SỬA THÔNG MINH KHÔNG TẠO RÁC LAYER (`+ MỚI` / `~ SỬA` / `= GIỮ`) + LIVE SYNC QUẢN LÝ:**
   - Khi người dùng yêu cầu đổi lại màu/thông số của một thành phần đã có Layer (VD: đổi màu tóc từ Hồng → Đỏ) → AI **sửa trực tiếp trên Layer cũ (`~ SỬA`)**, **KHÔNG tạo chồng thêm layer rác mới**.
   - `ps_state_watcher.py` tự động bắt mọi chỉnh sửa thủ công của Quản lý/User trực tiếp trên Photoshop 2024 (kể cả `Ctrl+Z`) và truyền Diff cho AI để **bảo toàn 100% công sức sửa tay**.

---

## 2. QUY TRÌNH HOẠT ĐỘNG TỔNG THỂ (TỪ LÚC MỞ `.EXE` ĐẾN LÚC CHỐT FILE)

```mermaid
flowchart TD
    A["1. Mở PhoToSop_AI_Studio.exe\n(0 cửa sổ đen, Mutex chống mở trùng)"] --> B["Photoshop 2024 mở ở Trang chủ (Trống 100%)\n+ Overlay V4.1 (460×760) neo gọn sát mép phải\nPhím tắt ẩn/hiện: Ctrl+`"]
    B --> C{"Người dùng bắt đầu\nbằng 1 trong 2 cách"}
    C -- "Cách 1: Chat tạo Project mới\nhoặc dán ảnh Ctrl+V vào Overlay" --> D["Tự tạo projects/<YYYY_MM_DD_Ten>/\n(Main.psd, inputs/, assets/, autosave/, snapshots/)\n& mở file trong Photoshop 2024"]
    C -- "Cách 2: Đã mở sẵn ảnh RAW/JPG/PSD\ntrực tiếp trong Photoshop 2024" --> E["Attach-to-Active-Document\nBám thẳng vào ảnh đang mở\n(KHÔNG tự tạo tab trắng đè lên!)"]
    D --> F["2. Nhập Prompt chi tiết + Dán (Ctrl+V) / Kéo thả ảnh\n(Ảnh paste tự lưu vào inputs/ & hiện thumbnail trong chat)"]
    E --> F
    F --> G["3. Live Thinking & Progress (Real-time)\n1. Quét Human Edit Diff + Chụp ảnh canvas 1024px\n2. Gửi Multimodal lên AI Brain (agy Headless / Gemini API)\n3. Hiện box 'Phân tích của AI' + danh sách bước sẽ làm"]
    G --> H{"AI tự phân luồng đúng 5 chế độ thật"}
    H -- "execute" --> I["Chạy chuỗi Action Manager thật trên PS 2024\n(Smart Object, Mask, Adjustment, FreqSep, Layer Styles)\nƯu tiên ~ SỬA layer cũ, bọc 1x suspendHistory (Ctrl+Z)"]
    H -- "hybrid" --> J["Vừa chạy tự động phần màu/da/mask trên PS 2024\nVừa bật Tutorial Highlight xuyên chuột cho phần kéo tay\n(VD: Filter -> Liquify Shift+Ctrl+X)"]
    H -- "tutorial" --> K["Bật lớp phủ Highlight Neon #00FF76 xuyên chuột\nchỉ từng nút/phím tắt + COM Auto-Check tự tích xanh\n+ nút 'AI làm giúp bước này' & Esc tắt"]
    H -- "project_action" --> L["Tạo / Mở / Xóa Project, Đóng tab, Khôi phục Snapshot,\nXuất PNG/JPG, Bật trượt Trước/Sau theo yêu cầu"]
    H -- "answer" --> M["Trả lời tư vấn thiết kế trực tiếp\n(KHÔNG đụng 1 layer nào của Photoshop)"]
```

---

## 3. KIẾN TRÚC THƯ MỤC & CÔ LẬP PROJECT 100%

```text
D:\PhoToSop_AI_Studio\
├── PhoToSop_AI_Studio.exe                  # Launcher WinExe duy nhất (bật PS 2024 + Overlay; tắt PS -> tắt sạch)
├── ps_studio\                              # Toàn bộ code Python V4.1 (Zero Hardcoded Demo Data)
│   ├── ps2024_bridge.py                    # COM win32com + ExtendScript/Action Manager + suspendHistory()
│   ├── ps_state_watcher.py                 # Live Sync Human Edit Diff + phát hiện Ctrl+Z
│   ├── project_workspace.py                # Quản lý vòng đời Project, Attach-to-Active-Doc, Auto-Save, Snapshots
│   ├── brand_manager.py                    # Học & lưu kho brands/<slug>/ CHỈ KHI user chủ động yêu cầu
│   ├── asset_generator.py                  # Sinh/nhập asset mới -> ONNX RMBG-1.4 tách nền -> Place Smart Object PS
│   ├── brain_provider.py                   # agy CLI Headless (ưu tiên) / Gemini Multimodal API (4096 tokens, JSON)
│   ├── design_planner.py                   # Bộ não thực thi thật 5 chế độ (execute/hybrid/tutorial/project_action/answer)
│   ├── multi_asset_pipeline.py             # Ghép nhiều ảnh (1–5+ ảnh) chuẩn Layer sống Non-Destructive
│   ├── knowledge_router.py                 # Nạp ngầm Context Diet (59 bài Quạ HD + 5 Skills + 5 file knowledge/ps2024/)
│   ├── tutorial_overlay.py                 # Win32 Click-Through Highlight (WS_EX_TRANSPARENT) + COM Auto-Check
│   ├── studio_overlay_app.py               # PyWebView Overlay + Global Hotkey Ctrl+` + Live Progress + Clipboard Paste
│   ├── photoshop_mcp_server.py             # MCP Server stdio (13 tools) nối Antigravity App cho ca vẽ 3D đặc biệt
│   └── ui\index.html                       # Giao diện V4.1 chuẩn Desktop (460×760, Zero-Clutter, Zero-Example)
├── brands\                                 # Kho Brand dùng chung (chỉ kích hoạt khi user gọi rõ tên/gửi ảnh brand)
├── knowledge\                              # [READ-ONLY] courses/ + skills/ + ps2024/ (chạy 100% ngầm)
├── models\ & .venv_onnx\                   # [GIỮ NGUYÊN] RMBG-1.4, SlimSAM, LaMa ONNX Offline 0đ
└── projects\                               # SẠCH TRỐNG KHI BÀN GIAO — Mọi Project thật của user lưu gọn tại đây:
    └── <YYYY_MM_DD_TenDuAn>\
        ├── project_meta.json               # active_brand=null mặc định, kích thước, snapshots, memory notes
        ├── <TenDuAn>_Main.psd              # File .PSD chính mở trong Photoshop 2024
        ├── inputs\                         # Ảnh kéo thả & ảnh dán Ctrl+V (paste_YYYYMMDD_HHMMSS.png)
        ├── assets\cutouts\ & generated\    # Ảnh tách nền ONNX & asset sinh thêm
        ├── exports\                        # File thành phẩm PNG/JPG chốt gửi Quản lý
        ├── autosave\                       # Xoay vòng tối đa 10 bản .psd dự phòng
        ├── snapshots\                      # Mốc PNG + PSD đối chiếu Trước/Sau & khôi phục 1 click
        ├── state_history.json              # Lịch sử Layer Fingerprint & Human Edit Diff
        └── chat_history.json               # Lịch sử chat + đường dẫn thumbnail ảnh dán riêng của Project này
```

---

## 4. QUY CHUẨN THIẾT KẾ GIAO DIỆN OVERLAY V4.1 (`ps_studio/ui/index.html`)

- **Kích thước & Vị trí:** Mặc định **`460px × 760px`**, tự động neo gọn sát mép phải cạnh bảng Layers của Photoshop (`x = ps_right - 310 - 460 - 16`), có nút **`↔`** mở rộng `660px`, kéo di chuyển tự do — **không che giữa bức ảnh**.
- **Typography & Spacing:** `Segoe UI Variable Text, Segoe UI`, cỡ chữ **`13.5px`**, **`line-height: 1.6`**, padding bubble `12px 15px`, render Markdown gọn (in đậm, bullet, badge mã Layer).
- **Zero-Clutter & Zero-Example:**
  - **0** slider (`type="range"`), **0** nút Combo 1-Click, **0** nút gợi ý prompt, **0** dòng ví dụ trong ô nhập hay khung chat.
  - Placeholder ô nhập duy nhất: **`Nhập yêu cầu...`** (`textarea` đa dòng tự giãn 2–6 dòng, `Enter` gửi / `Shift+Enter` xuống dòng).
- **Clipboard Paste Ảnh (`Ctrl+V`):** Dán trực tiếp ảnh từ clipboard (chụp màn hình `Win+Shift+S`, copy từ Web/Zalo/Folder) → tự lưu vào `projects/<TenDuAn>/inputs/paste_YYYYMMDD_HHMMSS.png`, hiện thumbnail có nút `×` ngay trên composer và lưu hiển thị lâu dài trong bong bóng chat của Project!
- **Live Thinking & Progress Card:** Ngay khi gửi prompt, chạy trên background thread đẩy tiến trình sống xuống UI (`Đang đọc ảnh từ Photoshop...` → `AI đang phân tích ảnh & lập kế hoạch...` → `Đang chạy N thao tác trên Photoshop...`), hoàn tất hiển thị box **"Phân tích của AI"** (gập/mở được) + danh sách Layer (`+ MỚI` / `~ SỬA` / `= GIỮ`) + nút `↩ Hoàn tác`.
- **Phím tắt toàn cục:** **`Ctrl + \``** (`VK_OEM_3 = 0xC0`) ẩn/hiện Overlay; **`Esc`** tắt lớp phủ Tutorial Highlight.

---

## 5. PROMPT GIAO DEV TRIỂN KHAI BẢN FINAL V4.1 (COPY DÁN SANG KHUNG CHAT DEV)

```text
Đọc kỹ @D:\PhoToSop_AI_Studio\FINAL_SPEC_V4_1_PS2024.md — đây là bản đặc tả FINAL đã được người dùng duyệt 100% (kèm tham chiếu thẩm mỹ UI tại docs/DEMO_TIMELINE_FULL_V4_1.html và docs/DEMO_TUTORIAL_OVERLAY_V4_1.html).

Hãy triển khai đại tu dứt điểm toàn bộ 5 hạng mục sau trong D:\PhoToSop_AI_Studio\ps_studio\:

1. XÓA SỔ FALLBACK ROBOT CỨNG & CHẠY AI SUY LUẬN THẬT (`design_planner.py`, `brain_provider.py`, `ps2024_bridge.py`):
   - Xóa hoàn toàn fallback cứng `Brand_Tone_Polish` và mọi câu trả lời mẫu cứng. Nếu AI Brain lỗi -> báo lỗi thật rõ ràng, tuyệt đối KHÔNG tự chạy lệnh bừa vào Photoshop.
   - Bổ sung đủ lệnh Photoshop thật vào `ps2024_bridge.py` nếu còn thiếu (`exposure`, `photo_filter`, `high_pass`, `surface_blur`, `frequency_separation`, `duplicate_layer`, `delete_layer`, `update_layer_color_or_adjustment`, `switch_document`, `close_document`).
   - Gửi ảnh canvas thật (1024px) + mọi ảnh người dùng dán/kéo thả dạng Multimodal lên `BrainProvider` (`maxOutputTokens=4096`, `responseMimeType="application/json"`, quét kỹ đường dẫn `agy` CLI trên Windows trước khi fallback Gemini API).
   - Hỗ trợ đủ 5 mode thật từ AI: `execute` (kèm `thinking_vi`, `operations[]` thật — ưu tiên `~ SỬA` layer cũ thay vì tạo rác layer mới, `reply_vi` tự nhiên), `hybrid` (chạy phần màu/da/mask tự động + bật Tutorial Highlight cho phần kéo tay như Liquify `Shift+Ctrl+X`), `tutorial`, `project_action` (tạo/mở/xóa Project, đóng tab, khôi phục Snapshot, xuất PNG 100% chỉ bằng chat!), và `answer`.
   - Luật sắt Brand: `active_brand = None` mặc định; KHÔNG gợi ý brand, KHÔNG áp tone bất kỳ brand nào trừ khi người dùng chủ động yêu cầu rõ cho đúng Project đó.

2. ATTACH-TO-ACTIVE-DOCUMENT & CLIPBOARD PASTE (`studio_overlay_app.py`, `project_workspace.py`):
   - Nếu Photoshop 2024 đang mở sẵn ảnh thật (RAW/JPG/PSD) -> tự bám thẳng vào tài liệu đó, KHÔNG tự tạo tab trắng `1080x1080` đè lên.
   - Nếu Photoshop đang ở Trang chủ (chưa mở file) -> người dùng chỉ cần chat *"tạo project mới..."* hoặc dán/thả ảnh là AI tự tạo Project + mở vào Photoshop.
   - Thêm API `save_pasted_image(base64_data, mime_type)` lưu ảnh dán `Ctrl+V` thành PNG trong `projects/<TenProject>/inputs/` (hoặc staging chờ tạo Project) và lưu đường dẫn thumbnail vào `chat_history.json`.
   - Chạy `send_prompt` trên background thread và đẩy Live Progress Events theo thời gian thực xuống UI (không đơ giao diện).

3. THIẾT KẾ LẠI TOÀN BỘ `ps_studio/ui/index.html`:
   - Kích thước mặc định `460×760px` (nút `↔` mở rộng `660px`), neo gọn sát mép phải cạnh bảng Layers Photoshop, font `Segoe UI` `13.5px`, `line-height: 1.6`, render Markdown đẹp.
   - Zero-Clutter & Zero-Example: 0 slider `type="range"`, 0 nút Combo 1-Click, 0 nút gợi ý, **BỎ HẾT MỌI DÒNG VÍ DỤ** trong placeholder & khung chat (placeholder chỉ ghi `Nhập yêu cầu...`).
   - Hỗ trợ `Ctrl+V` dán ảnh trực tiếp vào `textarea` đa dòng tự giãn (2–6 dòng), hiện thumbnail ngay trên composer & trong bong bóng chat.
   - Hiển thị Live Thinking / Progress Card (pulse xanh `#00FF76`), box "Phân tích của AI" (gập/mở được), danh sách Layer (`+ MỚI` / `~ SỬA` / `= GIỮ`), giữ phím tắt `Ctrl+\`` và `Esc`.

4. DỌN SẠCH HOÀN TOÀN `projects/` (CLEAN SLATE):
   - Xóa toàn bộ thư mục project cũ/dang dở trong `D:\PhoToSop_AI_Studio\projects\` (giữ thư mục `projects/` sạch trống hoàn toàn) và đóng mọi tab cũ trên Photoshop 2024 để khi người dùng mở `PhoToSop_AI_Studio.exe` là ra Trang chủ Photoshop trống mới 100%, tự bắt đầu từ bức ảnh đầu tiên của mình.
   - KHÔNG chạm kho READ-ONLY (`knowledge/courses/`, `knowledge/skills/`, `knowledge/brands/`, `models/`, `.venv_onnx/`).

5. KIỂM CHỨNG THẬT BẰNG AI BRAIN THẬT (KHÔNG MOCK `use_remote_brain=False`!):
   - Viết & chạy `ps_studio/tests/test_v41_final_live.py` kiểm chứng thật trên Photoshop 2024:
     (a) `Zero-Clutter & Zero-Example UI Audit` (0 slider, 0 câu ví dụ `"VD:"`, có handler `paste` ảnh `Ctrl+V`),
     (b) Mở 1 ảnh tạm (sau đó dọn sạch) -> gọi AI Brain thật -> in rõ `thinking_vi`, `operations[]` thật (xác nhận 0 có `Brand_Tone_Polish` & 0 dính SafeDrive),
     (c) Test lệnh chat quản lý Project (*"tạo project mới..."* & *"xóa project này"*),
     (d) Dọn sạch `projects/` về trạng thái trống 100% sau khi test xong.
   - Báo cáo chi tiết kết quả thật để QC Gatekeeper nghiệm thu chốt bàn giao!
```
