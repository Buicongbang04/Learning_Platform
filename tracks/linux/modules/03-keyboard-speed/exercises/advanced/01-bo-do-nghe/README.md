---
title: Bộ đồ nghề cho một ngày làm việc
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 03/advanced/01
  - uv run pytest tracks/linux/modules/03-keyboard-speed/exercises/advanced/01-bo-do-nghe -q
---

## Mục tiêu

Tự viết những lệnh nhỏ mà bạn sẽ dùng thật, chịu được tên có dấu cách, thiếu tham số và thư mục không tồn tại.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. `bk`: sao lưu nhanh nhiều tệp.
2. `ghi`: ghi một dòng nhật ký có ngày.
3. `duan`: dựng khung một dự án mới.
4. `cdl`: đi vào và nhìn quanh, có xử lý lỗi.
5. Dấu nhắc theo mẫu cho trước.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`check` thử mỗi lệnh trong nhiều tình huống: tên có dấu cách, thư mục khác, tham số thiếu. Hãy tự thử các tình huống đó trước. Làm xong, chép những lệnh bạn thích vào `~/.bashrc` thật
của mình.
