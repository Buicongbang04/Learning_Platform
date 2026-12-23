---
title: Container hỏng
level: advanced
services: []
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 16/advanced/01
  - uv run pytest tracks/linux/modules/16-containers-inside/exercises/advanced/01-container-hong -q
---

## Mục tiêu

Những sự cố container hay gặp nhất, tìm ra bằng chính các mảnh bạn vừa tự dựng.

## Đề bài

Mở terminal ở thư mục gốc của repo và gõ lệnh `play` trong mục "Chạy từ terminal". Bộ bài có 5 nhiệm vụ, dữ liệu đổi mỗi lần chơi:

1. Container chết với mã 137.
2. Container không ra được bên ngoài.
3. Cổng đã mở mà không vào được.
4. Dữ liệu mất mỗi lần dựng lại.
5. Container dừng chậm và mất việc đang làm.

## Tiêu chí đạt

- Cả 5 nhiệm vụ đã được `check` báo đạt, không phải nhờ xem lời giải.
- Bấm **Chạy test** để app ghi nhận.

## Gợi ý

Máy này chạy container bằng `hop`, một lệnh nhỏ viết bằng Bash, làm những việc Docker làm:

| Lệnh | Giống như |
| --- | --- |
| `sudo hop ls` | `docker ps -a` |
| `sudo hop len TÊN` | `docker rm -f` rồi `docker run`: dựng lại từ đầu theo `/etc/hop/TÊN.conf` |
| `sudo hop tat TÊN` | `docker stop` |
| `sudo hop log TÊN` | `docker logs` |

`less /usr/local/bin/hop` để xem nó làm gì, chỉ khoảng 60 dòng. Tệp cấu hình có: `anh` (image), `lenh`, `ram`, `dia_chi`, `cong` (NGOÀI:TRONG), `thu_muc` (NGOÀI:TRONG), `bien`. Bộ này dùng phần 5 của lý thuyết.
