---
title: Đọc một log lạ
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 07/advanced/01
  - uv run pytest tracks/linux/modules/07-grep-sed-awk/exercises/advanced/01-log-la -q
---

## Mục tiêu

Trả lời câu hỏi từ một log có định dạng bạn chưa gặp bao giờ, trong đó các trường không nằm ở cột cố định.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Bao nhiêu chuyến bị huỷ.
2. Xe nào giao trễ nhiều nhất.
3. Thời gian giao trung bình.
4. Đơn nào bị huỷ rồi lại giao được.
5. Khung giờ bận nhất.
6. Tài xế nào chưa từng bị huỷ chuyến.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Xem vài dòng đầu trước. Các trường dạng `tên=giá trị` đổi chỗ từ dòng này sang dòng khác, nên hãy rút đúng trường cần thay vì đếm cột.
