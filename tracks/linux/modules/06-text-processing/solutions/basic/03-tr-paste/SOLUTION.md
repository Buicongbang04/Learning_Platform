# Lời giải: Đổi ký tự và ghép cột

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Windows | `tr -d '\r' < ds.txt > /tmp/sach`, rồi `mv` | `sed -i 's/\r$//'` |
| Chữ hoa | `tr 'a-z' 'A-Z' < ma.txt` | `${x^^}` trong vòng lặp |
| Canh cột | `tr -s ' ' ','` | `sed 's/  */,/g'` |
| Ghép cột | `paste -d, ten.txt gia.txt` | `paste` rồi đổi Tab |
| Một dòng | `paste -sd,` | `tr '\n' ','` rồi bỏ dấu cuối |
| Bỏ Tab | `expand -t 4` | `sed 's/\t/    /g'` |
| Từ nhiều nhất | `tr` hai lần, rồi `sort \| uniq -c \| sort -nr` |  |

## Chỗ hay sai

- **`tr ... < ds.txt > ds.txt`.** Shell làm rỗng tệp trước khi `tr` đọc.
- **Nghĩ `tr` thay cả từ.** `tr 'abc' 'xyz'` đổi từng ký tự a thành x, b thành y, c thành z. Thay cả từ là việc của `sed`.
- **`tr` với chữ có dấu.** Bản GNU làm theo byte, nên `tr 'đ' 'd'` biến `đ` thành `dd` và làm hỏng những chữ khác như `ă`. Dùng `sed 's/đ/d/g'`.
