---
title: Để phím Tab gõ hộ
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 03/basic/03
  - uv run pytest tracks/linux/modules/03-keyboard-speed/exercises/basic/03-completion -q
---

## Mục tiêu

Dùng Tab cho tên tệp, thư mục, tên lệnh và tuỳ chọn, kể cả khi tên dài hoặc đầy ký tự lạ.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Chép một tệp có tên rất dài.
2. Chọn đúng một tệp giữa ba mươi tên gần giống nhau.
3. Đi xuống đáy một cây thư mục sâu.
4. Đổi tên một tệp đầy ký tự đặc biệt.
5. Tìm và chạy một chương trình khi chỉ nhớ phần đầu tên.
6. Tìm tên đầy đủ của một tuỳ chọn.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Bấm Tab sớm và thường xuyên. Không thấy gì thì bấm lần nữa để xem danh sách. Bộ này dùng phần 3 của lý thuyết.
