---
title: SSH hằng ngày
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 13/basic/03
  - uv run pytest tracks/linux/modules/13-networking-remote/exercises/basic/03-ssh -q
---

## Mục tiêu

Vào máy khác bằng khoá, gõ tên ngắn thay vì cả dòng dài, chép tệp, và mở đường tới dịch vụ nằm sâu bên trong.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 7 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Vào máy khác không cần mật khẩu.
2. Sửa lỗi khoá bị từ chối.
3. Đặt tên ngắn cho một máy.
4. Chạy lệnh ở xa, giữ kết quả ở gần.
5. Giữ hai thư mục ở hai máy giống hệt nhau.
6. Xử lý cảnh báo khoá của máy chủ đã đổi.
7. Mở đường hầm tới một trang nội bộ.

## Tiêu chí đạt

- Cả 7 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Máy `kho` là một máy khác thật: tệp riêng, user riêng, sshd riêng. Nhìn dấu nhắc để biết bạn đang ở đâu: `hoc@lab` hay `hoc@kho`. Gõ `exit` để về. Bộ này dùng phần 3 của lý thuyết.
