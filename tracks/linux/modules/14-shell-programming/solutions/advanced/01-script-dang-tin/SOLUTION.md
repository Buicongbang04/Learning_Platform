# Lời giải: Script đáng tin

| Nhiệm vụ | Ý chính | Cách khác cũng đạt |
| --- | --- | --- |
| Song song | `xargs -P 4`, gom mã hỏng qua luồng kết quả | `&` cùng `wait -n`, mã hỏng ghi vào tệp tạm |
| Một bản | `exec 9> tệp`, `flock -n 9` | `flock -n -E 75 tệp LỆNH` |
| Thay tệp | `mktemp` cùng thư mục, `chmod`, `mv` | `if tao-gia > .moi; then mv …` |
| Đọc cấu hình | `while read`, `${dong%%=*}`, `${dong#*=}` | `awk` với `index($0, "=")` |
| Đặt cấu hình | `while read`, thay dòng khớp, thiếu thì thêm | `awk` nhận giá trị qua `ENVIRON` |

Các lời giải đầy đủ hiện khi bạn gõ `hint` tới cuối trong phòng tập.

## Chỗ hay sai

- **Tự làm khoá bằng `touch`.** Giữa lúc kiểm và lúc tạo, bản kia chen vào được. Và script chết thì khoá nằm lại mãi.
- **Đặt tệp tạm ở `/tmp` rồi `mv` sang nơi khác.** Khác ổ đĩa thì `mv` là chép: mất tính trọn vẹn. Bộ chấm không bắt được lỗi này, vì khoảng hở quá ngắn.
- **`source` tệp cấu hình.** Ai sửa được tệp đó là chạy được lệnh bằng quyền của script, thường là root.
- **Ghép khoá vào mẫu của `sed` hay `grep`.** Khoá có dấu chấm hoặc dấu gạch chéo làm mẫu khớp sai hoặc lỗi.
