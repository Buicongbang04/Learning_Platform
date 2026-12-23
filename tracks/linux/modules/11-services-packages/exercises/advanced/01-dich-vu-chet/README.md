---
title: Dịch vụ không chịu lên
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 11/advanced/01
  - uv run pytest tracks/linux/modules/11-services-packages/exercises/advanced/01-dich-vu-chet -q
---

## Mục tiêu

Tìm ra vì sao một dịch vụ không chạy được và sửa đúng nguyên nhân.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Không bật lên được.
2. Chạy rồi chết ngay.
3. Không chạy được vì thứ nó phụ thuộc.
4. Hai dịch vụ tranh nhau một cổng.
5. Sửa xong mà vẫn không chịu lên.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Bắt đầu lúc nào cũng giống nhau: `systemctl status TÊN`, rồi `journalctl -u TÊN -n 30`, rồi `systemctl cat TÊN`. Đề chỉ nêu triệu chứng, và mỗi lần chơi nguyên nhân có thể khác.
