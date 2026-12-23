# Lời giải: Xem và điều khiển dịch vụ

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Bật | `systemctl enable --now may-in` | `start` rồi `enable` |
| Tắt hẳn | `systemctl disable --now quang-cao` | `stop` rồi `disable` |
| Đang hỏng | `systemctl --failed` | `list-units --state=failed` |
| Nạp lại | sửa tệp, `systemctl reload bao-gia` | `systemctl kill -s HUP` |
| Chạy bằng ai | `systemctl show -p User --value` | `ps -o user= -p PID` |
| Cấm bật | `systemctl mask --now` | Link tới `/dev/null` |

## Chỗ hay sai

- **Chỉ `start` mà quên `enable`.** Mọi thứ chạy tốt cho tới lần khởi động lại đầu tiên, thường là vài tháng sau.
- **Chỉ `enable` mà quên `start`.** Dịch vụ chưa chạy lúc này.
- **`pkill` một dịch vụ.** systemd có thể bật nó lại ngay. Dùng `systemctl stop`.
- **Nhầm `reload` với `daemon-reload`.** `daemon-reload` bảo systemd đọc lại **tệp unit**, không đụng tới cấu hình của dịch vụ.
