---
title: Tìm tệp bằng find
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 05/basic/01
  - uv run pytest tracks/linux/modules/05-find-archive/exercises/basic/01-find -q
---

## Mục tiêu

Tìm đúng tệp theo tên, loại, cỡ và thời gian, dù nó nằm sâu tới đâu.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm theo đuôi tệp, không phân biệt hoa thường.
2. Chỉ lấy thư mục.
3. Tìm tệp lớn hơn một cỡ cho trước.
4. Tìm tệp vừa sửa gần đây.
5. Kết hợp nhiều điều kiện và loại trừ một thư mục.
6. Chỉ nhìn ở tầng đầu tiên.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chạy `find` cho nó in ra màn hình trước, thấy đúng rồi mới chuyển hướng vào tệp. Bộ này dùng phần 1 và 2 của lý thuyết.
