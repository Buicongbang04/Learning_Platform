---
title: Thêm một ổ đĩa
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 12/basic/02
  - uv run pytest tracks/linux/modules/12-disks-boot/exercises/basic/02-them-dia -q
---

## Mục tiêu

Từ một đĩa trống tới một thư mục dùng được, và vẫn còn đó sau khi khởi động lại.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chia phân vùng.
2. Định dạng.
3. Gắn vào một thư mục.
4. Làm cho việc gắn sống qua khởi động lại.
5. Gỡ một đĩa đang bận.
6. Làm trọn từ đầu tới cuối.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chuỗi việc luôn là: phân vùng, định dạng, gắn, ghi vào `fstab`. Đĩa để tập là `/dev/vdb` và `/dev/vdc`. Bộ này dùng phần 2 và 3 của lý thuyết.
