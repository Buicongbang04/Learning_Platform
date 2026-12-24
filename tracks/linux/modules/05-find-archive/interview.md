# Câu hỏi phỏng vấn: Tìm và đóng gói tệp

## Vì sao phải viết `find . -name '*.log'` có nháy?

Không có nháy, shell thay `*.log` trước khi `find` chạy. Chỗ đang đứng có đúng một tệp khớp thì `find` chỉ tìm tên đó; có nhiều tệp khớp thì nó báo lỗi cú pháp; không có tệp nào thì lệnh chạy đúng một cách tình cờ. Nháy bảo đảm mẫu tới được tay `find`.

## `-exec lệnh {} \;` khác `-exec lệnh {} +` ở đâu?

`\;` khởi động lệnh một lần cho mỗi tệp. `+` gom nhiều tên vào một lần chạy, giống `xargs`, nên với hàng nghìn tệp thì nhanh hơn nhiều. Chọn `\;` khi lệnh chỉ nhận một tệp hoặc khi `{}` không nằm cuối. Lệnh như `cp` cần đích ở cuối, nhưng `cp -t đích {} +` giải quyết được.

## Tại sao `find . -name '*.txt' | xargs rm` nguy hiểm? Sửa thế nào?

`xargs` tách dữ liệu ở dấu cách, tab, xuống dòng và hiểu cả dấu nháy. Tệp `a b.txt` thành `a` và `b.txt`, nên có thể xoá nhầm tệp khác. Sửa bằng `find … -print0 | xargs -0 rm`, hoặc để `find` tự làm: `-delete`, `-exec rm {} +`. Ký tự rỗng an toàn vì nó không thể nằm trong tên tệp.

## Lỗi "Argument list too long" từ đâu ra?

Kernel giới hạn tổng độ dài tham số và biến môi trường khi khởi động chương trình. `rm *` trong thư mục có hàng trăm nghìn tệp vượt giới hạn đó. `find . -maxdepth 1 -type f -delete` không tạo tham số nào; `-exec … +` và `xargs` tự chia thành nhiều lần chạy vừa đủ. Vòng `for f in *` cũng không bị,
vì danh sách nằm trong bộ nhớ của shell.

## Ổ đĩa gần đầy. Bạn tìm các tệp lớn nhất ra sao?

`du -xh / --max-depth=1 2>/dev/null | sort -h` để biết nhánh nào nặng, đi dần vào trong. Hoặc `find / -xdev -type f -size +100M -printf '%s %p\n' 2>/dev/null | sort -rn | head`. `-xdev` giữ `find` ở lại một filesystem, không đi sang `/proc` hay ổ mạng.

## `find -mtime +7` khớp những tệp nào?

Tuổi của tệp được chia cho 24 giờ rồi bỏ phần lẻ, sau đó mới so. `+7` nghĩa là lớn hơn 7, tức từ 8 ngày trọn trở lên. Tệp sửa cách đây 7 ngày rưỡi không khớp. Script giữ log 7 ngày cần để ý chỗ lệch một ngày này; muốn chính xác thì dùng `-mmin +10080` hoặc `! -newermt '7 days ago'`.

## Đổi đuôi 500 tệp `.jpeg` thành `.jpg`. Bạn viết gì và kiểm thế nào?

`for f in *.jpeg; do mv -n -- "$f" "${f%.jpeg}.jpg"; done`. Tôi chạy trước với `echo mv` để đọc vài dòng, đếm số tệp trước và sau. `-n` để không đè, `--` để tên bắt đầu bằng `-` không bị coi là tuỳ chọn, nháy để giữ dấu cách.

## Phân biệt `${f%.*}`, `${f%%.*}`, `${f#*.}`, `${f##*.}`.

`%` cắt ở cuối, `#` cắt ở đầu; viết đôi là cắt đoạn dài nhất. Với `a.tar.gz`: `%.*` cho `a.tar`, `%%.*` cho `a`, `#*.` cho `tar.gz`, `##*.` cho `gz`. Lưu ý tệp ẩn như `.bashrc`: `%%.*` cho chuỗi rỗng.

## `tar` và `gzip` khác nhau thế nào? Vì sao thường đi cùng?

`tar` gom nhiều tệp thành một luồng, giữ cấu trúc, quyền và chủ sở hữu, không nén. `gzip` nén đúng một luồng và không biết gì về thư mục. Ghép lại được `.tar.gz`. Vì nén trên cả luồng nên các tệp giống nhau giúp nhau nhỏ đi; đổi lại, muốn lấy một tệp ở cuối gói vẫn phải giải nén từ đầu. `zip` nén
riêng từng tệp nên lấy lẻ nhanh hơn, nhưng thường to hơn.

## Mở một gói tar lạ thì cẩn thận điều gì?

Xem trước bằng `tar -tvf`: có thư mục gốc chung không, có đường dẫn tuyệt đối hay `..` không, có soft link trỏ ra ngoài không. Mở vào thư mục trống bằng `-C`, và không dùng root, vì root sẽ khôi phục cả chủ sở hữu lẫn bit setuid. GNU tar tự bỏ dấu `/` ở đầu và từ chối `..`, nhưng công cụ khác có
thể không làm vậy.

## Bạn viết script nén log cũ rồi xoá bản gốc. Điều gì dễ làm mất dữ liệu?

Xoá khi chưa chắc bản lưu dùng được. Thứ tự an toàn: đóng gói vào tên tạm trên cùng filesystem với đích, kiểm bằng `gzip -t` và `tar -d`, `mv` sang tên thật, rồi mới xoá, tất cả nối bằng `&&`. Còn phải loại tệp đang được ghi, vì `tar` sẽ báo "file changed as we read it" và bản lưu thiếu phần cuối.

## Có 40 GB log `.gz`, cần tìm một mã giao dịch. Làm sao cho nhanh?

`zgrep -l mã *.gz` đọc thẳng, không ghi bản giải nén ra đĩa. Muốn dùng nhiều nhân: `find . -name '*.gz' -print0 | xargs -0 -P 8 -n 1 zgrep -l mã`. `-l` dừng ở chỗ khớp đầu tiên của mỗi tệp. Trước đó thu hẹp theo ngày trong tên tệp thì tiết kiệm hơn mọi cách song song.

## Tại sao thư mục có quyền 644 thì không vào được?

Với thư mục, `r` cho phép liệt kê tên, còn `x` cho phép đi vào và mở tệp bên trong. `chmod -R 644` lấy mất `x` của mọi thư mục. Sửa: `find . -type d -exec chmod 755 {} \;` cho thư mục (dùng `\;` để thư mục cha được sửa xong rồi `find` mới đi vào trong), `-type f` với 644 cho tệp; hoặc `chmod -R u=rwX,go=rX .`, trong đó `X` chỉ thêm quyền chạy cho thư mục và cho tệp vốn đã
có quyền chạy.
