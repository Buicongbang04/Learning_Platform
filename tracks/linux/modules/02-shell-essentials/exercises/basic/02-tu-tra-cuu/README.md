---
title: Tự tra cứu
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/basic/02
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/basic/02-tu-tra-cuu -q
---

## Mục tiêu

Tìm được tuỳ chọn, tên lệnh và loại của một cái tên ngay trên máy, không cần mạng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm một tuỳ chọn trong `man`.
2. Tìm tên lệnh khi chỉ biết việc cần làm.
3. Chọn đúng chương khi một tên có nhiều trang man.
4. Tra tài liệu của một lệnh nằm sẵn trong Bash.
5. Phân loại alias, builtin và tệp chương trình.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 4 và 5 của lý thuyết. Tài liệu viết bằng tiếng Anh, nên hãy nghĩ từ khoá tiếng Anh.
