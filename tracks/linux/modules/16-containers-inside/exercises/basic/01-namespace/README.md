---
title: "Namespace: mỗi tiến trình thấy một máy khác"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 16/basic/01
  - uv run pytest tracks/linux/modules/16-containers-inside/exercises/basic/01-namespace -q
---

## Mục tiêu

Xem một tiến trình đang ở trong những namespace nào, nhìn vào từ bên ngoài, và tự tạo một cái.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm hai tiến trình chung một mạng.
2. Hỏi tên máy và địa chỉ từ bên trong.
3. Tìm PID thật của một tiến trình trong container.
4. Lấy một tệp chỉ có bên trong mới thấy.
5. Chạy một chương trình với tên máy riêng.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`/proc/PID/ns/` liệt kê các namespace của một tiến trình: cùng số là cùng namespace. `sudo lsns` xem tất cả. Bộ này dùng phần 1 và 2 của lý thuyết.
