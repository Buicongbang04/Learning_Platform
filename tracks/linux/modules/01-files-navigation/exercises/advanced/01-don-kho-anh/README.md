---
title: Dọn kho ảnh
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 01/advanced/01
  - uv run pytest tracks/linux/modules/01-files-navigation/exercises/advanced/01-don-kho-anh -q
---

## Mục tiêu

Ghép các lệnh đã học để đưa một kho tệp lộn xộn về đúng cấu trúc, với tên tệp khó chịu như ngoài đời.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Phân ảnh theo loại, trong khi tên tệp có dấu cách và dấu `-` ở đầu.
2. Xoá những tệp có tên trông như tuỳ chọn của lệnh.
3. Gom ảnh từ nhiều tầng thư mục về một chỗ, không sót tệp nào.
4. Dựng khung 36 thư mục bằng một dòng.
5. Trỏ link tới bản sao lưu mới nhất khi tên bản không nói lên thời gian.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Đề chỉ nêu kết quả cần có, không nhắc tên lệnh. `hint` vẫn có, nhưng hãy thử tự làm trước.
