---
title: Chạy nền và chạy trước
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 10/basic/03
  - uv run pytest tracks/linux/modules/10-processes/exercises/basic/03-nen-va-truoc -q
---

## Mục tiêu

Để một việc dài chạy nền, đưa nó qua lại, và giữ nó sống sau khi đóng terminal.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chạy một việc dài mà không mất dấu nhắc.
2. Trả lời câu hỏi của chương trình rồi đưa nó ra nền.
3. Dừng đúng một trong ba việc đang chạy nền.
4. Giữ một chương trình sống sau khi đóng terminal.
5. Chờ nhiều việc cùng xong.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`jobs -l` liệt kê những việc shell này đang quản lý. Bộ này dùng phần 4 của lý thuyết.
