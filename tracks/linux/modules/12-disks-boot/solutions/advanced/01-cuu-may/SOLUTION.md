# Lời giải: Cứu máy không khởi động được

Ba cách vào một máy không lên, từ nhẹ tới nặng:

| Cách | Khi nào | Làm |
| --- | --- | --- |
| Chế độ cấp cứu tự hiện | systemd chạy được nhưng một đĩa hay mốc quan trọng hỏng | Gõ mật khẩu root |
| `systemd.unit=rescue.target` trong GRUB | Muốn vào chế độ tối thiểu có chủ ý | `e`, thêm vào dòng `linux`, Ctrl-X |
| `init=/bin/bash` trong GRUB | Mất mật khẩu, hoặc systemd cũng hỏng | `e`, thêm vào dòng `linux`, Ctrl-X |

fstab hỏng:

```bash
grep srv/kho /etc/fstab; lsblk -f
vi /etc/fstab
mount -a && systemctl reboot
```

Quên mật khẩu, sau khi vào bằng `init=/bin/bash`:

```bash
mount -o remount,rw /
passwd
sync; exec /sbin/init
```

Tham số sai trong dòng boot: xoá nó trong menu GRUB để máy lên được một lần, rồi sửa `/etc/default/grub` và chạy `update-grub`.

Cách khác cũng đạt: đặt cấu hình GRUB trong một tệp riêng ở `/etc/default/grub.d/`, tên xếp sau những tệp có sẵn; `systemctl default` để tiếp tục khởi động mà không cần khởi động lại.

## Chỗ hay sai

- **Quên `mount -o remount,rw /`.** Ổ gốc đang chỉ đọc, `passwd` báo "Authentication token manipulation error".
- **Tắt nóng ngay sau khi đổi mật khẩu.** Dữ liệu chưa xuống đĩa. `sync` trước.
- **Sửa trong menu GRUB rồi thôi.** Lần sau máy lại hỏng y như cũ.
- **Sửa thẳng `grub.cfg`.** Chạy được, cho tới lần cập nhật kernel đầu tiên.
