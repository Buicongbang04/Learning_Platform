# Lời giải: Tạo và quản lý tài khoản

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tạo user | `useradd -m -s /bin/bash` | `adduser` |
| Tạo nhóm | `groupadd`, `usermod -aG` | `gpasswd -M a,b nhom` |
| Thêm nhóm | `usermod -aG` | `gpasswd -a` |
| Khoá | `usermod -L` | `passwd -l` |
| Đăng nhập được | `awk -F:` trên `/etc/passwd` | `getent passwd \| grep -v` |
| Bàn giao | `find -user … -exec chown`, `userdel -r` | `chown -R --from=` |

## Chỗ hay sai

- **`usermod -G` không có `-a`.** Thay sạch danh sách nhóm phụ.
- **`useradd` không có `-m`.** User đăng nhập vào mà không có thư mục nhà.
- **Xoá user trước khi bàn giao.** Tệp chỉ còn số UID. Tệ hơn, user mới tạo sau này có thể nhận đúng số đó và thành chủ của chúng.
- **`passwd -d`.** Lệnh này **xoá** mật khẩu, tức có thể đăng nhập không cần mật khẩu. Khoá là `-l`.
