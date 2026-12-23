---
title: Đọc log bằng journalctl
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 11/basic/02
  - uv run pytest tracks/linux/modules/11-services-packages/exercises/basic/02-journalctl -q
---

## Mục tiêu

Lọc đúng phần log cần xem theo dịch vụ, mức, thời gian và lần khởi động.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm mã lỗi trong log của một dịch vụ.
2. Đếm lỗi theo mức nghiêm trọng.
3. Xem log trong một khoảng giờ.
4. Xem log của lần khởi động trước.
5. Giới hạn dung lượng log.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Thêm `--no-pager` khi muốn in thẳng ra màn hình, `-o cat` khi chỉ cần nội dung. Bộ này dùng phần 3 của lý thuyết.
