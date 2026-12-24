---
title: Chuyển hướng dữ liệu vào và ra
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 04/basic/01
  - uv run pytest tracks/linux/modules/04-redirects-pipes/exercises/basic/01-chuyen-huong -q
---

## Mục tiêu

Đưa kết quả và thông báo lỗi tới đúng nơi bạn muốn, và cho lệnh đọc dữ liệu từ tệp.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Gom kết quả của nhiều lần chạy vào một tệp.
2. Tách kết quả và lỗi ra hai tệp.
3. Gộp cả hai vào một tệp.
4. Bỏ lỗi mà không lưu ở đâu.
5. Cho chương trình đọc từ tệp thay vì bàn phím.
6. Chỉ giữ lại thông báo lỗi.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 1 và 2 của lý thuyết. Chạy lệnh trần một lần trước để xem nó in gì.
