---
title: Dọn một tệp cấu hình dài
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/advanced/01
  - uv run pytest tracks/linux/modules/08-editors/exercises/advanced/01-don-cau-hinh -q
---

## Mục tiêu

Tự chọn cách sửa nhanh nhất cho một tệp cấu hình 200 dòng do nhiều người để lại.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chuyển cả một mục lên trước mục khác.
2. Đổi địa chỉ máy chủ, trừ trong một mục.
3. Dọn chú thích cũ và dòng trống thừa.
4. Canh lại cách viết của mọi khoá.
5. Chèn nội dung của một tệp khác vào đúng chỗ.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Vim, không có Nano và `sed`. Lỡ tay trong Vim thì bấm `Esc` rồi `u` để hoàn tác; rối quá thì `Esc`, `:q!` để thoát không lưu, hoặc `redo` để làm lại. Đề chỉ nêu kết quả. Trước khi sửa, tự hỏi: việc này là một động tác, một lệnh `:`, hay một macro?
