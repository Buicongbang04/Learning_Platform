# Lời giải: Điều kiện

| Nhiệm vụ | Phép thử chính | Cách khác cũng đạt |
| --- | --- | --- |
| Loại tệp | `[ -L ]` trước, rồi `-d`, `-f` | `stat -c %F` cùng `case` |
| Xếp loại | `[[ $1 =~ ^[0-9]+$ ]]`, rồi `-ge` | `case` với mẫu `9[0-9]` |
| Lệnh con | `case "$1" in … *) … esac` | Chuỗi `if`, `elif` |
| Có chứa | `grep -cF -- "$1" "$2"` | Kiểm `[ -r "$2" ]` trước |
| Ngày thật | Regex kèm `date -d` | So `date -d "$1" +%F` với chính `$1` |

Các lời giải đầy đủ hiện khi bạn gõ `hint` tới cuối trong phòng tập.

## Chỗ hay sai

- **So sánh số bằng `>` trong `[[ ]]`.** Nó so theo chữ, nên `9 > 70` là đúng. Trong `[ ]` còn tệ hơn: `>` là chuyển hướng, tạo ra một tệp tên `70`.
- **Thiếu dấu cách trong `[ ]`.** `["$1" = x]` là lỗi: `[` là một lệnh, cần dấu cách như mọi lệnh.
- **Không có nhánh cho đầu vào sai.** Script im lặng hoặc in linh tinh, người gọi không biết mình gõ nhầm.
- **Dùng tên tệp tương đối.** Script chạy đúng ở thư mục nhà, chạy từ cron hay thư mục khác thì hỏng.
