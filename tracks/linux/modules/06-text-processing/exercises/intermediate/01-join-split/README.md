---
title: Nối bảng và chia tệp
level: intermediate
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 06/intermediate/01
  - uv run pytest tracks/linux/modules/06-text-processing/exercises/intermediate/01-join-split -q
---

## Mục tiêu

Kết hợp hai tệp theo khoá chung như phép JOIN trong SQL, chia tệp lớn rồi ráp lại nguyên vẹn.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Nối hai bảng theo mã khách.
2. Tìm đơn hàng không có khách tương ứng.
3. Nối nhưng giữ cả dòng không khớp.
4. Chia tệp theo số dòng.
5. Ráp các mảnh lại thành tệp gốc.
6. Chia tệp theo dung lượng.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

`join` đòi cả hai tệp đã được sắp xếp theo khoá; `<(sort ...)` lo việc đó mà không cần tệp tạm. Bộ này dùng phần 5 của lý thuyết.
