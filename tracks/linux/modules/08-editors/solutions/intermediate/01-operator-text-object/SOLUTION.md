# Lời giải: Vim: động từ và danh từ

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Trong nháy | `ci"` | `ct"` |
| Trong ngoặc | `f(`, `di(` | `dt)` |
| Từ thừa | `daw` | `dw` |
| Đoạn | `dap` | `d}`, `dd` |
| Thẻ HTML | `cit` | `ct<` |
| Lặp lại | `A;` Esc, rồi `j.` | `:g/^let/s/$/;/` |

## Chỗ hay sai

- **Nhầm `i` với `a`.** `i` (inner) là phần bên trong; `a` (around) lấy luôn dấu bao quanh hoặc khoảng trắng.
- **Sửa bằng nhiều thao tác lẻ rồi bấm `.`** Dấu chấm chỉ lặp lại thao tác sửa **cuối cùng**. Gộp thành một thao tác: `ciw` thay cho xoá rồi chèn.
- **Dùng mũi tên trong chế độ chèn.** Nó cắt thao tác làm hai, và `.` chỉ nhớ phần sau.
