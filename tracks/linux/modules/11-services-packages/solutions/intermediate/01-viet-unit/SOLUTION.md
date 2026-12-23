# Lời giải: Viết unit của riêng bạn

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Viết unit | `ExecStart`, `User`, `WantedBy`, rồi `enable --now` | Thêm `Restart=always` |
| Tự lên lại | `Restart=on-failure`, `RestartSec=2` | Drop-in với `Restart=always` |
| Biến môi trường | `EnvironmentFile=/etc/chao.env` | Drop-in; dấu `-` trước đường dẫn cho phép tệp vắng mặt |
| Chỉnh thêm | Tệp trong `nen-anh.service.d/` | `systemctl edit` |
| Mỗi ngày | `.service` cùng `.timer` | `OnCalendar=02:30` |

## Chỗ hay sai

- **Quên `daemon-reload`.** `systemctl status` nhắc "The unit file … changed on disk".
- **`ExecStart` không có đường dẫn đầy đủ.** Viết đầy đủ để không phụ thuộc vào `PATH` của systemd.
- **Dùng cú pháp shell trong `ExecStart`.** `>`, `|`, `&&` không có tác dụng. Cần thì gọi `/bin/bash -c '...'`, hoặc viết script.
- **`enable` service thay vì timer.** Việc chạy mỗi lần khởi động máy, không phải mỗi ngày.
