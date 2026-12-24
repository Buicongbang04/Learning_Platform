---
title: Đọc lỗi rồi sửa
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 00/intermediate/01
  - uv run pytest tracks/linux/modules/00-introduction/exercises/intermediate/01-doc-loi -q
---

## Mục tiêu

Gặp thông báo lỗi thì đọc và hiểu nó, thay vì gõ lại rồi hy vọng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Lệnh gõ sai tên.
2. Đường dẫn không tồn tại vì tên tệp thật hơi khác.
3. Thiếu dấu cách.
4. Đưa thư mục cho lệnh cần tệp.
5. Tuỳ chọn không có thật.
6. Không đủ quyền đọc.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Mỗi nhiệm vụ đưa sẵn một lệnh hỏng. Hãy chạy nó trước để thấy lỗi. Bộ này dùng phần 4 của lý thuyết.
