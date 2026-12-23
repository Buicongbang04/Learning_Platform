# Lời giải: Tạo và dọn thư mục

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Cây dự án | `mkdir -p quan/{src,docs,anh/2024}` | `mkdir` từng thư mục, tạo cha trước |
| Loạt tệp | `touch web/trang-{1..20}.html` | Vòng lặp `for` với `seq` |
| Chép thư mục | `cp -a web web-du-phong` | `cp -r`; đóng gói bằng `tar` rồi mở ra |
| Tên có dấu cách | `mv 'bao cao thang 5.txt' bao-cao-5.txt` | `bao\ cao\ thang\ 5.txt`, hoặc bấm Tab |
| Dọn tệp tạm | `rm tai-ve/*.tmp` | `find tai-ve -maxdepth 1 -name '*.tmp' -delete` |
| Đi tới nơi | `cd kho/*/*/hop-123` | `cd "$(find kho -name hop-123)"`, hoặc Tab từng tầng |

## Chỗ hay sai

- **Chạy `cp -r web web-du-phong` hai lần.** Lần đầu tạo bản sao. Lần hai `web-du-phong` đã có, nên `cp` chép `web` **vào
  bên trong** nó. Kết quả là `web-du-phong/web`. Muốn chép đè nội dung thì dùng `cp -a web/. web-du-phong/`.
- **Quên dấu nháy.** `mv bao cao thang 5.txt moi.txt` là năm tham số. `mv` tưởng bạn muốn chuyển bốn tệp vào thư mục `moi.txt`.
- **`rm *.tmp` không xem trước.** Đổi `rm` thành `ls` với đúng mẫu đó để nhìn danh sách, rồi mới xoá. `rm` không có thùng rác.

Các cách ở cột phải đã được thử trong phòng tập.
