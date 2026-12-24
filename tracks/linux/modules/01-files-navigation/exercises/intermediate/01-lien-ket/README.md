---
title: Soft link và hard link
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 01/intermediate/01
  - uv run pytest tracks/linux/modules/01-files-navigation/exercises/intermediate/01-lien-ket -q
---

## Mục tiêu

Tạo, đổi, dọn link đúng cách, và đoán được khi nào một link sẽ gãy.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Trỏ `hien-tai` tới một bản phần mềm.
2. Đổi `hien-tai` sang bản mới mà không làm bẩn thư mục bản cũ.
3. Đặt thêm một tên cho cùng một tệp.
4. Dọn những link đã gãy.
5. Tạo link vẫn đúng khi cả thư mục được chuyển sang máy khác.
6. Tìm hard link lẫn giữa các bản chép giống hệt.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 5 của lý thuyết. Sau mỗi lệnh, chạy `ls -l` để xem link thật sự chứa gì.
