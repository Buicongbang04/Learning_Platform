---
title: "Swap: chỗ dự phòng cho RAM"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 12/basic/03
  - uv run pytest tracks/linux/modules/12-disks-boot/exercises/basic/03-swap -q
---

## Mục tiêu

Thêm, gỡ và điều chỉnh swap.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tạo một tệp swap và bật nó.
2. Làm cho swap sống qua khởi động lại.
3. Dùng cả một đĩa làm swap.
4. Bỏ hẳn swap cũ.
5. Chỉnh mức độ dùng swap.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`sudo swapon --show` và `free -h` cho xem swap đang dùng. Bộ này dùng phần 4 của lý thuyết.
