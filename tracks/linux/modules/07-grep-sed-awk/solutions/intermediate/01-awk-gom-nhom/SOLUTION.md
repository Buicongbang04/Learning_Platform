# Lời giải: Gom nhóm và nối bảng bằng awk

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Theo khách | `awk -F, '{t[$1] += $2} END {for (k in t) print k "," t[k]}' \| sort -t, -k2,2nr` | `-v OFS=,` |
| Đắt nhất | `awk -F, '$3 > cao[$1] {...} END {...}'` | `sort -t, -k1,1 -k3,3nr \| awk -F, '!thay[$1]++'` |
| Nối giá | `awk -F, 'NR == FNR {gia[$1] = $2; next} {...}' gia.csv don.csv` | So `FILENAME` |
| Bỏ trùng | `awk '!thay[$0]++'` | Vòng lặp với `grep -qxF` |
| Tỉ lệ | `printf "%s %.1f\n", k, 100 * d[k] / NR` | `uniq -c` rồi `awk -v n=...` |

## Chỗ hay sai

- **Tin vào thứ tự của `for (k in t)`.** Nó không xác định. Luôn nối với `sort`.
- **Đặt sai thứ tự tệp với `NR == FNR`.** Tệp tra cứu đứng trước, tệp chính đứng sau.
- **Tệp tra cứu trống.** Khi đó `NR == FNR` vẫn đúng ở tệp thứ hai, và không có gì được in ra.
