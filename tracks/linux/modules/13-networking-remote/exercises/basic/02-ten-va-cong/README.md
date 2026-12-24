---
title: Tên máy và cổng
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/basic/02
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/basic/02-ten-va-cong -q
---

## Mục tiêu

Từ một cái tên tới một địa chỉ, từ một địa chỉ tới đúng chương trình đang nghe.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 7 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đặt tên cho một máy.
2. Hỏi thẳng máy chủ DNS.
3. Chỉ cho máy nơi hỏi tên.
4. Sửa một cái tên trỏ sai chỗ.
5. Tìm những cổng mà máy khác vào được.
6. Tìm chương trình đang giữ một cổng.
7. Phân biệt cổng đóng và cổng bị chặn.

## Tiêu chí đạt

- Cả 7 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Máy tìm tên trong `/etc/hosts` trước, rồi mới hỏi DNS. `getent hosts TÊN` cho biết kết quả cuối cùng, `dig` chỉ hỏi DNS. Bộ này dùng phần 2 của lý thuyết.
