# Lời giải: Cấp quyền sudo vừa đủ

Một luật có bốn phần:

```text
lan    ALL=(root)    NOPASSWD:    /usr/local/bin/khoi-dong-web
ai     máy nào=(làm ai)  hỏi mật khẩu không   lệnh nào
```

| Nhiệm vụ | Luật |
| --- | --- |
| Một lệnh | `lan ALL=(root) NOPASSWD: /usr/local/bin/khoi-dong-web` |
| Làm user khác | `%van-kho ALL=(kho) NOPASSWD: /usr/local/bin/xuat-kho, /usr/local/bin/nhap-kho` |
| Quá rộng | `lan ALL=(root) NOPASSWD: /usr/bin/tail -n 100 /var/log/ung-dung.log` |

Sai cú pháp: `sudo visudo -c` chỉ đúng tệp và dòng. Lỗi trong bài là một trong bốn: thiếu dấu hai chấm sau `NOPASSWD`, thiếu ngoặc đóng, gõ sai chữ `NOPASSWD`, hoặc đường dẫn không bắt đầu bằng `/`.

Thu hồi: người này có quyền từ ba nơi, là nhóm `sudo`, một tệp riêng, và một dòng chung với người khác.

Cách khác cũng đạt: `Cmnd_Alias` để đặt tên cho nhóm lệnh; `visudo -f`; viết lại tệp thay vì sửa bằng `sed`.

## Chỗ hay sai

- **Tệp tên `web.conf` trong `sudoers.d`.** `sudo` bỏ qua mọi tên có dấu chấm, và không báo gì.
- **Lệnh không ghi tham số.** Luật `/usr/bin/tail` cho phép `tail` với **mọi** tham số, tức là mọi tệp.
- **Thêm luật mới mà để nguyên luật cũ.** Các luật cộng dồn, nên quyền rộng vẫn còn.
- **Dấu `*` trong tham số.** `*` khớp cả dấu cách và dấu `/`, nên `/var/log/*` cho phép `/var/log/x /etc/shadow`.
- **Cấp quyền cho script mà người đó sửa được.** Họ sửa script là chạy được mọi thứ bằng root. Script và mọi thư mục trên đường tới nó phải thuộc về root.
