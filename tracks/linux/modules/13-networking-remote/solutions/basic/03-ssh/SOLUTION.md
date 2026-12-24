# Lời giải: SSH hằng ngày

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Vào bằng khoá | `ssh-keygen`, `ssh-copy-id kho` | Nối nội dung `.pub` vào `~/.ssh/authorized_keys` trên kho |
| Khoá bị từ chối | `chmod 600` khoá riêng; `chmod go-w` thư mục nhà, `~/.ssh` và `authorized_keys` trên kho | `chmod 700`, `600` cho gọn |
| Tên ngắn | Khối `Host quan` trong `~/.ssh/config` |  |
| Lệnh ở xa | `ssh kho 'LỆNH' > so.txt` | Vào kho đếm, về ghi lại |
| Đồng bộ | `rsync -a --delete kho:anh/ anh-kho/` | Xoá đích rồi `scp -rp`; `tar` qua ssh |
| Khoá máy đổi | `ssh-keygen -R kho`, nối lại, so dấu vân tay | `ssh-keyscan`, `ssh-keygen -lf`, thay đúng một dòng |
| Đường hầm | `ssh -fN -L CỔNG:127.0.0.1:8000 kho` | Để chạy trong một cửa sổ khác, không có `-f` |

## Chỗ hay sai

- **Chép đè `authorized_keys`.** Người khác mất đường vào. Luôn nối thêm (`>>`), `ssh-copy-id` làm đúng việc đó.
- **Sửa quyền ở máy mình rồi thôi.** Quyền sai ở máy bên kia cho đúng một triệu chứng: vẫn hỏi mật khẩu.
- **Quên dấu `/` cuối nguồn của `rsync`.** Bạn được `anh-kho/anh/`, còn tệp thừa trong `anh-kho` vẫn nguyên, dù có `--delete`.
- **Xoá cả `known_hosts` hoặc tắt việc kiểm tra.** Cảnh báo biến mất, và lần sau có kẻ giả mạo thật bạn cũng không thấy.
- **Hiểu `127.0.0.1` trong `-L` là máy mình.** Nó là 127.0.0.1 nhìn từ máy ở xa.
