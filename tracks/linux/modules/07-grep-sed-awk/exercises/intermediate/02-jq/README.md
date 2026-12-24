---
title: Đọc JSON bằng jq
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/intermediate/02
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/intermediate/02-jq -q
---

## Mục tiêu

Lấy, lọc, tính và sửa dữ liệu JSON từ dòng lệnh.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Lấy một trường của mọi phần tử.
2. Lọc phần tử theo điều kiện.
3. Đổi JSON thành CSV.
4. Đếm trên log JSON mỗi dòng một đối tượng.
5. Sửa một giá trị trong tệp cấu hình.
6. Tính tổng ở dữ liệu lồng nhau.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Bắt đầu bằng `jq . tệp` để xem cấu trúc, rồi đi vào từng tầng. Bộ này dùng phần 6 của lý thuyết.
