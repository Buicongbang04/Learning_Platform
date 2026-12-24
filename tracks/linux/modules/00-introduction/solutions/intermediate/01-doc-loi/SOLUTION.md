# Lời giải: Đọc lỗi rồi sửa

| Nhiệm vụ | Lỗi | Cách xử lý |
| --- | --- | --- |
| Gõ sai tên | `command not found` | Sửa `mkidr` thành `mkdir` |
| Không có tệp | `No such file or directory` | `ls giay-to` để thấy tên thật, rồi chép đúng tên |
| Quên dấu cách | `cdgiay-to: command not found` | `cd giay-to` |
| Là thư mục | `Is a directory` | `ls` bên trong rồi `cat` tệp |
| Tuỳ chọn lạ | `unrecognized option` | `ls --help`: `-r` đảo thứ tự, `-S` xếp theo cỡ |
| Không được phép | `Permission denied` | `cat bi-mat/*` in tệp đọc được, báo lỗi các tệp còn lại |

Cách khác cũng đạt: `cat loi-nhan/* > tra-loi.txt` thay cho `echo`, `ls -1S kho > tra-loi.txt`, `cat bi-mat/* > tra-loi.txt`.

## Chỗ hay sai

- **Đọc lướt rồi gõ lại y hệt.** Lỗi luôn nêu đúng phần bị sai: tên lệnh, đường dẫn hay tuỳ chọn.
- **Gặp `Permission denied` là thêm `sudo`.** Hãy tự hỏi vì sao mình không được đọc trước đã. Ở đây bạn không có `sudo`, và cũng không cần.
