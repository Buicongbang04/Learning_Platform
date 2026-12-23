# Lời giải: Nối bảng và chia tệp

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Nối bảng | `join -t, <(sort khach.csv) <(sort diem.csv)` | Ghi hai tệp đã sort ra `/tmp` rồi `join` |
| Mồ côi | `join -t, -v 1 ... \| cut -d, -f1 \| sort -u` | `comm -23` trên hai danh sách mã |
| Giữ hết | `join -t, -a 1 -e 0 -o 0,1.2,2.2 ...` | Nối phần khớp với phần không khớp |
| Chia dòng | `split -l 250 lon.csv phan/lon-` | `split -d -a 3` |
| Ráp lại | `cat manh/* > phim.bin` | Vòng lặp trên glob |
| Chia cỡ | `split -b 100K -d sao-luu.bin gui/p-` | Viết cỡ bằng byte |

## Chỗ hay sai

- **`join` trên tệp chưa sort.** Nó báo "is not sorted" và bỏ sót dòng, nhưng vẫn in ra một phần kết quả nên dễ tưởng là đúng.
- **`-e 0` mà không có `-o`.** `join` không biết dòng đáng ra có bao nhiêu cột, nên không điền gì.
- **`split` không ghi số dòng.** Mặc định là 1000 dòng mỗi tệp.
- **Ráp mảnh không kiểm lại.** Tệp nhị phân ráp sai thứ tự vẫn có đúng số byte. Luôn so mã băm.
