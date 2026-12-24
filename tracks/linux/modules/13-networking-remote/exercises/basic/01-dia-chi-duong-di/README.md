---
title: Địa chỉ và đường đi
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/basic/01
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/basic/01-dia-chi-duong-di -q
---

## Mục tiêu

Biết máy đang ở mạng nào, gói tin đi đường nào, và tự đặt được cả hai.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 7 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc địa chỉ của một card mạng.
2. Tìm những máy cùng mạng.
3. Tìm gateway mà gói tin sẽ đi qua.
4. Tìm địa chỉ MAC của một máy.
5. Đặt địa chỉ cho card mạng.
6. Thêm một đường đi.
7. Giữ cấu hình mạng qua khởi động lại.

## Tiêu chí đạt

- Cả 7 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`ip addr` cho biết máy là ai, `ip route` cho biết đi đường nào. Đổi thứ gì xong cũng `ping` thử. Bộ này dùng phần 1 của lý thuyết.
