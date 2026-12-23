# Lời giải: Đọc log bằng journalctl

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Mã lỗi | `journalctl -u thu-tien -n 20` | Thêm `-p err` |
| Đếm lỗi | `journalctl -u giao-hang -p err -o cat \| wc -l` | `-o json \| wc -l` |
| Khoảng giờ | `--since 14:30 --until 15:10` | Ghi cả ngày lẫn giờ |
| Lần trước | `journalctl -b -1 -u dem-so` |  |
| Giới hạn | `SystemMaxUse=` trong `journald.conf.d`, `restart systemd-journald` | Sửa thẳng `journald.conf` |

## Chỗ hay sai

- **`grep error` thay cho `-p err`.** Mức là một trường riêng của mỗi dòng log, không phải chữ trong nội dung.
- **Quên `-b` khi máy đã khởi động nhiều lần.** Không có nó, `journalctl` trộn log của mọi lần khởi động.
- **`--vacuum-size` một lần rồi thôi.** Log lại đầy sau vài tuần.
