---
title: tee, here-doc và here-string
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 04/basic/03
  - uv run pytest tracks/linux/modules/04-redirects-pipes/exercises/basic/03-tee-heredoc -q
---

## Mục tiêu

Vừa xem vừa lưu kết quả, tạo tệp nhiều dòng bằng một lệnh, và đưa chuỗi vào lệnh chỉ đọc stdin.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Vừa xem vừa lưu, chỉ chạy lệnh một lần.
2. Vừa xem vừa nối vào nhật ký có sẵn.
3. Lưu bản gốc và bản đã sắp xếp trong cùng một lần chạy.
4. Tạo tệp cấu hình nhiều dòng có ký tự `$`.
5. Tạo thư có giá trị lấy từ biến.
6. Đưa một chuỗi vào chương trình chỉ đọc stdin.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`kiem-ke` tự đếm số lần được chạy, nên hãy gõ cẩn thận; lỡ chạy thêm thì `redo`. Bộ này dùng phần 5 của lý thuyết.
