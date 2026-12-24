---
title: Gửi tín hiệu
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 10/basic/02
  - uv run pytest tracks/linux/modules/10-processes/exercises/basic/02-tin-hieu -q
---

## Mục tiêu

Dừng một tiến trình đúng cách, bắt nó nạp lại cấu hình, tạm dừng và cho chạy tiếp.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Dừng mà để nó kịp lưu.
2. Dừng một tiến trình không chịu nghe.
3. Nạp lại cấu hình mà không khởi động lại.
4. Tạm dừng.
5. Cho chạy tiếp.
6. Dừng một nhóm theo tham số.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Trước khi gửi tín hiệu, chạy `pgrep` với đúng điều kiện đó để xem nó trúng ai. Bộ này dùng phần 3 của lý thuyết.
