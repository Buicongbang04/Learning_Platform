# Lời giải: Đọc và đặt quyền

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đọc quyền | `stat -c %a` | Tự cộng 4, 2, 1 từ `ls -l` |
| Đặt quyền | `chmod 640 t` | `chmod u=rw,g=r,o= t` |
| Chạy được | `chmod u+x don.sh` | Tính số rồi `chmod 740` |
| Vào được | `chmod u+x kin` | `chmod 700 kin` |
| Bỏ ghi | `chmod -R go-w du-an` | `find -perm /022 -exec chmod go-w {} +` |
| Mặc định | `umask 077` trong `~/.bashrc` | `umask u=rwx,go=` |

## Chỗ hay sai

- **`chmod 777` cho xong.** Ai trên máy cũng sửa được tệp, kể cả một dịch vụ bị chiếm. Luôn hỏi: ai cần, và cần quyền gì?
- **`chmod -R 755`.** Mọi tệp dữ liệu thành chương trình chạy được.
- **Đọc nhầm hai nghĩa của `x`.** Với tệp là chạy, với thư mục là đi vào.
- **Hiểu ngược `umask`.** Nó là phần bị **bỏ đi**: `077` bỏ hết quyền của nhóm và người khác.
