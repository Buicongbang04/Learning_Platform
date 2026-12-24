---
title: PATH và nơi shell tìm lệnh
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 02/basic/03
  - uv run pytest tracks/linux/modules/02-shell-essentials/exercises/basic/03-path -q
---

## Mục tiêu

Hiểu vì sao gõ một tên thì chạy đúng tệp đó, và sửa được khi shell tìm sai chỗ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chạy chương trình không nằm trong `PATH`.
2. Cho shell tìm thêm một thư mục.
3. Chọn bản được chạy khi có hai chương trình trùng tên.
4. Cứu một shell mà `PATH` đã bị ghi đè.
5. Lần ra chương trình giả mạo `date`.
6. Biến script của bạn thành một lệnh.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 4 của lý thuyết. `type -a ten` là bạn đồng hành của cả bộ.
