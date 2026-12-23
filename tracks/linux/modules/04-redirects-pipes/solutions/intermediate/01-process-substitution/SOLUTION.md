# Lời giải: Process substitution và hai luồng riêng

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Khác nhau gì | `diff <(sort cu.txt) <(sort moi.txt)` | `sort cu.txt moi.txt \| uniq -u` |
| Chung nhau | `comm -12 <(sort lop-a.txt) <(sort lop-b.txt)` | `sort lop-a.txt lop-b.txt \| uniq -d` |
| Hai lệnh | `comm -23 <(may-a \| sort) <(may-b \| sort)` | `diff` rồi lọc dòng `<` |
| Vòng lặp | `done < kq.txt` | `shopt -s lastpipe` ở đầu script |
| Hai luồng | `may-quet 2> >(sort -u > loi.txt) \| sort > ket-qua.txt` | Ghi ra `/tmp` rồi sắp xếp từng tệp |

## Chỗ hay sai

- **Nhớ nhầm ý nghĩa số của `comm`.** Số là cột bị **giấu**. `-12` giấu hai cột riêng, còn lại phần chung.
- **`< (lệnh)` có dấu cách.** Phải viết liền `<(`. Trong `done < <(lệnh)` có hai dấu `<`: một là chuyển hướng, một thuộc về `<(`.
- **`uniq -d` khi một tệp tự có dòng trùng.** Khi đó dòng trùng trong cùng một tệp cũng bị coi là chung. Dùng `sort -u` cho từng bên trước.
