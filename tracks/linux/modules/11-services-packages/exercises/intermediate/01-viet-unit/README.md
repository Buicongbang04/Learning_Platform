---
title: Viết unit của riêng bạn
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 11/intermediate/01
  - uv run pytest tracks/linux/modules/11-services-packages/exercises/intermediate/01-viet-unit -q
---

## Mục tiêu

Biến một chương trình thành dịch vụ có user riêng, tự lên lại khi hỏng, và chạy việc định kỳ bằng timer.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Viết một unit từ đầu.
2. Cho dịch vụ tự lên lại.
3. Đưa cấu hình vào bằng biến môi trường.
4. Chỉnh dịch vụ có sẵn mà không sửa tệp của nó.
5. Chạy một việc mỗi ngày.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Sau mỗi lần sửa tệp unit: `sudo systemctl daemon-reload`, rồi khởi động lại dịch vụ. `systemd-analyze verify TỆP` kiểm cú pháp. Bộ này dùng phần 4 của lý thuyết.
