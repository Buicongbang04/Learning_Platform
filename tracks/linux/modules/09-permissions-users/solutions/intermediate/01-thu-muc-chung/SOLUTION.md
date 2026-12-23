# Lời giải: Thư mục làm việc chung

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Theo nhóm | `mkdir`, `chgrp`, `chmod 2770` | `install -d -g nhom -m 2770` |
| Sửa cây | `chgrp -R`, `chmod -R g+rwX`, `find -type d -exec chmod g+s` | `find` riêng cho thư mục và tệp |
| Hộp thư | `chmod 1777` | `chmod 777` rồi `+t` |
| Chỉ xem | `chgrp -R`, `chmod -R u=rwX,g=rX,o=` | 750 cho thư mục, 640 cho tệp |
| Setuid lạ | `find -perm -4000`, `dpkg -S`, `chmod u-s` |  |

## Chỗ hay sai

- **Chỉ đặt setgid cho thư mục gốc.** Thư mục con có sẵn không được hưởng. Thư mục con tạo **sau** đó thì có.
- **`chmod -R 2775`.** Mọi tệp dữ liệu có thêm quyền chạy và setgid.
- **Setgid không cho nhóm quyền ghi vào tệp mới.** Tệp mới vẫn theo `umask` của người tạo. Muốn cả nhóm sửa được thì mọi người đặt `umask 002`, hoặc dùng ACL mặc định (`setfacl -d`).
- **`dpkg -S /usr/bin/mount` báo không tìm thấy.** Trên Debian 12, `/bin` là link tới `/usr/bin`, nhưng vài gói vẫn ghi đường dẫn cũ `/bin/mount`. Hỏi bằng `dpkg -S bin/mount`.
- **Quên sticky bit.** Quyền ghi vào thư mục đồng nghĩa với quyền xoá mọi tệp trong đó.
