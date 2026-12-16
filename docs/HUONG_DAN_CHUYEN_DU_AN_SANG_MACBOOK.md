# HƯỚNG DẪN CHUYỂN TOÀN BỘ DỰ ÁN `PHÓ TỐ SỐP AI STUDIO (V5.2)` SANG MACBOOK (macOS)

> **GitHub Repository (Public):** https://github.com/ChauNe123/PhoToSop_AI_Studio  
> **Phiên bản hiện tại:** `V5.2` (Fast & Exact Reference-Clone Engine — 100% Adobe Photoshop Native + `agy` CLI `gemini-4-neon-medium`)  
> **Mục đích tài liệu:** Dùng trực tiếp trên **MacBook (Apple Silicon M1/M2/M3/M4 hoặc Intel)** để clone dự án từ GitHub, cài môi trường và đưa cho AI Dev trên MacBook chuyển đổi mượt 100% từ Windows sang macOS.

---

## 1. BƯỚC 1 — CHUẨN BỊ MÔI TRƯỜNG TRÊN MACBOOK

### 1.1. Cài đặt phần mềm nền tảng
1. **Adobe Photoshop 2024 (hoặc 2025) cho macOS** (cài bản Local tại `/Applications/Adobe Photoshop 2024/`).
2. **Homebrew & Python 3.12+:** Mở Terminal trên MacBook và chạy:
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   brew install python@3.12 git
   ```
3. **Antigravity CLI (`agy`):** Cài đặt `agy` cho macOS, đăng nhập tài khoản Google AI Pro (`agy login`) và đặt biến môi trường mặc định trong `~/.zshrc`:
   ```bash
   echo 'export PS_STUDIO_AGY_MODEL="gemini-4-neon-medium"' >> ~/.zshrc
   source ~/.zshrc
   ```
4. **Cấp quyền hệ thống macOS (BẮT BUỘC để Python điều khiển Photoshop & Overlay):**
   - Vào **System Settings → Privacy & Security → Automation**: bật quyền cho **Terminal / Python** điều khiển **Adobe Photoshop 2024**.
   - Vào **System Settings → Privacy & Security → Accessibility**: bật quyền cho **Terminal / Python** (để bắt phím tắt toàn cục `⌘+\`` và đọc vị trí cửa sổ Photoshop).

---

## 2. BƯỚC 2 — KÉO TOÀN BỘ DỰ ÁN TỪ GITHUB & CÀI THƯ VIỆN

Mở Terminal trên MacBook và chạy:
```bash
cd ~/Documents
git clone https://github.com/ChauNe123/PhoToSop_AI_Studio.git
cd PhoToSop_AI_Studio

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install pywebview pillow numpy google-genai pynput pyobjc-framework-Cocoa
```

### Cài Font tiếng Việt chuẩn của dự án vào macOS
- Mở thư mục `assets/fonts/` trong Finder → chọn toàn bộ file `.ttf` (`FZ Poppins`, `BeVietnamPro`, `Anton`) → nhấp đúp để cài vào **Font Book** của macOS.

---

## 3. KIẾN TRÚC CHUYỂN ĐỔI WINDOWS → MACOS (ĐỂ AI DEV TRÊN MAC ĐỌC)

### 3.1. Phần GIỮ NGUYÊN 100% (Chạy đa nền tảng sẵn, KHÔNG cần sửa)
- Toàn bộ **ExtendScript JSX** bên trong `ps_studio/ps2024_bridge.py` (Photoshop trên Windows và macOS dùng chung 100% cùng một engine ExtendScript JSX & Action Manager!).
- Toàn bộ não AI, Đa Chặng Động, Lưới tọa độ `0.1..0.9`, Self-QC, quản lý Project:
  - `ps_studio/brain_provider.py` (`agy` CLI)
  - `ps_studio/design_planner.py`
  - `ps_studio/multistage_orchestrator.py`
  - `ps_studio/asset_folder_scanner.py` (cập nhật nhẹ regex nhận thêm đường dẫn `/Users/...` của macOS)
  - `ps_studio/project_workspace.py`, `ps_studio/brand_manager.py`, `ps_studio/knowledge_router.py`
  - `ps_studio/asset_generator.py`, `ps_studio/multi_asset_pipeline.py`, `ps_studio/photoshop_mcp_server.py`
  - `ps_studio/ui/index.html` (chạy trên `pywebview` Cocoa native của macOS)
  - Toàn bộ thư mục READ-ONLY `knowledge/`, `brands/`, `assets/fonts/`.

### 3.2. Đúng 4 chỗ đặc thù Windows cần chuyển sang macOS

