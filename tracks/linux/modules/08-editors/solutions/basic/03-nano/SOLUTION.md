# Lời giải: Nano: sửa nhanh một tệp cấu hình

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Sửa giá trị | mũi tên, Ctrl-E, xoá, gõ, Ctrl-O, Ctrl-X | Ctrl-W để tới dòng |
| Tìm và sửa | Ctrl-W tên mục | Ctrl-W `= 0` |
| Thay hết | Ctrl-\\, cũ, mới, A | Alt-R |
| Chuyển khối | Ctrl-K ba lần, Alt-/, Ctrl-U |  |
| Dòng số | `nano +150 ds.csv` | Alt-G 150 |
| Tên khác | Ctrl-O, sửa tên, Enter, Y | `cp` trước rồi sửa |

## Chỗ hay sai

- **Ctrl-Z để hoàn tác.** Trong Nano là Alt-U; Alt-E làm lại. Ctrl-Z đưa Nano xuống nền: gõ `fg` để quay lại.
- **Tưởng Ctrl-S không làm gì.** Trong Nano 7, nó lưu ngay mà không hỏi tên tệp.
- **Thoát mà trả lời N khi được hỏi lưu.** Phần đã sửa mất.
