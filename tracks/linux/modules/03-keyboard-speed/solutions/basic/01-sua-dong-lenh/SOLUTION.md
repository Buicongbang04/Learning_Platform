# Lời giải: Sửa dòng lệnh không cần gõ lại

| Nhiệm vụ | Phím | Số phím, so với gõ lại (khoảng 220) |
| --- | --- | --- |
| Sai tên lệnh | ↑, Ctrl-A, Alt-D, Alt-D, `dong-goi`, Enter | 13 |
| Sai ở giữa | ↑, giữ Alt bấm B tới số, Alt-D, số mới, Enter | khoảng 21 |
| Bỏ đuôi | ↑, Alt-B tới `ghi-chu`, Backspace hai lần, Ctrl-K, Enter | khoảng 19 |
| Chuyển chỗ | ↑, Ctrl-W, Ctrl-A, Alt-F, Alt-F, dấu cách, Ctrl-Y, Enter | 8 |
| Nhiều lỗi | `export EDITOR=nano`, ↑ ↑, Ctrl-X Ctrl-E, sửa, Ctrl-X, `y`, Enter | tuỳ cách di chuyển |

Tổ hợp như Ctrl-W tính là một phím. Con số chỉ để bạn tự so, không ảnh hưởng tới kết quả chấm.

## Chỗ hay sai

- **Chờ con trỏ về cuối dòng mới Enter.** Enter chạy cả dòng dù con trỏ ở đâu.
- **Ctrl-W xoá quá tay.** Nó xoá tới dấu cách trước đó, nên cả đường dẫn biến mất. Muốn xoá từng đoạn thì dùng Alt-Backspace. Ctrl-_ để hoàn tác.
- **Thoát trình soạn thảo mà lệnh vẫn chạy.** Với Ctrl-X Ctrl-E, bất cứ gì còn trong tệp lúc thoát đều được chạy. Muốn bỏ thì xoá hết nội dung rồi lưu.
