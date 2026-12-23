# Lời giải: Gỡ lỗi script

| Nhiệm vụ | Công cụ | Sửa |
| --- | --- | --- |
| Cú pháp | `bash -n`, đọc từ dòng báo lỗi ngược lên | Đóng lại `fi`, `esac`, dấu nháy; dấu cách trong `[ ]` |
| Tính sai | `bash -x`, `set -u` | Đúng tên biến, đúng thứ tự phép tính |
| Dấu nháy | `shellcheck` | `"$dich"`, `"$f"`, `"$@"` |
| Dừng khi hỏng | | `cd "${1:?thiếu thư mục}" \|\| exit 1` |
| Lỗi trong pipe | | `set -o pipefail`, ghi ra tệp tạm rồi `mv` |

Muốn xem một đoạn thôi, đặt `set -x` trước và `set +x` sau đoạn đó.

Các lời giải đầy đủ hiện khi bạn gõ `hint` tới cuối trong phòng tập.

## Chỗ hay sai

- **Tin số dòng mà Bash báo.** Nó là nơi Bash bỏ cuộc, thường nằm sau chỗ sai thật.
- **Tin `set -e` tuyệt đối.** Nó bỏ qua lệnh trong `if`, `&&`, `||`, và những lệnh giữa pipe khi không có `pipefail`. `cd ""` không phải là lỗi nên nó cũng không chặn.
- **Tắt cảnh báo của `shellcheck` cho xong.** Gần như lần nào nó cũng chỉ đúng một chỗ sẽ vỡ khi gặp tên tệp lạ.
