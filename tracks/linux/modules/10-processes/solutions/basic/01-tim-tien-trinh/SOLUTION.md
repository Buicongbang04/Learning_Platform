# Lời giải: Tìm và đọc tiến trình

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tìm PID | `pgrep -x may-in` | `ps -C may-in -o pid=` |
| Tham số | `pgrep -a phuc-vu` | `/proc/PID/cmdline` |
| Tốn RAM | `ps aux --sort=-rss` | `top`, bấm `M` |
| Tốn CPU | `ps -C tinh-toan -o pid,%cpu --sort=-%cpu` | `top`, bấm `P` |
| Tiến trình cha | `ps -o ppid= -C bi-goi` | `pstree -p` |
| Đang ghi | `ls -l /proc/PID/fd` | `lsof -p PID` |

## Chỗ hay sai

- **`pgrep` không có `-x`.** Nó khớp một phần tên, nên trả về cả hàng xóm.
- **`ps aux | grep tên`.** Chính lệnh `grep` cũng hiện ra. Dùng `pgrep -a`.
- **Nhìn `VSZ` thay cho `RSS`.** Một chương trình xin 10 GB mà chưa chạm tới thì chưa tốn RAM.
