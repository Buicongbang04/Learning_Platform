# Lời giải: Gửi tín hiệu

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Dừng nhẹ | `kill PID` | `pkill -x` |
| Cứng đầu | `kill -9 PID` | `pkill -KILL -x` |
| Nạp lại | sửa tệp, `pkill -HUP -x` | `kill -1` |
| Tạm dừng | `kill -STOP` | `pkill -STOP -x` |
| Chạy tiếp | `kill -CONT` | `kill -18` |
| Theo tham số | `pkill -f 'loai=cu'` | Vòng lặp qua `/proc/PID/cmdline` |

## Chỗ hay sai

- **`kill -9` ngay từ đầu.** Chương trình không kịp lưu, không xoá tệp khoá, không đóng kết nối.
- **Tưởng `kill` là giết.** Nó gửi tín hiệu. Tên gọi dễ gây hiểu nhầm.
- **`pkill` với mẫu quá ngắn.** `pkill ssh` có thể đóng luôn phiên SSH bạn đang ngồi.
