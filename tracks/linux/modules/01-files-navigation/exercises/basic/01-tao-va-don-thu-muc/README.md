---
title: Tạo và dọn thư mục
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 01/basic/01
  - uv run pytest tracks/linux/modules/01-files-navigation/exercises/basic/01-tao-va-don-thu-muc -q
---

## Mục tiêu

Tạo, chép, đổi tên, xoá thư mục và tệp mà không cần trình quản lý tệp; làm một việc trên nhiều tệp bằng một dòng lệnh.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, tên và số liệu đổi mỗi lần chơi:

1. Dựng cây thư mục nhiều tầng cho một dự án mới.
2. Tạo hàng chục tệp đánh số mà không gõ từng tên.
3. Chép cả một thư mục làm bản dự phòng.
4. Đổi tên một tệp có dấu cách trong tên.
5. Xoá đúng nhóm tệp tạm, không đụng tệp khác.
6. Tìm và đi tới một thư mục nằm sâu bên trong.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Gõ `hint` trong phòng tập để mở dần gợi ý cho từng nhiệm vụ. Lệnh cần dùng nằm ở phần 3 và 4 của lý thuyết.
