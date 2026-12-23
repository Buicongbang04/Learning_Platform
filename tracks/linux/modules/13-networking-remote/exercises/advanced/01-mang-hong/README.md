---
title: Mạng hỏng ở đâu?
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/advanced/01
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/advanced/01-mang-hong -q
---

## Mục tiêu

Đi từng tầng, từ dây mạng tới chương trình, để tìm đúng chỗ hỏng thay vì đoán.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Không ra được mạng ngoài: hỏng ở card, địa chỉ hoặc đường đi.
2. Trang web không mở được bằng tên.
3. Máy khác không vào được dịch vụ của bạn.
4. Gói tin mất ở router nào.
5. Nghe lén gói tin để biết ai đang gọi vào.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Mỗi lần chơi, chỗ hỏng một khác. Đi theo thứ tự: card bật chưa, địa chỉ đúng chưa, `ping` hàng xóm, `ping` gateway, `ping` máy xa, tên ra địa chỉ nào, cổng có mở không. Dừng ở bước đầu tiên hỏng. Bộ này dùng phần 6 của lý thuyết.
