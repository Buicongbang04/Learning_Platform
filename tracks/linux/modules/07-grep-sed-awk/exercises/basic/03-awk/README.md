---
title: Tính toán trên cột bằng awk
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/basic/03
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/basic/03-awk -q
---

## Mục tiêu

Chọn cột, lọc theo giá trị và tính tổng, trung bình ngay trên dòng lệnh.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đảo thứ tự cột.
2. Lọc dòng theo giá trị số.
3. Tính tổng tiền.
4. Tính trung bình.
5. Lấy cột cuối của dòng dài ngắn khác nhau.
6. Tìm dòng thiếu cột.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Bọc chương trình `awk` trong nháy đơn để shell không thay `$1`. Bộ này dùng phần 4 của lý thuyết.
