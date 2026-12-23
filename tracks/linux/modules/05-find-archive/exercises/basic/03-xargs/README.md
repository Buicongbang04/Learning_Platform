---
title: Làm việc trên kết quả của find
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 05/basic/03
  - uv run pytest tracks/linux/modules/05-find-archive/exercises/basic/03-xargs -q
---

## Mục tiêu

Đưa hàng loạt tệp tìm được cho một lệnh khác, an toàn với mọi kiểu tên.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Xoá tệp ở mọi tầng.
2. Gom ảnh về một chỗ.
3. Xoá những tệp có tên rất lạ.
4. Tìm chữ trong một loại tệp.
5. Chia dữ liệu thành từng phần nhỏ cho một lệnh.
6. Đặt quyền khác nhau cho thư mục và tệp.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Chạy phần `find` một mình trước khi thêm hành động. Nhiệm vụ cuối cần `chmod SỐ TÊN`; module 09 giải thích các con số, ở đây chỉ cần dùng đúng số đề cho. Bộ này dùng phần 3 của lý thuyết.
