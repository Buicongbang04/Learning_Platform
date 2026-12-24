---
title: Lấy đúng cột, đúng dòng
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 06/basic/01
  - uv run pytest tracks/linux/modules/06-text-processing/exercises/basic/01-cot-va-dong -q
---

## Mục tiêu

Cắt ra đúng phần cần từ một tệp nhiều dòng nhiều cột.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Lấy hai cột của tệp CSV.
2. Lấy một đoạn ở giữa tệp.
3. Bỏ dòng đầu và dòng cuối.
4. Cắt theo vị trí ký tự.
5. Lấy phần cuối của mỗi dòng.
6. Đánh số dòng, kể cả dòng trống.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Xem vài dòng đầu của tệp bằng `head` trước khi cắt. Bộ này dùng phần 1 và 2 của lý thuyết.
