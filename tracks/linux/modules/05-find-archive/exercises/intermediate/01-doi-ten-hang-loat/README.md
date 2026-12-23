---
title: Đổi tên hàng loạt
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 05/intermediate/01
  - uv run pytest tracks/linux/modules/05-find-archive/exercises/intermediate/01-doi-ten-hang-loat -q
---

## Mục tiêu

Đổi tên hàng trăm tệp theo quy luật bằng một dòng lệnh, không mất tệp nào.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 7 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đổi đuôi.
2. Bỏ phần thừa ở đầu tên.
3. Thay dấu cách.
4. Đổi sang chữ thường.
5. Thêm số 0 để xếp đúng thứ tự.
6. Đổi tên mà không đè lên tệp khác.
7. Đổi tên ở mọi tầng.

## Tiêu chí đạt

- Cả 7 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Thay `mv` bằng `echo mv` để xem trước các lệnh sẽ chạy. Lỡ tay thì `redo`. Bộ này dùng phần 4 của lý thuyết.
