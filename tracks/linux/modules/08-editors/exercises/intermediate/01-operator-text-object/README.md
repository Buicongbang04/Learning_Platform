---
title: "Vim: động từ và danh từ"
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/intermediate/01
  - uv run pytest tracks/linux/modules/08-editors/exercises/intermediate/01-operator-text-object -q
---

## Mục tiêu

Ghép động từ (xoá, đổi, chép) với vật thể (từ, trong nháy, đoạn) để mỗi lần sửa chỉ tốn vài phím.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đổi chữ trong nháy kép.
2. Xoá phần trong ngoặc.
3. Xoá một từ thừa.
4. Xoá trọn một đoạn.
5. Đổi nội dung thẻ HTML.
6. Lặp lại một lần sửa trên nhiều dòng.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Vim, không có Nano và `sed`. Lỡ tay trong Vim thì bấm `Esc` rồi `u` để hoàn tác; rối quá thì `Esc`, `:q!` để thoát không lưu, hoặc `redo` để làm lại. Bộ này dùng phần 4 của lý thuyết.
