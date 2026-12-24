---
title: Đổi ký tự và ghép cột
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 06/basic/03
  - uv run pytest tracks/linux/modules/06-text-processing/exercises/basic/03-tr-paste -q
---

## Mục tiêu

Làm sạch ký tự lạ trong tệp, đổi dạng dữ liệu, ghép nhiều tệp thành một.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 7 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Bỏ ký tự xuống dòng kiểu Windows.
2. Đổi sang chữ hoa.
3. Biến dữ liệu canh cột thành CSV.
4. Ghép hai tệp thành hai cột.
5. Gộp nhiều dòng thành một dòng.
6. Đổi Tab thành dấu cách.
7. Tìm từ xuất hiện nhiều nhất.

## Tiêu chí đạt

- Cả 7 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`tr` không nhận tên tệp, chỉ đọc stdin: `tr ... < tệp`. Bộ này dùng phần 4 của lý thuyết.
