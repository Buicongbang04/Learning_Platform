# Lời giải: Chọn nhiều tệp bằng glob và brace

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Hai đuôi | `cp anh/*.{jpg,png} web` | `cp anh/*.jpg anh/*.png web` |
| Một chữ số | `mv bao-cao/tuan-?.txt dau-nam` | `tuan-[0-9].txt` |
| Bắt đầu bằng số | `rm nhap/[0-9]*` | `rm nhap/[[:digit:]]*` |
| Trừ ra | `mv hop-thu/[!t]* khac` | `[^t]*`; hoặc chuyển hết rồi đưa nhóm `t*` về |
| Bản sao nhanh | `cp duong/dan/tep{,.bak}` | Gõ đủ hai đường dẫn |
| Tệp tên `*` | `rm la/'*'` | `rm la/\*`, `rm la/[*]` |

## Chỗ hay sai

- **`*jpg*` thay cho `*.jpg`.** Mẫu rộng trúng cả `bien.jpg.bak` và `anh-jpg.txt`.
- **`*[0-9]*` thay cho `[0-9]*`.** Mẫu đầu trúng mọi tên có số ở bất kỳ đâu.
- **`rm la/*` cho tệp tên `*`.** Shell thay `*` bằng mọi tên trong thư mục, và bạn mất hết.
