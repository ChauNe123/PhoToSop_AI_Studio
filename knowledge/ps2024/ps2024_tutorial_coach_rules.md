# Quy Chuẩn Chế Độ Interactive Tutorial Coach (Highlight Xuyên Chuột)

> **Mục đích:** Khi người dùng yêu cầu *"Chỉ tao tự chỉnh..."*, *"Hướng dẫn làm bước này..."*, AI chuyển sang chế độ **Tutorial Highlight xuyên chuột** (`WS_EX_TRANSPARENT`) — ngắn gọn, trực quan cho người chưa rành Photoshop, không nhồi chữ dài dòng.

---

## 1. CẤU TRÚC BẮT BUỘC CỦA MỘT GIÁO ÁN TUTORIAL (3–5 BƯỚC)

Mỗi bài hướng dẫn chỉ gồm **3 đến 5 bước ngắn**. Mỗi bước bắt buộc có đủ 5 trường JSON:

```json
{
  "step_index": 1,
  "title": "Chọn cọ Brush mềm để vẽ bóng tiếp xúc",
  "instruction": "Nhấn phím B để chọn cọ Brush. Chỉnh Hardness 0%, Flow 15% rồi quét nhẹ dưới chân vật thể.",
  "shortcut": "B",
  "tool_id": "paintbrushTool",
  "ui_region": "toolbar_left",
  "params_hint": "Hardness: 0% | Opacity: 100% | Flow: 15% | Màu: Đen #000000",
  "aesthetic_goal": "Tạo bóng bám nền tự nhiên để vật thể không bị cảm giác bay lơ lửng.",
  "auto_check": {
    "type": "tool_selected",
    "expected_tool_id": "paintbrushTool"
  },
  "can_ai_do_it": true
}
```

---

## 2. LUẬT VIẾT NỘI DUNG CHO NGƯỜI MỚI

1. **Mỗi bước chỉ đúng 1 hành động — tối đa 2 dòng chữ.**
2. **Luôn ghi rõ `[Phím tắt]`** (khớp với `ps2024_shortcuts_and_ui_map.json`) để người dùng nhớ thói quen chuyên nghiệp.
3. **Luôn có `[Thông số gợi ý]`** cụ thể (con số %/px rõ ràng, không nói chung chung "chỉnh vừa mắt").
4. **Luôn có `[Mục đích thẩm mỹ]`** 1 câu ngắn để người dùng hiểu *tại sao* làm vậy.
5. **Luôn gắn `[Tiêu chí Auto-Check]`** đọc qua COM (`tool_selected`, `layer_added`, `opacity_changed`, `mask_added`, `manual_confirm`) để Overlay tự tích xanh `✓` khi người dùng thao tác đúng.
6. **Luôn hỗ trợ `can_ai_do_it: true`** để nếu người dùng bận hoặc thấy khó có thể nhắn *"AI làm hộ bước này"* là hệ thống chạy thẳng Action Manager giúp ngay.
