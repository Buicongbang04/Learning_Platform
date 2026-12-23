# Lời giải: Sắp xếp và đếm

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Cột số | `sort -t, -k2,2nr` | `sort -t, -k2,2n \| tac` |
| Hai cột | `sort -k1,1 -k3,3nr` | Xếp hai lần, lần sau thêm `-s` (stable) |
| Dung lượng | `sort -hr \| head -3` | `sort -h \| tail -3 \| tac` |
| Bị lặp | `sort \| uniq -d` | `uniq -c` rồi lọc |
| Một lần | `sort \| uniq -u` | `uniq -c` rồi lọc số 1 |
| Đếm loại | `cut -d, -f2 \| sort \| uniq -c \| sort -nr` |  |

## Chỗ hay sai

- **Thiếu `-n`.** So theo chữ thì `9` đứng sau `100`, vì `9` lớn hơn `1`.
- **`uniq` không có `sort` phía trước.** Nó chỉ so với dòng ngay trên.
- **`uniq` và `uniq -u` là hai việc khác nhau.** Không có `-u`: mỗi dòng in một lần. Có `-u`: bỏ hẳn những dòng bị lặp.
- **`sort -k2` cho dữ liệu nhiều cột.** Khoá kéo tới cuối dòng, nên cột 3 cũng ảnh hưởng kết quả.
