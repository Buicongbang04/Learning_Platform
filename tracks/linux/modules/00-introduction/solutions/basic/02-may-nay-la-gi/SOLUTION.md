# Lời giải: Máy này là gì

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Bản phân phối | `cat /etc/os-release`, rồi `echo` giá trị | `grep`, `cut` và `tr` để tách tự động |
| Nhân | `uname -r`, `-m` hoặc `-s`, tuỳ câu hỏi | |
| Tôi là ai | `id` | `whoami`, `id -u`, `groups` |
| Họ hàng | Đọc `ID` và `ID_LIKE` | |
| Lệnh ở đâu | `type vim`, hoặc `type -P vim > tra-loi.txt` | `which`, `command -v` |
| Lệnh của Bash | `type cd ls cat mv` | `help` liệt kê mọi builtin |

## Chỗ hay sai

- **Ghi cả dấu nháy.** Trong `os-release`, dấu nháy chỉ bao quanh giá trị, không thuộc về giá trị.
- **`type vim > tra-loi.txt`** ghi cả câu `vim is /usr/bin/vim`. Đề cần đường dẫn.
- **Fedora không có `ID_LIKE`.** Khi đó nhìn `ID`.
