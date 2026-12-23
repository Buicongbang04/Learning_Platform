---
title: Cứu máy không khởi động được
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 12/advanced/01
  - uv run pytest tracks/linux/modules/12-disks-boot/exercises/advanced/01-cuu-may -q
---

## Mục tiêu

Đưa một máy đang hỏng trở lại làm việc, chỉ với bàn phím và màn hình.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. fstab hỏng, máy dừng ở chế độ cấp cứu.
2. Quên mật khẩu root.
3. Máy luôn vào chế độ sửa chữa.
4. Dòng boot trong GRUB bị sai.
5. Đổi cấu hình GRUB cho đúng cách.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng mở ra đúng lúc máy đang khởi động lại, nên hãy nhìn màn hình. Mật khẩu root là `lab`, trừ bài quên mật khẩu. Các lệnh `check`, `hint`, `redo` dùng được cả trong shell cấp cứu. Kẹt không gõ được gì thì bấm Ctrl-] ba lần để thoát, rồi gõ lại lệnh `play`. Bộ này dùng phần 6 của lý thuyết.
