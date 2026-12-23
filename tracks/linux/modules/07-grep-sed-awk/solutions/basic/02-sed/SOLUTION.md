# Lời giải: Sửa hàng loạt bằng sed

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tên miền | `sed -i 's/shop\.cu\.vn/moi/g'` | `perl -pi -e` |
| Xoá khối | `sed -i '/BAT DAU/,/KET THUC/d'` | Tìm số dòng bằng `grep -n` |
| Sửa khoá | `sed -i 's/^cong = .*/cong = 8080/'` | `sed '/^cong /s/[0-9]*$/8080/'` |
| Dạng ngày | `sed -E 's#(..)/(..)/(....)#\3-\2-\1#g'` với `[0-9]` | Không dùng `-E`, viết `\(` `\)` |
| Đường dẫn | `sed -i.bak 's,/cũ,/mới,g'` | `cp` trước rồi `sed -i` |
| Giữa hai mốc | `sed -n '/A/,/B/p'` | `awk '/A/,/B/'` |

## Chỗ hay sai

- **Quên `g`.** Mỗi dòng chỉ thay một lần, và thường chỉ phát hiện khi có dòng chứa hai chỗ.
- **Dấu chấm không có `\`.** `shop.cu.vn` khớp cả `shopxcu.vn`.
- **`sed ... tệp > tệp`.** Shell làm rỗng tệp trước. Dùng `-i`.
- **Mẫu quá rộng cùng với `-i`.** Không có đường lui. Chạy thử không có `-i`, hoặc dùng `-i.bak`.
