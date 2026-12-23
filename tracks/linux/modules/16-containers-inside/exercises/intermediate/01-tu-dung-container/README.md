---
title: Tự dựng một container
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 16/intermediate/01
  - uv run pytest tracks/linux/modules/16-containers-inside/exercises/intermediate/01-tu-dung-container -q
---

## Mục tiêu

Ghép từng mảnh mà Docker ghép hộ bạn: một hệ thống tệp, một lớp ghi, một thế giới tiến trình riêng, một sợi dây mạng, một cổng mở ra ngoài.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Cho chroot chạy được với một hệ thống tệp thiếu mảnh.
2. Phủ một lớp ghi lên hệ thống tệp gốc.
3. Chạy một tiến trình là số 1 trong thế giới của nó.
4. Nối container với máy bằng một cặp card ảo.
5. Mở một cổng của container ra bên ngoài.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Mỗi nhiệm vụ là một mảnh, và máy đã có sẵn những mảnh trước đó. Bộ này dùng phần 4 của lý thuyết.
