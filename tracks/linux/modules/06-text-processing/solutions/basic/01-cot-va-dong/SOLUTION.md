# Lời giải: Lấy đúng cột, đúng dòng

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Hai cột | `cut -d, -f1,3 don.csv` | `awk -F,`, hoặc `paste` hai lần `cut` |
| Giữa tệp | `head -n 60 t \| tail -n +40` | `sed -n '40,60p'` |
| Bỏ đầu, cuối | `tail -n +2 t \| head -n -1` | `sed '1d;$d'` |
| Vị trí | `cut -c4-7` | `${x:3:4}` trong vòng lặp |
| Phần cuối | `rev \| cut -d/ -f1 \| rev` | `sed 's,.*/,,'`, `${p##*/}` |
| Đánh số | `nl -ba` | `cat -n` |

## Chỗ hay sai

- **`tail -n 40` thay cho `tail -n +40`.** Không có dấu `+` là 40 dòng cuối; có dấu `+` là từ dòng 40.
- **Lệch một dòng.** Từ dòng 40 tới 60 là 21 dòng, không phải 20.
- **Quên `-d,`.** Mặc định `cut` tách ở ký tự Tab. Dòng không có Tab được in nguyên, nên nhìn như lệnh không làm gì.
