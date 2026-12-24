---
title: "Vim: sửa được và thoát ra được"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/basic/01
  - uv run pytest tracks/linux/modules/08-editors/exercises/basic/01-vim-song-sot -q
---

## Mục tiêu

Mở tệp bằng Vim, thêm chữ, xoá dòng, lưu và thoát mà không hoảng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Viết thêm vào cuối một dòng.
2. Thêm một dòng mới.
3. Xoá vài dòng.
4. Tạo một tệp mới.
5. Đổi chỗ hai dòng.
6. Nhân một dòng thành nhiều dòng.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Vim, không có Nano và `sed`. Lỡ tay trong Vim thì bấm `Esc` rồi `u` để hoàn tác; rối quá thì `Esc`, `:q!` để thoát không lưu, hoặc `redo` để làm lại. Đang bật bộ gõ tiếng Việt thì tắt nó sau khi bấm `Esc`: ở chế độ Normal, `dd` sẽ thành `đ` và `:wq` thành `:ưq`. Bộ này dùng phần 1 và 2 của lý thuyết.
