---
title: Sửa dòng lệnh không cần gõ lại
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 03/basic/01
  - uv run pytest tracks/linux/modules/03-keyboard-speed/exercises/basic/01-sua-dong-lenh -q
---

## Mục tiêu

Sửa đúng chỗ sai trong một dòng dài bằng phím tắt, thay vì gõ lại hoặc giữ phím mũi tên.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Sửa tên lệnh ở đầu dòng.
2. Đổi một con số ở giữa dòng.
3. Bỏ hết phần đuôi.
4. Chuyển một mã từ cuối dòng lên đầu mà không gõ lại mã.
5. Sửa ba chỗ một lúc trong trình soạn thảo.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Dòng cần sửa là lệnh cuối trong lịch sử: bấm mũi tên lên để gọi. `check` chỉ xem lệnh đã chạy với tham số nào, không biết bạn bấm phím gì. Gõ lại cả dòng cũng đạt, nhưng
bạn sẽ thấy vì sao không ai làm vậy.
