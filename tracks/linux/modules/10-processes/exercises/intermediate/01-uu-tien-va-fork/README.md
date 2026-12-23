---
title: Độ ưu tiên và cây tiến trình
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 10/intermediate/01
  - uv run pytest tracks/linux/modules/10-processes/exercises/intermediate/01-uu-tien-va-fork -q
---

## Mục tiêu

Nhường CPU cho việc quan trọng, và hiểu điều gì xảy ra với tiến trình con khi cha chết.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chạy một việc nặng ở độ ưu tiên thấp.
2. Hạ ưu tiên của việc đang chạy, kể cả các con của nó.
3. Dừng cả một nhóm tiến trình.
4. Tìm những tiến trình mồ côi.
5. Dọn một zombie.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`ps -ef --forest` hoặc `pstree -p` cho thấy ai là con của ai. Bộ này dùng phần 1 và 5 của lý thuyết.
