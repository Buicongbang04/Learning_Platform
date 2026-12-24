---
title: Nối lệnh bằng pipe
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 04/basic/02
  - uv run pytest tracks/linux/modules/04-redirects-pipes/exercises/basic/02-pipe -q
---

## Mục tiêu

Trả lời câu hỏi về dữ liệu bằng cách ghép lệnh nhỏ, và biết khi nào một pipe thật sự thất bại.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đếm số dòng.
2. Đếm số giá trị khác nhau.
3. Tìm ba giá trị xuất hiện nhiều nhất.
4. Tìm số lớn thứ hai trong một dãy.
5. Lấy exit code của lệnh đứng đầu pipe.
6. Bật chế độ báo hỏng cho cả pipe.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Dựng pipe từng khúc: chạy lệnh đầu, nhìn kết quả, rồi thêm khúc sau. Bộ này dùng phần 3 và 4 của lý thuyết.
