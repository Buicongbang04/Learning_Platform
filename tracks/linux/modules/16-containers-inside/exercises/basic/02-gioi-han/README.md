---
title: "ulimit và cgroup: dùng được bao nhiêu"
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 16/basic/02
  - uv run pytest tracks/linux/modules/16-containers-inside/exercises/basic/02-gioi-han -q
---

## Mục tiêu

Đặt trần cho một tiến trình hay cả một nhóm, và biết khi nào trần đó là thứ đã giết nó.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Nâng số tệp được mở của một tiến trình đang chạy.
2. Biết một tiến trình thuộc dịch vụ nào.
3. Tự tạo cgroup và đưa một tiến trình vào.
4. Giới hạn CPU của một dịch vụ, giữ qua khởi động lại.
5. Tìm ra ai chết vì hết RAM.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

cgroup là các thư mục dưới `/sys/fs/cgroup`: tạo bằng `mkdir`, đặt trần bằng cách ghi số vào tệp. Bộ này dùng phần 3 của lý thuyết.
