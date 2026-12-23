---
title: "Nano: sửa nhanh một tệp cấu hình"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 08/basic/03
  - uv run pytest tracks/linux/modules/08-editors/exercises/basic/03-nano -q
---

## Mục tiêu

Dùng Nano thành thạo cho những lần sửa nhỏ, không cần chuột.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Sửa một giá trị rồi lưu.
2. Tìm và sửa trong tệp dài.
3. Thay mọi chỗ cùng lúc.
4. Chuyển một khối dòng đi chỗ khác.
5. Tới thẳng một số dòng.
6. Lưu bản đã sửa thành tệp khác.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng của bộ này chỉ có Nano. Hai dòng cuối màn hình liệt kê phím tắt: `^` là Ctrl, `M-` là Alt. Bộ này dùng phần 6 của lý thuyết.
