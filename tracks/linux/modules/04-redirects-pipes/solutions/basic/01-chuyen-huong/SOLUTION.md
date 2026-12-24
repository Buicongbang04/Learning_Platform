# Lời giải: Chuyển hướng dữ liệu vào và ra

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Ghi và nối | `>` lần đầu, `>>` hai lần sau | `{ a; b; c; } > do.txt` |
| Tách lỗi | `kiem-kho > ket-qua.txt 2> loi.txt` | Đảo thứ tự hai phép chuyển hướng |
| Gộp cả hai | `kiem-kho > tat-ca.txt 2>&1` | `kiem-kho &> tat-ca.txt` |
| Bỏ lỗi | `cat kho/* > gop.txt 2> /dev/null` | |
| Đưa vào | `tinh-tong < so.txt > tong.txt` | `cat so.txt \| tinh-tong` |
| Chỉ lỗi | `kiem-kho 2> loi.txt > /dev/null` | `kiem-kho 2>&1 > /dev/null \| cat > loi.txt` |

## Chỗ hay sai

- **`> tat-ca.txt 2> tat-ca.txt`.** Hai đường mở tệp riêng rẽ, mỗi đường có vị trí ghi của nó, nên chúng đè lên nhau. Dùng `2>&1` để cả hai chung một vị trí.
- **`2>&1 > tep`.** Lỗi vẫn ra màn hình. Đọc từ trái sang phải là thấy.
- **`2 > tep`** (có dấu cách). Bash hiểu `2` là một tham số của lệnh.