| Module | Trên Windows (hiện tại) | Chuyển sang macOS (MacBook) |
| :--- | :--- | :--- |
| **1. `ps_studio/ps2024_bridge.py`** | Dùng `win32com.client.Dispatch("Photoshop.Application.180")` + `DoJavaScript()` | Thêm backend macOS (`sys.platform == "darwin"`): ghi JSX ra file tạm `/tmp/ps_studio_*.jsx` rồi gọi `osascript -e 'tell application "Adobe Photoshop 2024" to do javascript file "/tmp/..."'` (tự nhận Photoshop 2024 hoặc 2025). **Giữ nguyên 100% mã JSX bên trong!** |
| **2. `ps_studio/studio_overlay_app.py`** | Dùng `ctypes.windll.user32` cho phím tắt `Ctrl+\`` và `HWND` | Dùng `pywebview` (WebKit/Cocoa native trên macOS, `on_top=True`) + `pynput` cho phím tắt `Cmd+\`` (`⌘+\``) ẩn/hiện Overlay + nút pill `✦ AI`. |
| **3. `ps_studio/tutorial_overlay.py`** | Dùng Win32 `GetWindowRect` + `WS_EX_LAYERED / WS_EX_TRANSPARENT` | Dùng AppleScript `System Events` lấy tọa độ cửa sổ Photoshop trên macOS + cửa sổ highlight không chặn chuột (Cocoa `NSWindow` / `setIgnoresMouseEvents_(True)`). |
| **4. `launcher/`** | `PhoToSop_AI_Studio.exe` (C# Windows) | Tạo `launcher/launch_mac.command` (hoặc đóng gói `PhoToSop_AI_Studio.app`) mở `/Applications/Adobe Photoshop 2024/Adobe Photoshop 2024.app` + chạy `.venv/bin/python -m ps_studio.studio_overlay_app`, tự tắt Overlay khi đóng Photoshop. |

---

## 4. BƯỚC 3 — MASTER PROMPT GỬI AI DEV TRÊN MACBOOK (COPY DÁN CHẠY NGAY)

Sau khi đã `git clone` dự án về MacBook và mở bằng Antigravity / IDE trên Mac, hãy gửi nguyên khối prompt này cho AI Dev trên MacBook:

```text
Đọc kỹ file `HUONG_DAN_CHUYEN_DU_AN_SANG_MACBOOK.md` và `AGENTS.md`.
Hãy chuyển đổi (port) dự án `PhoToSop_AI_Studio` (V5.2) để chạy mượt 100% native trên macOS (MacBook) mà vẫn giữ nguyên khả năng tương thích Windows (`sys.platform == "darwin"` vs `"win32"`):

1. `ps_studio/ps2024_bridge.py`:
   - Bổ sung nhánh `sys.platform == "darwin"` dùng AppleScript (`osascript`) gọi `do javascript file` vào Adobe Photoshop đang cài trên máy (`/Applications/Adobe Photoshop 2024` hoặc `2025`).
   - Giữ nguyên 100% toàn bộ hệ thống ExtendScript JSX (`execute_batch`, `enforce_group_order`, `reorder_layer_in_group`, `transform_layer`, `create_gradient_fill`, `add_shape_layer`, `add_text`, `resolve_font_name`, `export_deliverables`, `remove_regions`, `select_subject_mask`).
2. `ps_studio/asset_folder_scanner.py`:
   - Bổ sung regex tự động nhận diện đường dẫn thư mục macOS (`/Users/...`, `~/...`, `/Volumes/...`) song song với đường dẫn Windows (`D:\...`).
3. `ps_studio/studio_overlay_app.py` & `ps_studio/tutorial_overlay.py`:
   - Tách toàn bộ lời gọi `ctypes.windll` / `win32gui` sang nhánh `win32`, bổ sung nhánh `darwin` dùng `pywebview` Cocoa (`on_top=True`), `pynput` cho phím tắt `Cmd+\``, và AppleScript `System Events` lấy vị trí cửa sổ Photoshop.
4. `ps_studio/brain_provider.py`:
   - Đảm bảo tìm được `agy` trên PATH macOS (`/usr/local/bin/agy`, `/opt/homebrew/bin/agy`, `~/.local/bin/agy`) và đọc API key qua macOS Keychain hoặc biến môi trường.
5. Tạo file khởi chạy nhanh `launch_mac.command` (`chmod +x`) ở thư mục gốc để nhấp đúp mở đồng thời Adobe Photoshop + AI Overlay trên MacBook.
6. Chạy kiểm thử live trên Adobe Photoshop macOS xác nhận: tạo document, dựng layer, `add_text` tiếng Việt, `transform_layer`, `enforce_group_order`, `reorder_layer_in_group`, `1x Cmd+Z` hoàn tác sạch và giữ nguyên 6 nguyên tắc sắt.
```

---

## 5. CHECKLIST NHANH KHI SANG MACBOOK
- [ ] Cài Adobe Photoshop 2024/2025 Local cho macOS.
- [ ] Cài Homebrew, Python 3.12+, `agy` CLI & đăng nhập `agy login`.
- [ ] `git clone https://github.com/ChauNe123/PhoToSop_AI_Studio.git`
- [ ] Cài font trong `assets/fonts/` vào Font Book.
- [ ] Cấp quyền Automation + Accessibility cho Terminal/Python.
- [ ] Dán **Master Prompt ở Mục 4** cho AI Dev trên MacBook chạy port & test live.
