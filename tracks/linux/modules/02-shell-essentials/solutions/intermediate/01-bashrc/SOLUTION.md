# Lời giải: Cấu hình shell bằng .bashrc

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Giữ lại biến | `echo 'export EDITOR=vim' >> ~/.bashrc` | Thêm bằng `nano` |
| Nạp lại | `source ~/.bashrc` | `. ~/.bashrc` |
| PATH vĩnh viễn | `echo 'export PATH="$PATH:$HOME/x/bin"' >> ~/.bashrc` | `PATH+=:$HOME/x/bin` |
| Tệp hỏng | `bash -n ~/.bashrc`, rồi `nano +DÒNG ~/.bashrc` | Xoá cả đoạn thêm hôm qua |
| Khi đăng nhập | Thêm `echo` vào `~/.profile` | `shopt -q login_shell && echo ...` trong `~/.bashrc` |

## Chỗ hay sai

- **`>` thay cho `>>`.** Cả tệp cũ biến mất. Bản mẫu nằm ở `/etc/skel/.bashrc`.
- **Nháy kép quanh dòng có `$PATH`.** Giá trị PATH lúc này bị ghi cứng vào tệp. Sau này hệ thống thêm thư mục mới thì shell của bạn không biết.
- **Tạo `~/.bash_profile` mà quên gọi `~/.profile`.** Bash chỉ đọc tệp đầu tiên tìm thấy, nên `~/.profile` và cả `~/.bashrc` bị bỏ qua khi đăng nhập.
- **Lỗi báo ở dòng cuối tệp.** `unexpected end of file` nghĩa là có khối `if`, `for` hoặc dấu nháy mở ở đâu đó phía trên mà chưa đóng.
