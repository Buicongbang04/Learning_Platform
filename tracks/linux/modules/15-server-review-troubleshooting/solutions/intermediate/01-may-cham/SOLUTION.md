# Lời giải: Máy chậm, dịch vụ hụt hơi

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Bị giết | `journalctl -k`, `MemoryMax=` | Xoá hẳn drop-in đặt giới hạn |
| Hết tệp | `LimitNOFILE=` trong drop-in | Sửa mức mặc định rồi `daemon-reexec` |
| Đĩa bận | `sudo pidstat -d 1` | So `/proc/PID/io` hai lần |
| Bị hãm | `CPUQuota=`, `cpu.stat` | Đặt mức cao hơn trong chính drop-in đó |
| Đang chờ | `sudo ss -tnp state syn-sent` | `sudo lsof -nP -p PID`, `sudo strace -p PID` |

## Chỗ hay sai

- **Đọc log của dịch vụ rồi kết luận "không có gì".** Bị giết từ bên ngoài thì nó không kịp nói. Xem log của kernel và của systemd.
- **Sửa `/etc/security/limits.conf` cho dịch vụ.** Tệp đó áp cho người đăng nhập. Dịch vụ theo `LimitNOFILE=`.
- **Nhìn `%CPU` thấp rồi nói máy không bận.** Dịch vụ có thể đang bị hãm, hoặc đang chờ đĩa hay mạng.
- **Dùng `systemctl set-property` khi đã có drop-in khác.** Nó ghi vào `50-CPUQuota.conf`, còn `tiet-kiem.conf` đọc sau nên thắng. Lúc này chạy, khởi động lại là chậm như cũ.
- **Khởi động lại rồi thôi.** Hết triệu chứng, mất luôn bằng chứng, và nó sẽ quay lại.
