# Lời giải: Nối lệnh bằng pipe

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đếm lượt | `wc -l < cham-cong.txt` | `cat ... \| wc -l` |
| Bao nhiêu người | `sort cham-cong.txt \| uniq \| wc -l` | `sort -u ... \| wc -l` |
| Top ba | `sort ... \| uniq -c \| sort -rn \| head -3` | `sort -n \| tail -3 \| tac` |
| Lớn thứ hai | `lay-so \| sort -rnu \| head -2 \| tail -1` | `sort -n \| uniq \| tail -2 \| head -1` |
| Mã thoát | `tai-du-lieu \| sort > du-lieu.txt; echo ${PIPESTATUS[0]} > ma.txt` | Chạy riêng `tai-du-lieu`, rồi `echo $?` |
| Dừng khi hỏng | `set -o pipefail` | |

## Chỗ hay sai

- **`uniq` không có `sort` phía trước.** Nó chỉ nhìn dòng liền kề, nên cùng một tên bị đếm nhiều lần.
- **`sort` thay cho `sort -n`.** So theo chữ thì `9` lớn hơn `10000`.
- **Gõ `echo $?` rồi mới nhớ tới `PIPESTATUS`.** `echo` cũng là một lệnh, và nó đã ghi đè mảng này. Chạy lại pipe.
