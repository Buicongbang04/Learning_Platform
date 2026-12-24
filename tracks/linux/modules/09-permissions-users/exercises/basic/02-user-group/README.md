---
title: Tạo và quản lý tài khoản
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 09/basic/02
  - uv run pytest tracks/linux/modules/09-permissions-users/exercises/basic/02-user-group -q
---

## Mục tiêu

Tạo user, nhóm, thêm bớt thành viên và cho một người nghỉ việc đúng cách.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tạo một user đầy đủ.
2. Tạo nhóm và thêm người.
3. Thêm một người vào nhóm mà không làm mất nhóm cũ.
4. Khoá một tài khoản.
5. Tìm những tài khoản đăng nhập được.
6. Bàn giao tệp rồi xoá user.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng này có `sudo`, không hỏi mật khẩu. Kiểm lại bằng `id TÊN` và `getent passwd TÊN`. Bộ này dùng phần 3 của lý thuyết.
