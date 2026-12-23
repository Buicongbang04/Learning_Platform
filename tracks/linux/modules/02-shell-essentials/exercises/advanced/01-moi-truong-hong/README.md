---
title: Môi trường shell bị hỏng
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/advanced/01
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/advanced/01-moi-truong-hong -q
---

## Mục tiêu

Nhận một tài khoản mà cấu hình shell đã bị sửa hỏng, tìm đúng nguyên nhân và chữa tận gốc.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Một lệnh quen thuộc làm sai việc của nó.
2. Nhiều lệnh biến mất trong shell mới.
3. Shell mới vừa mở đã đóng.
4. Một chương trình báo lỗi vì biến môi trường.
5. `PATH` đầy mục trùng và mục chết.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Shell bạn đang ngồi vẫn lành; cái hỏng là **shell mở sau này**. Gõ `bash` để thấy lỗi, `exit` để quay lại. `check` cũng thử bằng cách mở shell mới, nên phải sửa trong tệp cấu hình.
