---
title: Script đáng tin
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 14/advanced/01
  - uv run pytest tracks/linux/modules/14-shell-programming/exercises/advanced/01-script-dang-tin -q
---

## Mục tiêu

Những điều phân biệt một script chạy được trên máy bạn với một script dám để chạy lúc nửa đêm.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chạy song song có giới hạn.
2. Không bao giờ chạy hai bản cùng lúc.
3. Thay một tệp mà người đọc không bao giờ thấy bản dở.
4. Đọc cấu hình mà không chạy nó.
5. Đặt một khoá trong tệp cấu hình, chạy lại không đổi gì thêm.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Bộ chấm chạy script nhiều lần, cho lệnh con hỏng, và nhìn vào giữa lúc nó đang chạy. Bộ này dùng phần 6 của lý thuyết.
