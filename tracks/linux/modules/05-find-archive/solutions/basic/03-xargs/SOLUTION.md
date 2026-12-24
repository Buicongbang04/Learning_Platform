# Lời giải: Làm việc trên kết quả của find

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Xoá rải rác | `find web -type f -name '*.bak' -delete` | `-exec rm {} +` |
| Gom về | `find may-anh -name '*.jpg' -exec cp -t album {} +` | `-print0 \| xargs -0 -I{} cp {} album` |
| Tên quái | `find rac -name '*.tmp' -print0 \| xargs -0 rm` | `-delete`, hoặc `globstar` |
| Tìm chữ | `find cau-hinh -name '*.conf' -exec grep -l 'mat_khau' {} +` | `grep -rl --include='*.conf' ...` |
| Mỗi lần 5 mã | `xargs -n 5 nhap-kho < ma.txt` | Vòng `while read`, mỗi lần một mã |
| Quyền | `find trang -type d -exec chmod 755 {} +`, `find trang -type f -exec chmod 644 {} +` | `chmod -R a-x,u=rwX,go=rX trang` |

## Chỗ hay sai

- **`find ... | xargs rm` với tên có dấu cách.** `mau cu.bak` thành hai tên `mau` và `cu.bak`. Nếu có tệp tên `mau` thật, nó bị xoá oan.
- **Đặt `-delete` trước điều kiện.** `find web -delete -name '*.bak'` xoá sạch `web`.
- **Thiếu `-type f` khi xoá.** Thư mục tên `cu.bak` cũng khớp mẫu.
- **`chmod -R 644`.** Thư mục mất quyền `x`, không ai vào được nữa. Cứu bằng `find trang -type d -exec chmod 755 {} \;`. Dùng `\;` chứ không dùng `+`: mỗi thư mục phải được sửa xong thì `find` mới đi tiếp vào trong được.
