# Lời giải: Tìm tệp bằng find

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Theo tên | `find du-an -iname '*.csv' > ds.txt` | `shopt -s globstar nocaseglob`, `ls du-an/**/*.csv` |
| Chỉ thư mục | `find du-an -type d -name 'mau*'` | `ls -d` với glob có `/` ở cuối |
| Theo cỡ | `find du-an -type f -size +80k` | `-size +81920c` |
| Theo giờ | `find du-an -type f -mmin -90` | `-newermt '90 minutes ago'` |
| Loại trừ | `find du-an \( -name '*.log' -o -name '*.tmp' \) ! -path 'du-an/luu-tru/*'` | `-prune`, hoặc lọc bằng `grep -v` |
| Một tầng | `find du-an -maxdepth 1 -type f -name '.*' \| wc -l` | |

## Chỗ hay sai

- **Quên nháy quanh mẫu.** `find . -name *.txt` để shell thay `*.txt` trước. Có một tệp khớp thì tìm sai, có nhiều tệp khớp thì báo lỗi.
- **`-size +80` không có đơn vị.** Mặc định đơn vị là khối 512 byte, không phải KB.
- **`-mtime -90`** là 90 ngày, không phải 90 phút.
- **`-o` không có ngoặc.** `-name A -o -name B ! -path C` được hiểu là `A hoặc (B và không C)`.
