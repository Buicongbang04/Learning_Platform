---
title: Đọc và đặt quyền
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 09/basic/01
  - uv run pytest tracks/linux/modules/09-permissions-users/exercises/basic/01-doc-va-dat-quyen -q
---

## Mục tiêu

Đọc hiểu cột quyền của `ls -l` và đặt lại quyền bằng cả hai cách viết.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc quyền ra số.
2. Đặt quyền theo mô tả.
3. Cho một script chạy được.
4. Mở lại một thư mục không vào được.
5. Bỏ quyền ghi của người khác trong cả cây.
6. Đặt quyền mặc định cho tệp mới.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`ls -l` cho xem quyền, `ls -ld` cho xem quyền của chính thư mục. Bộ này dùng phần 1 và 2 của lý thuyết.
