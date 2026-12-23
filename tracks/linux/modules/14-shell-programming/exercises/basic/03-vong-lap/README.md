---
title: Vòng lặp
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/basic/03
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/basic/03-vong-lap -q
---

## Mục tiêu

Làm một việc cho nhiều tệp, nhiều dòng, nhiều lần.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đi qua mọi tệp trong một thư mục.
2. Đọc dữ liệu từng dòng.
3. Thử lại một lệnh tới khi được.
4. Tạo mười hai thư mục, chạy lại không hỏng.
5. Chờ một tệp xuất hiện.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`for` cho danh sách đã biết, `while read` cho từng dòng, `until` cho tới khi được. Script lặp mãi không dừng thì bấm Ctrl-C. Bộ này dùng phần 3 của lý thuyết.
