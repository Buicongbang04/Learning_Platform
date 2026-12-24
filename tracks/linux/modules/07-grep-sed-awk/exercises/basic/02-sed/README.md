---
title: Sửa hàng loạt bằng sed
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/basic/02
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/basic/02-sed -q
---

## Mục tiêu

Thay chữ, xoá dòng, đổi dạng dữ liệu trong tệp mà không cần mở trình soạn thảo.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Thay một tên miền ở mọi chỗ.
2. Xoá một khối dòng.
3. Sửa giá trị của đúng một khoá.
4. Đổi dạng ngày.
5. Thay đường dẫn và giữ bản cũ.
6. Lấy phần nằm giữa hai mốc.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chạy `sed` không có `-i` trước để xem kết quả trên màn hình, đúng rồi mới thêm `-i`. Bộ này dùng phần 3 của lý thuyết.
