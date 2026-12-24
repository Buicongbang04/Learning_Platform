---
title: "Vim: tới đúng chỗ cho nhanh"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/basic/02
  - uv run pytest tracks/linux/modules/08-editors/exercises/basic/02-vim-di-chuyen -q
---

## Mục tiêu

Đi thẳng tới chỗ cần sửa trong một tệp dài thay vì bấm mũi tên hàng trăm lần.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Sửa ở một số dòng cho trước.
2. Tìm một từ và thay nó.
3. Thêm vào cuối tệp.
4. Xoá từ một chỗ tới hết tệp.
5. Xoá trọn một hàm.
6. Sửa đúng lần xuất hiện thứ ba.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Vim, không có Nano và `sed`. Lỡ tay trong Vim thì bấm `Esc` rồi `u` để hoàn tác; rối quá thì `Esc`, `:q!` để thoát không lưu, hoặc `redo` để làm lại. Bộ này dùng phần 3 của lý thuyết.
