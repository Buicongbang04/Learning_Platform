---
title: Máy chậm, dịch vụ hụt hơi
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 15/intermediate/01
  - uv run pytest tracks/linux/modules/15-server-review-troubleshooting/exercises/intermediate/01-may-cham -q
---

## Mục tiêu

CPU, RAM, đĩa và số tệp được mở: tìm ra thứ nào đang thiếu, và vì sao.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm vì sao một dịch vụ bị giết mà không kịp ghi log.
2. Chữa lỗi Too many open files.
3. Tìm tiến trình đang ghi đĩa nhiều nhất.
4. Tìm vì sao dịch vụ chậm trong khi máy đang rảnh.
5. Tìm xem một chương trình đang chờ gì.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Trước khi đổi gì, tìm bằng chứng: `journalctl`, `systemctl show`, `pidstat`, `/proc/PID`. Bộ này dùng phần 3 của lý thuyết.
