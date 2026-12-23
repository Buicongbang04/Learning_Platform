---
title: Gom nhóm và nối bảng bằng awk
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/intermediate/01
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/intermediate/01-awk-gom-nhom -q
---

## Mục tiêu

Làm những việc mà trong SQL là GROUP BY, MAX và JOIN, bằng mảng của awk.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tổng tiền theo từng khách.
2. Món đắt nhất của mỗi loại.
3. Nối đơn hàng với bảng giá.
4. Bỏ dòng trùng mà giữ nguyên thứ tự.
5. Tính tỉ lệ phần trăm của mỗi trạng thái.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Mảng của `awk` dùng chuỗi làm khoá: `t[$1] += $2`. Bộ này dùng phần 5 của lý thuyết.
