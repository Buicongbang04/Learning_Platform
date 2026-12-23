# Lời giải: tee, here-doc và here-string

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Vừa xem vừa lưu | `kiem-ke \| tee kiem-ke.txt` | `kiem-ke > >(tee kiem-ke.txt)` |
| Nối thêm | `kiem-ke \| tee -a nhat-ky.txt` | `tee /dev/tty >> nhat-ky.txt` |
| Giữa đường | `kiem-ke \| tee goc.txt \| sort > xep.txt` | Ghi `goc.txt` rồi `sort goc.txt` |
| Nhiều dòng | `cat > x.conf << 'HET'` | `printf '%s\n' '...' '...'` |
| Có nội suy | `cat > thu.txt << HET` | `echo` với nháy kép, xuống dòng bên trong |
| Một chuỗi | `ma-hoa <<< 'mai gap'` | `echo 'mai gap' \| ma-hoa` |

## Chỗ hay sai

- **Quên nháy ở `<< 'HET'`.** `$5` là tham số thứ năm của shell, đang trống, nên dòng giá mất số.
- **Chữ `HET` bị thụt vào.** Bash không nhận ra và tiếp tục chờ. Dấu nhắc vẫn là `>`. Gõ `HET` sát lề, hoặc Ctrl-C.
- **`<<< mai gap` không có nháy.** Chỉ chữ đầu là chuỗi, các chữ sau thành tham số của lệnh.
