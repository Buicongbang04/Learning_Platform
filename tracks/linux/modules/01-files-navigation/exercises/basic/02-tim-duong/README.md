---
title: Tìm đường trong cây thư mục
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 01/basic/02
  - uv run pytest tracks/linux/modules/01-files-navigation/exercises/basic/02-tim-duong -q
---

## Mục tiêu

Đi tới đúng chỗ bằng đường dẫn tuyệt đối và tương đối; để `ls` sắp xếp hộ thay vì đọc từng dòng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tới một thư mục ngoài thư mục nhà.
2. Đứng ở một nhánh, chép tệp từ nhánh khác về.
3. Tìm và đổi tên một tệp ẩn.
4. Chép tệp vừa được sửa gần đây nhất.
5. Chuyển tệp nặng nhất đi nơi khác.
6. Ghé qua một chỗ rồi quay lại ngay chỗ cũ.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 1 và 2 của lý thuyết.
