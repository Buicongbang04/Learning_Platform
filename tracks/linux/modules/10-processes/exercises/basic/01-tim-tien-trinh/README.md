---
title: Tìm và đọc tiến trình
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 10/basic/01
  - uv run pytest tracks/linux/modules/10-processes/exercises/basic/01-tim-tien-trinh -q
---

## Mục tiêu

Trả lời được: cái gì đang chạy, chạy bằng lệnh gì, tốn bao nhiêu, ai gọi nó.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm PID theo đúng tên.
2. Đọc tham số mà một chương trình đang chạy.
3. Tìm tiến trình tốn RAM nhất.
4. Tìm tiến trình tốn CPU nhất.
5. Tìm tiến trình cha.
6. Tìm tệp mà một tiến trình đang ghi.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`ps aux | less` cho xem tất cả, bấm `q` để thoát. Bộ này dùng phần 1 và 2 của lý thuyết.
