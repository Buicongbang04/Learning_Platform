# Lời giải: Hỏi đáp trên sổ bán hàng

```bash
cut -d, -f3 so.csv | sort | uniq -c | sort -nr | head -3
grep '^2026-03' so.csv | cut -d, -f3 | sort -u | wc -l
comm -23 <(grep '^2026-03' so.csv | cut -d, -f3 | sort -u) <(grep '^2026-04' so.csv | cut -d, -f3 | sort -u)
cut -d, -f1 so.csv | sort | uniq -c | sort -nr | head -3 | tr -s ' ' | cut -d' ' -f3
cut -d, -f2 so.csv | sort | uniq -d
grep ',Tuổi thơ,' so.csv | sort -t, -k5,5nr | head -1 | cut -d, -f2
```

Cách khác cũng đạt: `sed 's/^ *[0-9]* //'` để bỏ cột số lần; `grep -vxFf b a` thay cho `comm -23`; xếp trước rồi mới lọc.

## Chỗ hay sai

- **Tìm dòng trùng trên cả dòng.** Hai lần nhập cùng một mã có thể lệch số lượng, nên phải cắt cột mã ra trước.
- **`comm` với danh sách còn lặp.** Khách mua ba lần tháng này và một lần tháng sau vẫn hiện ra hai lần ở cột "chỉ bên trái".
- **`grep 'Tuổi thơ'`.** Khớp cả "Tuổi thơ dữ dội". Thêm hai dấu phẩy, hoặc dùng `awk -F, '$4 == "Tuổi thơ"'` ở module 07.
- **CSV có dấu phẩy nằm trong nháy kép.** `cut` không hiểu nháy. Sổ này không có trường hợp đó; gặp thì cần công cụ đọc CSV thật.
