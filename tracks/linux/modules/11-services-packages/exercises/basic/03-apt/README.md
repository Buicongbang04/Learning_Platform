---
title: Cài và quản lý gói phần mềm
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 11/basic/03
  - uv run pytest tracks/linux/modules/11-services-packages/exercises/basic/03-apt -q
---

## Mục tiêu

Tìm, cài, gỡ, nâng cấp và ghim phiên bản gói bằng `apt` và `dpkg`.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Cài một gói.
2. Tìm gói theo mô tả.
3. Cài đúng phiên bản và giữ nguyên nó.
4. Gỡ sạch, kể cả cấu hình.
5. Tìm gói chứa một tệp.
6. Nâng cấp riêng một gói.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Máy ảo không có mạng: kho gói nhỏ nằm sẵn trong máy, `apt` dùng như bình thường. Bộ này dùng phần 5 của lý thuyết.
