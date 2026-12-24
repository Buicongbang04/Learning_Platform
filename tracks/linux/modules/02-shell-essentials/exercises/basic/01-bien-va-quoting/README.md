---
title: Biến và dấu nháy
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/basic/01
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/basic/01-bien-va-quoting -q
---

## Mục tiêu

Đặt biến, đưa biến cho chương trình con, và chọn đúng loại nháy để lệnh nhận đúng thứ bạn muốn.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đặt một biến có dấu cách trong giá trị.
2. Đưa biến cho một chương trình khác đọc.
3. Ghi một dòng chứa toàn ký tự đặc biệt.
4. Đặt tên tệp theo ngày hôm nay, lấy từ `date`.
5. Dùng biến ở giữa một cái tên.
6. Dùng biến chứa đường dẫn có dấu cách.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 1–3 của lý thuyết. Nghi ngờ thì `printf '[%s]\n'` để xem lệnh nhận những tham số nào.
