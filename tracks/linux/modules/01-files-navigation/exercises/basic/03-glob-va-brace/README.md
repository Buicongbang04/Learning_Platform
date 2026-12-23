---
title: Chọn nhiều tệp bằng glob và brace
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 01/basic/03
  - uv run pytest tracks/linux/modules/01-files-navigation/exercises/basic/03-glob-va-brace -q
---

## Mục tiêu

Viết được mẫu trúng đúng nhóm tệp cần, không thừa không thiếu, và biết khi nào mẫu trúng nhầm.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chép ảnh thuộc hai loại đuôi, bỏ qua các đuôi trông na ná.
2. Lấy những tệp chỉ có một chữ số trong tên.
3. Xoá tệp có tên bắt đầu bằng chữ số.
4. Chuyển mọi tệp trừ những tệp bắt đầu bằng một chữ cho trước.
5. Tạo bản `.bak` mà chỉ gõ đường dẫn một lần.
6. Xoá một tệp tên là `*`.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 4 và 6 của lý thuyết. Trước khi `rm` hay `mv`, thử mẫu bằng `ls`.
