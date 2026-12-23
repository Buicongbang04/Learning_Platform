---
title: Đọc nhật ký đăng nhập
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 15/basic/02
  - uv run pytest tracks/linux/modules/15-server-review-troubleshooting/exercises/basic/02-nhat-ky-dang-nhap -q
---

## Mục tiêu

Từ một tệp auth.log vài nghìn dòng, trả lời được: ai đang dò, ai đã vào, và vào rồi làm gì.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tìm địa chỉ dò mật khẩu nhiều nhất.
2. Tìm địa chỉ dò được mật khẩu.
3. Đếm các tên bị dò.
4. Liệt kê những lệnh đã chạy bằng sudo.
5. Tìm những lần đăng nhập ngoài giờ.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Tệp ở `/var/log/auth.log`, chỉ root và nhóm `adm` đọc được; bạn đang ở trong nhóm đó. Bộ này dùng phần 2 của lý thuyết và các lệnh của module 06, 07.
