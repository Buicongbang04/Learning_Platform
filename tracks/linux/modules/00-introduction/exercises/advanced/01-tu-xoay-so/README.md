---
title: Tự xoay xở với lệnh chưa gặp
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 00/advanced/01
  - uv run pytest tracks/linux/modules/00-introduction/exercises/advanced/01-tu-xoay-so -q
---

## Mục tiêu

Dùng được một lệnh chưa học bao giờ, chỉ nhờ `--help` và `apropos`.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Đếm trong tệp bằng `wc`.
2. Hỏi `date` một ngày bất kỳ là thứ mấy.
3. Sinh dãy số bằng `seq`.
4. Lấy phần cuối tệp bằng `tail`.
5. Tự tìm ra lệnh so sánh hai tệp.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Lý thuyết của module này cố ý không dạy các lệnh trên. Hãy mở `--help` và tìm từ khoá tiếng Anh của việc cần làm. Nếu dài quá thì
`lệnh --help | less`, rồi gõ `/từ-khoá`.
