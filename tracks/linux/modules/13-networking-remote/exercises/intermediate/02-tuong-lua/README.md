---
title: Tường lửa với nftables
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/intermediate/02
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/intermediate/02-tuong-lua -q
---

## Mục tiêu

Đọc, mở, chặn và lưu luật tường lửa mà không tự khoá mình bên ngoài.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đọc một bộ luật có sẵn.
2. Mở thêm một cổng.
3. Chặn một máy.
4. Viết một bộ luật từ đầu.
5. Giữ luật qua khởi động lại.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Máy này có hai card: `lan0` nối với mạng trong nhà (máy `kho`), `wan0` nối ra ngoài (máy `khach`). `sudo nft list ruleset` in mọi luật đang có. Muốn thử từ phía máy khác: `sudo ip netns exec khach nc -vz -w 2 ĐỊA-CHỈ CỔNG`. Bộ này dùng phần 5 của lý thuyết.
