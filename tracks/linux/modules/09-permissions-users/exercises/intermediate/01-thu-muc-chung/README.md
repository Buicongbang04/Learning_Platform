---
title: Thư mục làm việc chung
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 09/intermediate/01
  - uv run pytest tracks/linux/modules/09-permissions-users/exercises/intermediate/01-thu-muc-chung -q
---

## Mục tiêu

Dựng một nơi nhiều người cùng làm việc mà không giẫm chân nhau, và nhận ra chương trình có quyền đặc biệt.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tệp mới tự thuộc về nhóm.
2. Sửa lại một cây có sẵn cho cả nhóm dùng.
3. Hộp thư ai cũng bỏ vào được nhưng không xoá của nhau.
4. Thư mục chỉ cho nhóm xem.
5. Tìm và vô hiệu một chương trình setuid lạ.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Kiểm bằng cách làm thử với tư cách người khác: `sudo -u TÊN touch ...`. Bộ này dùng phần 4 và 5 của lý thuyết.
