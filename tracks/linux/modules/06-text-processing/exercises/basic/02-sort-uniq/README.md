---
title: Sắp xếp và đếm
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 06/basic/02
  - uv run pytest tracks/linux/modules/06-text-processing/exercises/basic/02-sort-uniq -q
---

## Mục tiêu

Xếp dữ liệu theo cột bất kỳ, tìm dòng trùng và dòng duy nhất.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Xếp theo cột số, lớn trước.
2. Xếp theo hai cột.
3. Xếp theo dung lượng có đơn vị K, M, G.
4. Tìm dòng bị lặp.
5. Tìm dòng chỉ có một lần.
6. Đếm theo loại.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Luôn viết khoá dạng `-k2,2`, có cả điểm đầu và điểm cuối. Bộ này dùng phần 3 của lý thuyết.
