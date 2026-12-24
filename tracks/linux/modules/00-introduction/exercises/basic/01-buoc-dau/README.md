---
title: Những bước đầu trong terminal
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 00/basic/01
  - uv run pytest tracks/linux/modules/00-introduction/exercises/basic/01-buoc-dau -q
---

## Mục tiêu

Quen với việc gõ lệnh, đọc kết quả, ghi câu trả lời vào tệp, và dùng các lệnh của phòng tập (`task`, `check`, `hint`, `redo`).

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc một tệp và ghi lại điều bạn tìm thấy.
2. Đếm tệp trong một thư mục.
3. Đi vào một thư mục.
4. Dùng một lệnh lạ nhờ đọc `--help` của nó.
5. Tìm một chữ trong tệp dài bằng `less`.
6. Lưu kết quả của một lệnh vào tệp.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý. Bộ này dùng phần 2 và 3 của lý thuyết. Lỡ tay làm hỏng thì gõ `redo`.
