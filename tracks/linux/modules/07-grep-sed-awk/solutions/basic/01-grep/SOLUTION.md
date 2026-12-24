# Lời giải: Tìm bằng grep

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đếm mức | `grep -cw ERROR` | Cắt cột 2 rồi `grep -cx ERROR` |
| Bỏ chú thích | `grep -vE '^[[:space:]]*(#\|$)'` | Hai lần `grep` |
| Số điện thoại | `grep -owE '0[0-9]{9}'` | Rút mọi dãy số rồi lọc bằng `-x` |
| Ngữ cảnh | `grep -A3 --no-group-separator` | Lọc bỏ dòng `--` |
| Hai chữ | `grep -rl A . \| xargs grep -l B` | `comm -12` trên hai danh sách |
| Kết thúc | `grep -E '(a\|b)$'` | `grep -e 'a$' -e 'b$'` |

## Chỗ hay sai

- **`a|b$` không phải `(a|b)$`.** Dấu `|` chia cả mẫu, nên `$` chỉ gắn với vế sau.
- **Quên `-E`.** `{9}`, `+`, `|`, `( )` là ký tự thường trong mẫu cơ bản.
- **`grep -v '#'`.** Mất cả những dòng có `#` ở giữa, ví dụ mã màu.
- **Mẫu không có nháy.** Shell có thể thay `*` hoặc hiểu `|`, `$` theo cách của nó.
