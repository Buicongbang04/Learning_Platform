---
title: Máy chạy chậm, tìm thủ phạm
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 10/advanced/01
  - uv run pytest tracks/linux/modules/10-processes/exercises/advanced/01-may-cham -q
---

## Mục tiêu

Lần ra tiến trình gây chuyện trong nhiều tiến trình giống nhau, và xử lý mà không đụng tới phần còn lại.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Một trong sáu tiến trình cùng tên ngốn CPU.
2. Một tệp log phình to liên tục.
3. Chương trình không khởi động được vì cổng bị chiếm.
4. Tiến trình cứ dừng là sống lại.
5. Chương trình đứng chờ một cái khoá không ai giữ.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Tìm trước, xử lý sau: mỗi nhiệm vụ hãy ghi lại PID và bằng chứng rồi mới gửi tín hiệu. Đề chỉ nêu triệu chứng.
