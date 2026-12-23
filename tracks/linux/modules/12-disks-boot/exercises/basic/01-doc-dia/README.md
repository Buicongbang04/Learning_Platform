---
title: Đọc tình trạng đĩa
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 12/basic/01
  - uv run pytest tracks/linux/modules/12-disks-boot/exercises/basic/01-doc-dia -q
---

## Mục tiêu

Biết máy có những đĩa nào, cái gì chiếm chỗ, và vì sao đĩa báo đầy khi vẫn còn dung lượng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm đĩa chưa dùng tới.
2. Tìm thư mục chiếm chỗ nhất.
3. Tìm nơi hết inode.
4. Lấy UUID của một filesystem.
5. Tìm mọi tên của cùng một tệp.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng tập là máy ảo có thêm hai đĩa trống, `/dev/vda` là đĩa của hệ thống. Bộ này dùng phần 1 và 2 của lý thuyết.
