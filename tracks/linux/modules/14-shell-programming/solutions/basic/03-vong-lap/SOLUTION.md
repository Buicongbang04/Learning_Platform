# Lời giải: Vòng lặp

| Nhiệm vụ | Vòng lặp | Cách khác cũng đạt |
| --- | --- | --- |
| Mọi tệp | `for f in "$1"/*.txt` | `shopt -s nullglob`; `find … -print0` với `read -d ''` |
| Từng dòng | `while IFS=, read -r ten so` | Cả script là một dòng `awk` |
| Thử lại | `for ((i = 1; i <= lan; i++))` | `until "$@"; do …; done` |
| Mười hai tháng | `for t in {01..12}` | `seq -w 1 12` |
| Chờ tệp | `until [ -e "$1" ]` cùng `SECONDS` | Đếm lần, mỗi lần `sleep 1` |

Các lời giải đầy đủ hiện khi bạn gõ `hint` tới cuối trong phòng tập.

## Chỗ hay sai

- **`for f in $(ls …)`.** Tên có dấu cách bị cắt làm đôi. Để shell tự mở `*.txt`.
- **`lệnh | while read …` rồi dùng biến sau vòng lặp.** Vòng lặp chạy ở một shell con, biến mất theo nó. Dùng `while … done < tệp` hoặc `done < <(lệnh)`.
- **Quên `-r` ở `read`.** Dấu `\` trong dữ liệu bị nuốt.
- **Lấy `$?` sau một lệnh khác.** `echo` xen vào giữa là `$?` thành mã của `echo`. Cất vào biến ngay.
