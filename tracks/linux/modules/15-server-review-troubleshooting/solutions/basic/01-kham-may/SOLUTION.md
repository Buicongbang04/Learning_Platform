# Lời giải: Khám một máy lạ

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Khởi động lại | `last reboot -s -7days` | `journalctl --list-boots` khi journal được giữ lại |
| RAM còn | `free -m`, cột `available` | `MemAvailable` trong `/proc/meminfo` |
| Ai đang vào | `w` | `who` |
| Chương trình lạ | `sudo ss -tlnp`, rồi `readlink /proc/PID/exe` | `sudo lsof -iTCP -sTCP:LISTEN` |
| Vừa cài | `grep ' upgrade ' /var/log/dpkg.log` | `/var/log/apt/history.log` |
| Báo cáo | `hostname`, `uname -r`, `nproc`, `free -m`, `df`, `systemctl --failed` |  |

## Chỗ hay sai

- **Hoảng vì cột `free` gần bằng 0.** RAM trống là RAM bỏ phí, nên kernel dùng nó làm bộ nhớ đệm. Nhìn cột `available`.
- **Tin tên tiến trình.** Chương trình nào cũng tự đặt tên được. Nhìn `/proc/PID/exe`.
- **Sửa ngay khi vừa vào máy.** Chưa biết máy đang thế nào thì mọi thay đổi đều làm mất dấu vết.
