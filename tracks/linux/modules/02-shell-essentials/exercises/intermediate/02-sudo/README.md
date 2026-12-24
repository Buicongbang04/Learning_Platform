---
title: sudo và quyền quản trị
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/intermediate/02
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/intermediate/02-sudo -q
---

## Mục tiêu

Dùng `sudo` vừa đủ: đúng lệnh, đúng người dùng, và không để lại tệp lạc chủ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc một tệp chỉ root đọc được.
2. Thêm dòng vào tệp cấu hình của root.
3. Làm một việc với tư cách người dùng khác.
4. Cài một script thành lệnh cho cả máy.
5. Trả lại chủ cho các tệp bị `sudo` làm lạc.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 7 của lý thuyết. `sudo` trong phòng tập không hỏi mật khẩu, và chỉ ảnh hưởng tới phòng tập.
