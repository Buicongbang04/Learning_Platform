# Lời giải: Chủ sở hữu và ai đọc được gì

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Giao thư mục | `chown -R ten:web /srv/web` | `chown -R`, `chgrp -R` |
| Cho nhóm | `chgrp`, `chmod 660` | `chown :nhom`, `chmod u=rw,g=rw,o=` |
| Ai đọc được | `sudo -u TÊN test -r` | Suy từ `ls -l` và `id` |
| Đường đi | `namei -l`, `chmod o+x` | `chmod 755` hai thư mục |
| Chép giữ nguyên | `cp -a` | `tar` nối `tar -xp` |
| Khoá SSH | `chmod 700`, `chmod 600` | `chmod go-rwx` |

## Chỗ hay sai

- **Cộng dồn quyền.** Chủ của tệp quyền `044` không đọc được, dù "người khác" đọc được.
- **Chỉ nhìn quyền của tệp.** Một thư mục cha thiếu `x` là đủ chặn mọi thứ bên dưới.
- **`cp -r` khi sao lưu bằng root.** Mọi thứ thành của root, và ứng dụng không đọc được bản khôi phục.
- **`chmod -R 600 ~/.ssh`.** Thư mục mất `x`, chính bạn cũng không vào được.
