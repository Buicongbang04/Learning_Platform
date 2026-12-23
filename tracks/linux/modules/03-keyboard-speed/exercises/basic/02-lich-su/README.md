---
title: Dùng lại lịch sử lệnh
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 03/basic/02
  - uv run pytest tracks/linux/modules/03-keyboard-speed/exercises/basic/02-lich-su -q
---

## Mục tiêu

Tìm và chạy lại lệnh cũ, lấy lại tham số của lệnh trước, và biết cách giữ bí mật khỏi lịch sử.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm một lệnh giữa hai trăm lệnh cũ.
2. Chạy lại lệnh theo số.
3. Thêm `sudo` cho lệnh vừa bị từ chối.
4. Dùng lại tham số cuối.
5. Đổi một chữ rồi chạy lại.
6. Chạy lệnh chứa khoá mà không để lại dấu vết.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Lịch sử của phòng tập được dựng sẵn, và sáu lệnh như `check`, `hint` không ghi vào đó, nên `!!` luôn là lệnh thật cuối cùng. Bộ này dùng phần 2 của lý thuyết.
