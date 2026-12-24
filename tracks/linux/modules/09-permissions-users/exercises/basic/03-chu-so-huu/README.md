---
title: Chủ sở hữu và ai đọc được gì
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 09/basic/03
  - uv run pytest tracks/linux/modules/09-permissions-users/exercises/basic/03-chu-so-huu -q
---

## Mục tiêu

Đổi chủ, đổi nhóm, và suy ra một người có đọc được một tệp hay không.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Giao cả thư mục cho một user.
2. Cho một nhóm sửa tệp, người ngoài thì không.
3. Suy ra ai đọc được.
4. Tìm chỗ chặn đường tới một tệp.
5. Chép mà giữ nguyên chủ và quyền.
6. Sửa quyền của khoá SSH.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Thử với tư cách người khác bằng `sudo -u TÊN cat TỆP`. Bộ này dùng phần 1, 2 và 4 của lý thuyết.
