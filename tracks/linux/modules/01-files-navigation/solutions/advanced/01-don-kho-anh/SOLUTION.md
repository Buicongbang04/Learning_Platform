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
- **`rm *` trong `lo-tay`.** Shell thay `*` bằng danh sách tên, trong đó có `-rf`. `rm` hiểu đó là tuỳ chọn. Ở đây nó dừng vì gặp thêm tên lạ như
  `-cau.txt`, nhưng nếu chỉ có `-rf` thì nó xoá luôn cả thư mục con mà không hỏi. `echo rm *` cho thấy trước điều sẽ xảy ra.
- **Quên tệp ẩn khi gom.** `*` không khớp tệp ẩn, và `rm -r` sẽ xoá mất chúng mà không báo gì. Chạy `ls -RA theo-ngay` để chắc chỉ còn thư mục rỗng.
- **Tạo link sau khi `ls -t`.** Tạo tệp mới trong `xuat-ban` không đổi giờ sửa của các bản, nên thứ tự vẫn đúng.
