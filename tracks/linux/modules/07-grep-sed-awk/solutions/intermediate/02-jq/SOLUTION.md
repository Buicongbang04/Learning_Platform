# Lời giải: Đọc JSON bằng jq

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Lấy trường | `jq -r '.[].ten'` | `jq -r '.[] \| .ten'` |
| Hết hàng | `select(.ton == 0 and (.ngung_ban \| not))` | Hai `select` nối nhau |
| Ra CSV | `[.ma, .khach, .tien] \| @csv` | Tự ghép chuỗi có nháy |
| Log JSON | `select(.muc == "error") \| .dich_vu`, rồi `sort \| uniq -c` | `jq -s` với `group_by` |
| Sửa cấu hình | `jq '.gioi_han.toi_da = 50' t > /tmp/moi`, rồi `mv` | `--argjson` |
| Tổng lồng nhau | `[.hang[] \| .sl * .gia] \| add` | `map(...) \| add` |

## Chỗ hay sai

- **`jq ... t.json > t.json`.** Tệp trống trước khi `jq` đọc. Cấu hình mất trắng.
- **Quên `-r`.** Chuỗi vẫn còn nháy kép, lệnh sau trong pipe nhận dữ liệu sai.
- **`join(",")` thay cho `@csv`.** Tên có dấu phẩy làm lệch cột.
- **`grep error` trên log JSON.** Khớp cả chữ "error" nằm trong nội dung tin.
