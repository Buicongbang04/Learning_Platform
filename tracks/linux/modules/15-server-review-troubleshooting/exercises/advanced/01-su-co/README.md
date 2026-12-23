---
title: Sự cố trên trang bán sách
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 15/advanced/01
  - uv run pytest tracks/linux/modules/15-server-review-troubleshooting/exercises/advanced/01-su-co -q
---

## Mục tiêu

Triệu chứng ở một nơi, nguyên nhân ở nơi khác. Đi theo bằng chứng từ ngoài vào trong.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Trang báo 502.
2. Đĩa đầy đi đầy lại.
3. Hỏng sau lần khởi động lại.
4. Sửa xong một lát lại hỏng.
5. Tìm thứ hỏng đầu tiên trong một chuỗi lỗi.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Trang bán sách có ba tầng, đều chạy trên máy này: `cua-truoc` nghe cổng 80, gọi `ung-dung` ở cổng 8000, và `ung-dung` gọi `kho-hang` ở cổng 5001. Cấu hình ở `/etc/ban-sach`, dữ liệu ở `/var/lib/ban-sach`. Trang tốt thì `curl http://127.0.0.1/` in `san sang sach`. Bộ này dùng phần 4 và 5 của lý thuyết.
