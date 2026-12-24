---
title: "LVM: đĩa co giãn được"
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 12/intermediate/01
  - uv run pytest tracks/linux/modules/12-disks-boot/exercises/intermediate/01-lvm -q
---

## Mục tiêu

Gộp đĩa thành một kho chung, cắt ra từng phần, và nới thêm khi thiếu mà không phải dừng dịch vụ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Dựng một volume từ đầu.
2. Định dạng và gắn volume.
3. Nới volume đang dùng.
4. Thêm đĩa vào nhóm khi hết chỗ.
5. Cứu tệp từ một snapshot.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`sudo pvs`, `sudo vgs`, `sudo lvs` cho xem ba tầng của LVM. Bộ này dùng phần 5 của lý thuyết.
