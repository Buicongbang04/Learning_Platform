# Lời giải: Vim: sửa được và thoát ra được

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Cuối dòng | tới dòng, `A`, gõ | `$` rồi `a` |
| Thêm dòng | `o` | `A` rồi Enter |
| Xoá dòng | `4dd` | `:g/(xong)/d` |
| Tệp mới | `i`, gõ, Esc, `:wq` |  |
| Đổi chỗ | `ddp` | `:3m4` |
| Nhân dòng | `yyp` rồi Ctrl-A, ba lần | `yy3p` rồi `r2`, `r3`, `r4` |

## Chỗ hay sai

- **Gõ chữ khi chưa vào chế độ chèn.** Mỗi chữ trở thành một lệnh. Bấm Esc, rồi `u` vài lần.
- **`:wq` hiện thành chữ trong tệp.** Bạn đang ở chế độ chèn. Esc trước.
- **`W10: Warning` hoặc "swap file exists".** Tệp đang mở ở nơi khác, hoặc lần trước Vim bị ngắt giữa chừng. Chọn `R` để cứu phần chưa lưu, `Q` để thoát ra xem lại.
