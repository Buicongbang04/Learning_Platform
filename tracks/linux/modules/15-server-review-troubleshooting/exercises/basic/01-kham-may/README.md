---
title: Khám một máy lạ
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 15/basic/01
  - uv run pytest tracks/linux/modules/15-server-review-troubleshooting/exercises/basic/01-kham-may -q
---

## Mục tiêu

Năm phút đầu trên một máy chưa từng thấy: nó sống bao lâu, còn bao nhiêu sức, ai đang ở trong, và có gì lạ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đếm số lần máy khởi động lại.
2. Biết RAM còn dùng được bao nhiêu.
3. Biết ai đang đăng nhập, từ đâu.
4. Tìm một chương trình lạ đang nghe mạng.
5. Tìm gói phần mềm vừa đổi trước sự cố.
6. Viết bản tóm tắt tình trạng máy.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chỉ xem, chưa sửa gì. Bộ này dùng phần 1 của lý thuyết.
