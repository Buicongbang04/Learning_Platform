# Lời giải: Đổi tên hàng loạt

```bash
for f in anh-quet/*.jpeg; do mv "$f" "${f%.jpeg}.jpg"; done
```

| Nhiệm vụ | Phần tạo tên mới | Cách khác cũng đạt |
| --- | --- | --- |
| Đổi đuôi | `"${f%.jpeg}.jpg"` | `$(basename "$f" .jpeg).jpg` |
| Bỏ tiền tố | `"${f#"Copy of "}"` | `"${f:8}"`, tính theo độ dài |
| Dấu cách | `"${f// /-}"` | `tr ' ' '-'` |
| Chữ thường | `"${f,,}"` | `tr A-Z a-z` |
| Thêm số 0 | `"chuong-$(printf '%03d' "$n").txt"` | Hai vòng: một cho số 1 chữ số, một cho 2 chữ số |
| Không đè | `mv -n` | Kiểm `[ -e "$g" ]` trước |
| Mọi tầng | `globstar` | `find -exec bash -c '...' _ {} \;` |

## Chỗ hay sai

- **`mv *.jpeg *.jpg`.** `mv` không hiểu mẫu. Shell thay cả hai mẫu thành danh sách tên, và `mv` coi tên cuối cùng là đích.
- **Thiếu nháy quanh `$f`.** Tên có dấu cách bị tách thành nhiều tham số.
- **`${f/.jpeg/.jpg}` thay cho `${f%.jpeg}`.** Nó thay chỗ khớp đầu tiên ở bất kỳ đâu, nên `mau.jpeg.txt` cũng bị đổi.
- **Cắt đầu tên khi `$f` còn kèm thư mục.** `tai-ve/Copy of a` không bắt đầu bằng `Copy of`. `cd` vào trước cho gọn.
- **Chạy lại vòng lặp thêm số 0.** `printf '%03d' 010` in ra `008`, vì số có 0 đứng đầu là hệ 8. Các chương sẽ đè lên nhau. Dùng `$((10#$n))` và `mv -n`.
- **Đổi tên cả thư mục `cu.htm`.** Các đường dẫn bên trong nó lập tức sai. Thêm `[ -f "$f" ] &&` hoặc `-type f`.
- **Lặp trên `$(ls)` hay `$(find ...)`.** Kết quả bị tách ở dấu cách. Lặp trên glob, hoặc dùng `-print0`.
