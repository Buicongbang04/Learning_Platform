---
title: Thuần hoá một chương trình ồn ào
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 04/advanced/01
  - uv run pytest tracks/linux/modules/04-redirects-pipes/exercises/advanced/01-chuong-trinh-on-ao -q
---

## Mục tiêu

Lấy đúng thứ cần từ một chương trình in lẫn dữ liệu, cảnh báo và lỗi, đồng thời giữ được exit code của nó.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tách dữ liệu, lỗi, và bỏ cảnh báo.
2. Tìm lỗi lặp lại nhiều nhất.
3. Lưu đầy đủ và đếm lỗi trong một lần chạy.
4. Viết script ghi nhật ký mà không nuốt mất exit code.
5. Viết script chỉ lên tiếng khi lệnh thất bại.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chạy `may-in` một lần để xem nó in gì, rồi `redo` trước khi làm thật ở những nhiệm vụ giới hạn số lần chạy. Hai nhiệm vụ cuối cần tạo tệp script; dùng `nano` hoặc here-doc.
