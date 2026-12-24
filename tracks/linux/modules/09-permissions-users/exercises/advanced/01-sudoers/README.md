---
title: Cấp quyền sudo vừa đủ
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 09/advanced/01
  - uv run pytest tracks/linux/modules/09-permissions-users/exercises/advanced/01-sudoers -q
---

## Mục tiêu

Cho người khác làm đúng một việc với quyền root mà không trao cả máy cho họ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Cho một người chạy đúng một lệnh.
2. Cho một nhóm chạy lệnh dưới tên một user khác.
3. Sửa một tệp sudoers sai cú pháp.
4. Siết lại một quyền cấp quá rộng.
5. Thu hồi mọi quyền sudo của một người.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Đề chỉ nêu ai được làm gì. Kiểm bằng `sudo -l -U TÊN` và `sudo visudo -c`. Đừng sửa tệp /etc/sudoers.d/hoc: đó là quyền của chính bạn.
