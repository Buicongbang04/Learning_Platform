# Lời giải: Vim: tới đúng chỗ cho nhanh

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Dòng số | `203G`, `cw` | `:203s/retrun/return/` |
| Tìm từ | `/tên`, `W`, `C` | `$`, `F␣`, `l`, `D`, `a` |
| Cuối tệp | `G`, `o` | `echo ... >> tệp` |
| Tới hết | `/=== RÁC`, `dG` | `:/=== RÁC/,$d` |
| Trọn hàm | `/tinhCu(`, `V$%d` | `V`, `/^}`, `d` |
| Lần thứ ba | `/chữ`, `n`, `n`, `cw` | `3/chữ` |

## Chỗ hay sai

- **Tìm `tinhCu` trúng `tinhCuoi`.** Thêm dấu ngoặc vào mẫu, hoặc dùng `\<tinhCu\>`.
- **`:%s` khi chỉ cần sửa một chỗ.** Nó sửa cả những dòng bạn không nhìn thấy.
- **Bấm `j` 200 lần.** Hễ biết số dòng thì `G`, biết chữ thì `/`.
