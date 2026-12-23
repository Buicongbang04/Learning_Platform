---
title: Alias và function của riêng bạn
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 03/intermediate/01
  - uv run pytest tracks/linux/modules/03-keyboard-speed/exercises/intermediate/01-alias-function -q
---

## Mục tiêu

Biến việc hay làm thành lệnh ngắn, chọn đúng giữa alias và function, và giữ chúng lại cho lần sau.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Tạo alias liệt kê chi tiết.
2. Sửa một alias nguy hiểm.
3. Bỏ qua alias khi cần kết quả sạch.
4. Viết function tạo thư mục rồi đi vào.
5. Viết function đi lên nhiều tầng.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`check` mở một shell mới rồi dùng thử lệnh của bạn, nên hãy ghi vào `~/.bashrc`. Tự thử trước bằng `source ~/.bashrc`. Bộ này dùng phần 4 và 5 của lý thuyết.
