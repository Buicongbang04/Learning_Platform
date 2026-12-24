# Lời giải: Đọc tình trạng đĩa

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đĩa trống | `lsblk -f` | `lsblk -no NAME` |
| Chiếm chỗ | `sudo du -sh /srv/kho/* \| sort -h` | `ncdu` |
| Hết inode | `df -i` | Thử `touch` ở từng nơi |
| UUID | `lsblk -no UUID` | `blkid -s UUID -o value` |
| Cùng inode | `find -samefile` | `find -inum` |

## Chỗ hay sai

- **Chạy `du` không có `sudo` và bỏ qua dòng "Permission denied".** Chỗ bạn không đọc được có thể chính là chỗ đầy.
- **Chỉ xem `df -h`.** Hết inode cũng báo "No space left on device".
- **Nhầm UUID với PARTUUID.** Cái đầu của filesystem, cái sau của phân vùng.
