# Lời giải: Tính toán trên cột bằng awk

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đảo cột | `awk '{print $3, $1}'` | Vòng `while read -r a b c` |
| Lọc số | `awk -F, 'NR > 1 && $4 < 20'` | `tail -n +2` trước |
| Tổng tiền | `awk -F, 'NR > 1 {t += $2 * $3} END {print t}'` | Vòng lặp với `$((...))` |
| Trung bình | `awk '$2 != "NA" {t += $2; n++} END {printf ...}'` | `grep -v NA` trước |
| Cột cuối | `awk '{print $NF}'` | `rev \| cut \| rev` |
| Thiếu cột | `awk -F, 'NF != 5 {print NR}'` | `grep -vnE` |

## Chỗ hay sai

- **Nháy kép quanh chương trình awk.** Shell thay `$1` bằng tham số của nó, thường là rỗng.
- **Chia cho `NR` khi có dòng bị bỏ qua.** Đếm riêng số dòng đã cộng.
- **`NF` và `$NF`.** `NF` là số cột, `$NF` là giá trị của cột cuối.
- **Quên `-F,`.** Cả dòng CSV thành một cột, `$2` trống.
