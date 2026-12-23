# Lời giải: Biến và dấu nháy

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đặt biến | `loi_nhan='phở bò  số 12'` | `read -r loi_nhan <<< '...'` |
| Cho chương trình con | `export TEN_BAN=Lan` | Gán trước, `export TEN_BAN` sau; `declare -x` |
| Ký tự đặc biệt | `echo '...' > gia.txt` | Here-doc với `<< 'HET'` |
| Kết quả lệnh | `touch nhat-ky-$(date +%F).txt` | `date +%Y-%m-%d` |
| Biến trong tên | `mkdir "${ma}_cu"` | `mkdir "$ma"_cu` |
| Có dấu cách | `ten=$(cat thu-muc.txt)`, `mv "$ten" luu-tru` | `read -r ten < thu-muc.txt` |

## Chỗ hay sai

- **`x = 5`.** Bash hiểu là chạy lệnh `x` với hai tham số.
- **Nháy đơn quanh `$(...)`.** Bạn nhận được đúng các ký tự đó, không phải kết quả của lệnh.
- **Tưởng `echo $x` cho thấy đúng giá trị.** Thiếu nháy thì hai dấu cách liền nhau hiện thành một. Dùng `echo "$x"`.
- **`bash dat-san.sh` rồi đi tìm biến.** Script chạy trong tiến trình con, biến mất cùng nó. Cần `source`.
