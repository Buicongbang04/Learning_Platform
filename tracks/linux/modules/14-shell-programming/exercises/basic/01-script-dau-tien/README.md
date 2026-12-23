---
title: Script đầu tiên
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/basic/01
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/basic/01-script-dau-tien -q
---

## Mục tiêu

Biến vài dòng lệnh thành một chương trình nhỏ nhận tham số và báo kết quả đàng hoàng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Viết script nhận một tham số.
2. Tính toán với hai tham số.
3. Dùng giá trị mặc định.
4. Tách đường dẫn thành từng phần.
5. Xử lý bao nhiêu tham số cũng được.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Viết bằng `nano TÊN.sh` hoặc `vim TÊN.sh`, cho chạy được bằng `chmod +x`, rồi chạy `./TÊN.sh`. Bộ chấm chạy script của bạn với nhiều đầu vào khác nhau, kể cả tên có dấu cách. Bộ này dùng phần 1 của lý thuyết.
