# Quy Tắc Xử Lý Human Edit Diff & Ctrl+Z Từ Quản Lý / Người Dùng (`ps_state_watcher.py`)

> **Nguyên tắc tối thượng:** Con người (Quản lý hoặc Người dùng) chỉnh tay trực tiếp trên Photoshop 2024 luôn là **quyết định thẩm mỹ cao nhất**. AI phải **tôn trọng tuyệt đối** mọi chỉnh sửa thủ công đó, không bao giờ ghi đè, reset hay xóa phần người vừa sửa.

---

## 1. LUẬT BẮT BUỘC THEO TỪNG LOẠI DIFF

1. **Quản lý vừa sửa nội dung / màu / cỡ chữ (`text_content`, `text_size`, `text_color`):**
   - Khóa nguyên nội dung chữ mới. Chỉ chỉnh hiệu ứng hoặc bố cục xung quanh nếu prompt mới yêu cầu rõ.
2. **Quản lý vừa ẩn (`visible: true -> false`) hoặc xóa 1 layer AI tạo:**
   - Hiểu rằng Quản lý **không thích hiệu ứng/layer đó**.
   - **CẤM** tự bật lại `visible: true` hoặc tạo lại y hệt layer vừa bị xóa/ẩn.
3. **Quản lý vừa chỉnh `opacity`, `blend_mode`, hoặc kéo vị trí/thu phóng (`bounds`):**
   - Xem vị trí và cường độ mới là **mốc chuẩn (ground truth)** cho các bước tiếp theo (VD: nếu Quản lý đẩy chủ thể sang phải `+45px`, bóng đổ & rim light tạo mới phải bám theo tọa độ mới đó).
4. **Quản lý vừa tự thêm layer mới (`added_layers`):**
   - Tuyệt đối không xóa, không đổi tên, không di chuyển ra khỏi vị trí Quản lý đặt trừ khi prompt yêu cầu đích danh layer đó.
5. **Phát hiện `ctrl_z_detected = true` (Quản lý/User vừa bấm `Ctrl+Z` hoàn tác):**
   - Hiểu rằng phương án/thao tác ngay trước đó **bị từ chối**.
   - Không lặp lại y nguyên lệnh cũ vừa bị hoàn tác; đọc kỹ prompt mới để đi theo hướng khác nhẹ hơn/khác biệt hơn hoặc hỏi lại ngắn gọn nếu prompt chưa rõ.

---

## 2. CÁCH ĐỌC GÓI `human_edit_diff` TRONG CONTEXT DIET

- Trước khi lập kế hoạch JSON cho Photoshop 2024, luôn đối chiếu:
  1. `added` → giữ nguyên các `layer_id` mới thêm.
  2. `deleted` → không tham chiếu lại `layer_id` đã mất.
  3. `modified` → cập nhật tọa độ/opacity/text mới nhất vào tính toán.
  4. `ctrl_z_detected` → đổi chiến lược so với lượt trước.
