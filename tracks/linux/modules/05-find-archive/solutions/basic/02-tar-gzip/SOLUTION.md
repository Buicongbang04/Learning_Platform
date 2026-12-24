# Lời giải: Đóng gói và nén

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đóng gói | `tar -czf quan-sach.tar.gz quan-sach` | `tar -cf - ... \| gzip > ...` |
| Xem trước | `tar -tzf la.tar.gz \| grep -c '\.txt$'` | Mở vào `/tmp` rồi `find` |
| Mở đúng chỗ | `tar -xf hang.tar.gz -C dich` | `cd dich`, `tar xf ../hang.tar.gz` |
| Lấy một tệp | `tar -xzf sao-luu.tar.gz du-an/app/chinh.py` | `tar -xzOf` rồi chuyển hướng |
| Bỏ qua | `tar -cJf gon.tar.xz --exclude=node_modules --exclude='*.log' du-an` | Chép ra `/tmp`, xoá phần thừa, đóng gói |
| Nén từng tệp | `gzip nhat-ky/*.log`, `zip -r nhat-ky.zip nhat-ky` | Vòng lặp `for` |

## Chỗ hay sai

- **Đặt tên `.gz` nhưng quên `z`.** Gói vẫn mở được vì `tar` tự nhận dạng, nhưng nó không hề được nén. `file gói` cho biết sự thật.
- **Đóng gói bằng `*` từ bên trong.** Tệp ẩn bị bỏ sót, và người mở gói sẽ thấy tệp rơi khắp chỗ đang đứng.
- **Đóng gói bằng đường dẫn tuyệt đối.** Gói chứa `home/hoc/...`, mở ra thành cả một nhánh thư mục.
- **Chạy lại `zip` lên gói cũ.** `zip` cập nhật gói đã có và giữ những mục cũ trong đó. Muốn làm lại thì xoá gói trước.
- **`zip` không có `-r`.** Chỉ có thư mục rỗng trong gói.
