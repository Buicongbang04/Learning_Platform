# Lời giải: Dọn kho ảnh

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Phân loại | `mkdir anh/{jpg,png}`, `mv anh/*.jpg anh/jpg`, `mv anh/*.png anh/png` | Đứng trong `anh` rồi `mv -- *.jpg jpg` |
| Tên như tuỳ chọn | `rm lo-tay/-*` | Đứng trong `lo-tay` rồi `rm -- -*` |
| Gom lại | Bật `dotglob`, `mv theo-ngay/*/*/* tat-ca`, rồi `rm -r` | `find theo-ngay -type f -exec mv -t tat-ca {} +` |
| Khung năm mới | `mkdir -p 2030/{cuoi,du-lich,su-kien}/{01..12}` | Vòng lặp `for` |
| Bản mới nhất | `ls -lt xuat-ban`, rồi `ln -s ban-x xuat-ban/moi-nhat` | Đứng trong `xuat-ban` rồi `ln -s ban-x moi-nhat` |

## Chỗ hay sai

- **Đứng trong thư mục rồi gõ `mv *.jpg jpg`.** Shell thay mẫu thành `-song.jpg …`, và `mv` báo tuỳ chọn lạ. Thêm `--` hoặc viết `./*.jpg`.
- **`rm *` trong `lo-tay`.** Tên `-rf` đứng ngay sau `rm` nên `rm` hiểu là tuỳ chọn, rồi xoá luôn cả thư mục con. Đây là lỗi thật từng làm mất dữ liệu.
- **Quên tệp ẩn khi gom.** `*` không khớp tệp ẩn. `rm` không có `-r`, hoặc `rmdir`, sẽ báo thư mục chưa rỗng và cứu bạn; `rm -r` thì không.
- **Tạo link sau khi `ls -t`.** Tạo tệp mới trong `xuat-ban` không đổi giờ sửa của các bản, nên thứ tự vẫn đúng.
