---
title: "tmux: việc sống tiếp khi bạn rời đi"
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/intermediate/01
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/intermediate/01-tmux -q
---

## Mục tiêu

Để việc dài chạy trong một phiên không phụ thuộc vào kết nối của bạn, chia màn hình, và quay lại đúng chỗ cũ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Mở một phiên, chạy việc trong đó, rồi rời đi.
2. Vào lại một phiên và trả lời câu hỏi đang chờ.
3. Chia một phiên thành nhiều cửa sổ.
4. Chia một cửa sổ thành nhiều khung.
5. Dọn các phiên không dùng nữa.
6. Viết cấu hình tmux của bạn.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Mọi phím tắt của tmux bắt đầu bằng Ctrl-B, thả ra, rồi mới bấm phím tiếp theo. `check` gõ được cả trong lẫn ngoài tmux. Bộ này dùng phần 4 của lý thuyết.
