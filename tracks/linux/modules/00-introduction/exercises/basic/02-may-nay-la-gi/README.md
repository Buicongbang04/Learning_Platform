---
title: Máy này là gì
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 00/basic/02
  - uv run pytest tracks/linux/modules/00-introduction/exercises/basic/02-may-nay-la-gi -q
---

## Mục tiêu

Vào một máy lạ và trả lời được: bản phân phối nào, kernel nào, tôi là ai, lệnh tôi gõ nằm ở đâu.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc thông tin bản phân phối.
2. Hỏi `uname` đúng thứ cần biết.
3. Tìm hiểu tài khoản đang dùng.
4. Đoán máy khác cài phần mềm bằng gì qua `os-release`.
5. Tìm tệp chương trình của một lệnh.
6. Nhận ra lệnh nằm sẵn trong Bash.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 1 và 5 của lý thuyết.
