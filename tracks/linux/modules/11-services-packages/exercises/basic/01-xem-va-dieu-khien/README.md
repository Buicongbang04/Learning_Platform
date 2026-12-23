---
title: Xem và điều khiển dịch vụ
level: basic
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 11/basic/01
  - uv run pytest tracks/linux/modules/11-services-packages/exercises/basic/01-xem-va-dieu-khien -q
---

## Mục tiêu

Bật, tắt, nạp lại một dịch vụ, và phân biệt "đang chạy" với "sẽ chạy khi khởi động máy".

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 6 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Bật một dịch vụ, cả bây giờ lẫn sau này.
2. Tắt hẳn một dịch vụ.
3. Tìm dịch vụ đang hỏng.
4. Nạp lại cấu hình mà không dừng.
5. Xem một dịch vụ chạy bằng user nào.
6. Cấm một dịch vụ không cho ai bật.

## Tiêu chí đạt

- Cả 6 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Phòng tập là một máy ảo, mở mất vài giây. Bạn có `sudo` không cần mật khẩu. Bộ này dùng phần 1 và 2 của lý thuyết.
