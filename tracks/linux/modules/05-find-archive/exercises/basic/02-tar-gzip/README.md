---
title: Đóng gói và nén
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 05/basic/02
  - uv run pytest tracks/linux/modules/05-find-archive/exercises/basic/02-tar-gzip -q
---

## Mục tiêu

Đóng gói, xem và mở gói `tar` mà không làm bừa bộn thư mục đang đứng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đóng gói một thư mục.
2. Đếm tệp trong gói mà không mở nó.
3. Mở gói vào đúng chỗ.
4. Lấy lại một tệp duy nhất.
5. Đóng gói nhưng bỏ qua vài thứ.
6. Nén từng tệp và tạo gói zip.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Nhớ ba chữ đầu: `c` tạo, `t` xem, `x` mở; `f` luôn đi kèm tên gói. Bộ này dùng phần 5 của lý thuyết.
