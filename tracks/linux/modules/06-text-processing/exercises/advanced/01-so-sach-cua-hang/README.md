---
title: Hỏi đáp trên sổ bán hàng
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 06/advanced/01
  - uv run pytest tracks/linux/modules/06-text-processing/exercises/advanced/01-so-sach-cua-hang -q
---

## Mục tiêu

Trả lời câu hỏi của người quản lý từ một tệp CSV, chỉ bằng dòng lệnh.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Khách nào mua nhiều đơn nhất.
2. Bao nhiêu khách khác nhau mua trong một tháng.
3. Ai mua tháng này mà tháng sau không quay lại.
4. Ba ngày đông đơn nhất.
5. Mã đơn nào bị nhập hai lần.
6. Đơn có số lượng lớn nhất của một cuốn sách.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Đề chỉ nêu câu hỏi. Xem `head so.csv` trước, dựng pipe từng khúc và nhìn kết quả sau mỗi khúc.
