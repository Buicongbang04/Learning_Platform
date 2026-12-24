# Lời giải: Tự tra cứu

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tuỳ chọn | `man sort`, gõ `/numerical` | `sort --help \| grep -i numerical` |
| Tìm lệnh | `apropos reverse` | `man -k reverse` |
| Chương nào | `man -f passwd` | `whatis passwd` |
| Builtin | `help read` | `man bash`, mục SHELL BUILTIN COMMANDS |
| Là gì | `type -t cd vim ls echo` | `type` và đọc từng dòng |

Ghi một tuỳ chọn vào tệp bằng `echo -n > tra-loi.txt` sẽ cho tệp rỗng, vì `echo` hiểu `-n` là tuỳ chọn của nó. Dùng `echo ' -n'` (dấu cách thừa được bỏ qua) hoặc `printf '%s\n' -n`.

## Chỗ hay sai

- **`man cd` không có gì.** `cd` là builtin, dùng `help cd`.
- **`type -t` in `alias` cho `ls`.** Đúng vậy: Debian đặt sẵn alias tô màu, và alias được xét trước tệp chương trình.
