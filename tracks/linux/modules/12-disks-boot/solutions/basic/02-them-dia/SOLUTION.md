# Lời giải: Thêm một ổ đĩa

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Phân vùng | `parted -s /dev/vdb mklabel gpt mkpart kho ext4 1MiB 100%` | `fdisk`, `sgdisk -n 1:0:0` |
| Định dạng | `mkfs.ext4 -L KHO /dev/vdb1` | `e2label` sau |
| Gắn | `mkdir`, `mount` | `mount --mkdir` |
| Gắn mãi | `UUID=…` trong `/etc/fstab` | `LABEL=…` |
| Gỡ ra | `fuser -vm`, dừng, `umount`, sửa `fstab` | `fuser -km` |
| Trọn bộ | Cả chuỗi, `chown` sau khi gắn | Định dạng cả đĩa |

## Chỗ hay sai

- **`mkfs` nhầm đĩa.** Không có hoàn tác. Chạy `lsblk -f` ngay trước đó và đọc lại tên.
- **`/dev/vdb1` trong `fstab`.** Thêm một đĩa, tên đổi, và máy gắn nhầm hoặc không khởi động được.
- **Sửa `fstab` xong khởi động lại luôn.** Thử `mount -a` trước. Lỗi ở đây bạn còn sửa dễ.
- **`chown` trước khi `mount`.** Bạn đổi chủ của thư mục bị che, không phải của đĩa.
