# Lời giải: Đọc nhật ký đăng nhập

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Dò nhiều nhất | `grep -oP 'from \K[0-9.]+' \| sort \| uniq -c` | `awk` với `match()` |
| Đã lọt | Địa chỉ có `Accepted`, rồi đếm `Failed` của từng cái | Một chương trình `awk` đọc một lượt |
| Tên bị dò | `grep -oP 'invalid user \K\S+'` |  |
| Lệnh sudo | `sed 's/.*COMMAND=//'` | `awk` với `sub()` |
| Ngoài giờ | `substr($1, 12, 5)` so theo chữ | `grep -vE` theo giờ |

Trên máy không có `auth.log` (Debian 12 trở đi), cùng những dòng đó nằm trong journal: `journalctl -u ssh`, `journalctl -t sudo`.

## Chỗ hay sai

- **Lấy cột theo số thứ tự.** Dòng có `invalid user` dài hơn hai chữ, cột lệch đi. Tìm theo chữ đứng trước giá trị cần lấy.
- **Quên dấu cách sau địa chỉ khi `grep`.** `10.0.0.2` trúng luôn `10.0.0.21`.
- **Chỉ nhìn số lần sai.** Địa chỉ dò nhiều nhất thường không phải địa chỉ đã vào được.
