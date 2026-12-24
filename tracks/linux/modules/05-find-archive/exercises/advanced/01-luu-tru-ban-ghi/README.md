---
title: Lưu trữ bản ghi cũ
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 05/advanced/01
  - uv run pytest tracks/linux/modules/05-find-archive/exercises/advanced/01-luu-tru-ban-ghi -q
---

## Mục tiêu

Tự ghép lệnh để sắp xếp, nén, kiểm tra và xoá dữ liệu cũ mà không mất thứ còn cần.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chia bản ghi vào thư mục theo tháng.
2. Nén các tháng cũ rồi bỏ bản gốc.
3. Tìm những gói bị hỏng.
4. Chỉ xoá thứ đã chắc chắn có bản lưu.
5. Tìm một đơn hàng nằm trong đống gói nén.
6. Giữ lại vài bản mới nhất.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Đề chỉ nói kết quả cần có. Trước mỗi lệnh xoá, hãy chạy phần đứng trước nó một mình để xem danh sách. Dùng `/tmp` làm chỗ nháp.
