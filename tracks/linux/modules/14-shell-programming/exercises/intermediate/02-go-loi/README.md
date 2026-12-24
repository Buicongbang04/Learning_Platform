---
title: Gỡ lỗi script
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/intermediate/02
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/intermediate/02-go-loi -q
---

## Mục tiêu

Đọc lỗi cú pháp, xem script chạy từng bước, và làm cho lỗi hiện ra thay vì trôi qua.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Sửa lỗi cú pháp.
2. Tìm chỗ tính sai bằng bash -x.
3. Để shellcheck chỉ ra lỗi dấu nháy.
4. Dừng lại khi một bước hỏng.
5. Bắt lỗi giấu trong pipe.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`bash -n TỆP` chỉ kiểm cú pháp, `bash -x TỆP` in từng lệnh trước khi chạy, `shellcheck TỆP` chỉ ra những chỗ hay sai. Bộ này dùng phần 5 của lý thuyết.
