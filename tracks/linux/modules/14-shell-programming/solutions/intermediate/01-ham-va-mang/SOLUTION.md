# Lời giải: Hàm, mảng, tuỳ chọn và dọn dẹp

| Nhiệm vụ | Ý chính | Cách khác cũng đạt |
| --- | --- | --- |
| Hàm dùng chung | `local` cho mọi biến | Cả hàm là một pipe `sed`, không cần biến |
| Gom tệp | `ds+=("$f")`, rồi `"${ds[@]}"` | Xoay `"$@"` bằng `set --` và `shift` |
| Bảng giá | `declare -A gia` | `awk` với `NR == FNR` |
| Tuỳ chọn | `getopts 'vn:'`, `shift $((OPTIND - 1))` | Vòng `while` với `case` và `shift` |
| Dọn dẹp | `trap 'rm -rf "$tam"' EXIT` ngay sau `mktemp` | Hàm dọn dẹp gọi từ `trap` |

Các lời giải đầy đủ hiện khi bạn gõ `hint` tới cuối trong phòng tập.

## Chỗ hay sai

- **Giữ danh sách tên trong một chuỗi.** `ds="$ds $f"` rồi `lệnh $ds` vỡ ngay khi có dấu cách. Dùng mảng.
- **Viết `${ds[*]}` hoặc quên dấu nháy.** Chỉ `"${ds[@]}"` giữ mỗi phần tử là một tham số.
- **Đặt `trap` ở cuối script.** Lỗi xảy ra trước đó thì chưa có gì để chạy.
- **Quên nhánh `*)` hoặc `\?)` sau `getopts`.** Người dùng gõ nhầm tuỳ chọn, script vẫn làm tiếp với giá trị mặc định.
