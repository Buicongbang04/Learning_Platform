# Lời giải: PATH và nơi shell tìm lệnh

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Chạy tại chỗ | `cong-cu/bao-gio` | `cd cong-cu`, `./bao-gio` |
| Thêm vào PATH | `PATH="$PATH:$HOME/ung-dung/bin"` | Đặt ở đầu |
| Hai bản | `PATH=/opt/moi/bin:$PATH` | |
| PATH hỏng | `PATH=/usr/local/bin:/usr/bin:/bin` | Lưu `cu=$PATH` trước khi nạp |
| Tệp giả | `type -a date` | `which date`, `command -v date` |
| Thư mục riêng | `mkdir ~/bin`, `cp`, `chmod +x`, thêm PATH | `install -D don-nha.sh ~/bin/don-nha` |

## Chỗ hay sai

- **Đường dẫn tương đối trong PATH.** `PATH=$PATH:ung-dung/bin` chỉ đúng khi bạn đang đứng ở thư mục nhà.
- **`"~/bin"` trong nháy.** Dấu `~` chỉ được thay khi nằm ngoài nháy. Bash vẫn tìm ra lệnh vì nó tự hiểu `~` khi dò `PATH`, nhưng `which`, `env` và
  các chương trình khác thì không. Trong nháy hãy dùng `$HOME`.
- **Thêm vào cuối khi muốn ưu tiên.** Shell dừng ở thư mục đầu tiên có tên đó.
