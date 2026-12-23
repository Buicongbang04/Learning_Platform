# Lời giải: Để phím Tab gõ hộ

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Tên dài | `cp hop-dong/cuu` Tab `nha/moi.txt` | `cp hop-dong/cuu-long* nha/moi.txt` |
| Giống nhau | `cat log/m` Tab, gõ mã, Tab, `> tra-loi.txt` | `cp log/*-k7-* tra-loi.txt` |
| Đường sâu | `cd cay/` rồi Tab liên tục | `cd cay/*/*/*/*/*/*/` |
| Tên khó gõ | `mv tai-ve/\[` Tab `tai-ve/sach.txt` | `cd tai-ve` rồi dùng glob |
| Tên lệnh | `quetanh` Tab Enter | `compgen -c quetanh` |
| Tuỳ chọn dài | `ls --group-d` Tab | `ls --help \| grep group` |

## Chỗ hay sai

- **Gõ thêm khi Tab im lặng.** Tab im lặng nghĩa là có nhiều khả năng hoặc không có khả năng nào. Bấm lần hai để biết là trường hợp nào.
- **Dùng `cat` để lấy tên dài rồi chép tay.** Tab, hoặc bôi đen và dán, không bao giờ sai chính tả.
- **Đổi tên khi đứng ngoài thư mục mà quên đường dẫn ở đích.** `mv tai-ve/x sach.txt` chuyển tệp ra thư mục đang đứng.
