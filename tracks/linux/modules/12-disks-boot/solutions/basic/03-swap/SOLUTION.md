# Lời giải: Swap: chỗ dự phòng cho RAM

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tệp swap | `fallocate`, `chmod 600`, `mkswap`, `swapon` | `dd` thay cho `fallocate` |
| Swap mãi | `/swapfile none swap sw 0 0` |  |
| Đĩa swap | `mkswap /dev/vdc`, `UUID=…` trong `fstab` | `LABEL=…` |
| Bỏ swap | `swapoff`, sửa `fstab`, `rm` | `swapoff -a` |
| Ít swap | Tệp trong `/etc/sysctl.d`, `sysctl --system` | `/etc/sysctl.conf` |

## Chỗ hay sai

- **Xoá tệp swap khi chưa `swapoff`.** Kernel khoá tệp đang dùng: `rm` báo "Operation not permitted", kể cả với root.
- **Để tệp swap quyền 644.** Ai trên máy cũng đọc được bộ nhớ của chương trình khác. `swapon` có cảnh báo.
- **Tin rằng swap thay được RAM.** Nó chậm hơn hàng trăm lần trở lên. Swap đầy lên liên tục nghĩa là máy thiếu RAM.
