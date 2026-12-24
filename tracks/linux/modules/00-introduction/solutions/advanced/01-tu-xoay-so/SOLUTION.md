# Lời giải: Tự xoay xở với lệnh chưa gặp

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đếm | `wc -l truyen.txt` (hoặc `-w`, `-m`) | `wc -l < truyen.txt > tra-loi.txt` |
| Ngày trong tuần | `date -d 2031-05-04 +%A` | `date --date='2031-05-04' '+%A'` |
| Dãy số | `seq 7 5 107` | Vòng lặp `for`, hoặc brace `{7..107..5}` |
| Xem cuối | `tail -n 6 nhat-ky.txt` | `tail -6 nhat-ky.txt` |
| So sánh | `diff ban-1.txt ban-2.txt` | Lọc dòng `>` bằng `grep` và `cut` |

## Chỗ hay sai

- **`wc -c` khi cần đếm ký tự.** `-c` đếm byte. Chữ tiếng Việt có dấu chiếm hai hoặc ba byte, nên số lớn hơn.
- **`date +%a`** in `Mon`, còn `%A` in `Monday`.
- **`seq 7 107 5`.** Bước nhảy nằm giữa: đầu, bước, cuối.
- **Nhầm hai phía của `diff`.** `<` là tệp thứ nhất, `>` là tệp thứ hai.
