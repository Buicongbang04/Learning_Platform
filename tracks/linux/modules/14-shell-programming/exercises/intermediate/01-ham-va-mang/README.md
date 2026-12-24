---
title: Hàm, mảng, tuỳ chọn và dọn dẹp
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/intermediate/01
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/intermediate/01-ham-va-mang -q
---

## Mục tiêu

Chia script thành phần dùng lại được, giữ danh sách trong mảng, nhận tuỳ chọn như lệnh thật, và luôn dọn sạch phía sau.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Viết một hàm dùng chung mà không làm bẩn shell.
2. Gom tham số vào mảng rồi gọi lệnh một lần.
3. Tra bảng giá bằng mảng kết hợp.
4. Nhận tuỳ chọn bằng getopts.
5. Xoá tệp tạm dù script kết thúc cách nào.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`help local`, `help declare`, `help getopts`, `help trap` có sẵn trong Bash. Bộ này dùng phần 4 của lý thuyết.
