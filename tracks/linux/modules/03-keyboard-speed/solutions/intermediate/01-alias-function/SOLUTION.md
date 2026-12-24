# Lời giải: Alias và function của riêng bạn

| Nhiệm vụ | Dòng cần có trong `~/.bashrc` | Cách khác cũng đạt |
| --- | --- | --- |
| Alias đầu tiên | `alias xem='ls -lA'` | Function gọi `ls -la "$@"` |
| Alias an toàn | `alias xoa='rm -i'` | `rm -ri`; function |
| Bỏ qua alias | (không cần) `\ls kho > ds.txt` | `command ls`, `/bin/ls` |
| Tạo và vào | `mkcd() { mkdir -p "$1" && cd "$1"; }` | Viết nhiều dòng với từ khoá `function` |
| Lên trên | `len() { local i; for ((i = 0; i < ${1:-1}; i++)); do cd ..; done; }` | Ghép chuỗi `../` bằng `printf` |

## Chỗ hay sai

- **Mất nháy khi `echo` vào tệp.** `echo alias xem='ls -lA' >> ~/.bashrc` ghi ra `alias xem=ls -lA`, vì shell bỏ nháy trước khi `echo` nhận. Bọc cả dòng trong nháy kép.
- **`rm -i -f`.** Tuỳ chọn đứng sau thắng, nên vẫn xoá thẳng.
- **Viết `mkcd` thành script.** Script chạy trong tiến trình con; `cd` ở đó không đổi chỗ đứng của bạn.
- **Function không có nháy quanh `$1`.** Tên có dấu cách tạo ra hai thư mục.
