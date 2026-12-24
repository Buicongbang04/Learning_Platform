---
title: Cấu hình shell bằng .bashrc
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/intermediate/01
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/intermediate/01-bashrc -q
---

## Mục tiêu

Ghi cấu hình để dùng lâu dài, hiểu tệp nào được đọc lúc nào, và sửa được tệp khởi động bị hỏng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đặt một biến môi trường cho mọi terminal sau này.
2. Nạp thay đổi vào shell đang mở.
3. Thêm thư mục vào `PATH` lâu dài.
4. Sửa lỗi cú pháp trong `.bashrc`.
5. In lời chào chỉ khi đăng nhập.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 6 của lý thuyết. `check` thử bằng cách mở shell mới, nên biến đặt tay trong shell hiện tại chưa đủ. Để sửa tệp, `nano` là
lựa chọn dễ nhất lúc này.
