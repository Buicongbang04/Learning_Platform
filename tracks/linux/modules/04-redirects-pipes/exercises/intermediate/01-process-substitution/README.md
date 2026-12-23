---
title: Process substitution và hai luồng riêng
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 04/intermediate/01
  - uv run pytest tracks/linux/modules/04-redirects-pipes/exercises/intermediate/01-process-substitution -q
---

## Mục tiêu

So sánh kết quả của các lệnh mà không cần tệp tạm, xử lý stdout và stderr bằng hai bộ lọc khác nhau, và sửa lỗi biến mất trong vòng lặp.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm dòng mới giữa hai danh sách không cùng thứ tự.
2. Tìm phần chung của hai danh sách.
3. So kết quả của hai lệnh.
4. Sửa script đếm luôn ra 0.
5. Lọc stdout và stderr theo hai cách trong một lần chạy.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 6 của lý thuyết. Nhớ rằng `comm` cần cả hai bên đã sắp xếp.
