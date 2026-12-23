# Lời giải: Dùng lại lịch sử lệnh

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tìm lại | Ctrl-R, gõ mã đơn, Enter | `history \| grep DH-1234`, rồi `!SỐ` |
| Theo số | `!57` | Tìm trong `history` rồi gõ lại |
| Quên sudo | `sudo !!` | ↑, Ctrl-A, `sudo `, Enter |
| Tham số cuối | `cd !$` | `cd `, Alt-. |
| Thay chữ | `^ga-nam^san-bay` | `!!:s/ga-nam/san-bay/` |
| Không lưu | Dấu cách ở đầu dòng | Chạy bình thường rồi `history -d -2` |

## Chỗ hay sai

- **Ctrl-R bằng chữ quá chung.** Tìm `dong-goi` ra mười mấy lệnh. Tìm mã đơn ra đúng một.
- **Bấm Ctrl-R quá đà.** Không lùi ngược lại được bằng Ctrl-S trên nhiều terminal, vì Ctrl-S dừng màn hình (Ctrl-Q để chạy tiếp). Bấm Ctrl-G rồi tìm lại.
- **`^cũ^mới` chỉ thay chỗ đầu tiên.** Muốn thay hết: `!!:gs/cũ/mới/`.
- **Tin rằng dấu cách luôn giấu được lệnh.** Nó chỉ có tác dụng khi `HISTCONTROL` có `ignorespace` hoặc `ignoreboth`. Kiểm trước bằng `echo $HISTCONTROL`.
