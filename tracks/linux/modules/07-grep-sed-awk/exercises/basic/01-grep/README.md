---
title: Tìm bằng grep
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/basic/01
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/basic/01-grep -q
---

## Mục tiêu

Lọc đúng dòng, đúng phần của dòng, đúng tệp bằng biểu thức chính quy.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đếm dòng ở đúng một mức log.
2. Bỏ dòng trống và dòng chú thích.
3. Rút số điện thoại khỏi văn bản.
4. Lấy dòng lỗi kèm vài dòng sau nó.
5. Tìm tệp chứa cả hai chữ.
6. Lọc theo cách kết thúc của dòng.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chạy `grep` cho hiện ra màn hình trước, xem nó có trúng dòng không mong muốn không. Bộ này dùng phần 1 và 2 của lý thuyết.
