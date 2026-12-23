---
title: Điều kiện
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/basic/02
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/basic/02-dieu-kien -q
---

## Mục tiêu

Cho script tự quyết định theo tệp, theo số, theo chữ và theo kết quả của lệnh khác.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Phân biệt tệp, thư mục và thứ không tồn tại.
2. Xếp loại theo số, và từ chối đầu vào sai.
3. Viết lệnh con kiểu start, stop, status.
4. Dùng mã thoát của một lệnh khác.
5. Kiểm tra một ngày có đúng không.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`help test` liệt kê mọi phép thử của `[ ]`, `help [[` cho `[[ ]]`. Bộ này dùng phần 2 của lý thuyết.
