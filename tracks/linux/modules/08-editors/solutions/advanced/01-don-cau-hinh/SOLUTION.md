# Lời giải: Dọn một tệp cấu hình dài

```vim
" Chuyển mục [kho] lên trước [web]
/^\[kho
d/^\[
?^\[web
P

" Đổi địa chỉ, trừ mục [luu-tru]
:1,/^\[luu-tru/s/10\.0\.0\.5/10.0.3.20/g
:/^\[luu-tru/+1
:/^\[/,$s/10\.0\.0\.5/10.0.3.20/g

" Dọn chú thích TODO và dòng trống
:g/^\s*#.*TODO/d
:g/^\s*$/d

" Đưa về dạng khoá = giá trị
:v/^#/s/\s*=\s*/ = /

" Chèn tệp khác dưới dòng [thu]
/^\[thu
:r gioi-han.txt
```

Cách khác cũng đạt: chọn mục bằng `V` rồi `d`; thay cả tệp rồi thay ngược lại trong một mục; đưa cả tệp qua lệnh ngoài bằng `:%!grep ...`; mở tệp thứ hai bằng `:e` rồi `y` và `p` giữa hai tệp.

## Chỗ hay sai

- **Dấu `[` trong mẫu.** Nó mở một lớp ký tự. Viết `\[`.
- **Địa chỉ `/mẫu/` tìm từ dòng hiện tại trở xuống.** Muốn tìm từ đầu tệp thì `gg` trước.
- **`g` trong `s///g` khi chỉ cần dấu bằng đầu tiên.** Bỏ `g` đi là đủ.
- **Sửa từng dòng bằng tay.** Được, nhưng 200 dòng thì chắc chắn sót. Làm quá ba lần giống nhau thì chuyển sang `:g`, `:s` hoặc macro.
