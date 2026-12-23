---
title: "Vim: thay hàng loạt, cột và macro"
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/intermediate/02
  - uv run pytest tracks/linux/modules/08-editors/exercises/intermediate/02-tim-thay-macro -q
---

## Mục tiêu

Sửa hàng chục dòng cùng một kiểu mà không lặp lại bằng tay.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Thay trong một khoảng dòng.
2. Xoá mọi dòng khớp mẫu.
3. Chú thích một khối bằng cách chọn theo cột.
4. Biến danh sách thành JSON bằng macro.
5. Xếp thứ tự một khoảng dòng.
6. Đánh số tăng dần.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Vim, không có Nano và `sed`. Lỡ tay trong Vim thì bấm `Esc` rồi `u` để hoàn tác; rối quá thì `Esc`, `:q!` để thoát không lưu, hoặc `redo` để làm lại. Bộ này dùng phần 5 của lý thuyết.
