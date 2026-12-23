# Câu hỏi phỏng vấn: Shell cơ bản

## Nháy đơn và nháy kép khác nhau thế nào?

Nháy kép vẫn cho thay `$biến`, `$(lệnh)`, và `\` trước một số ký tự, nhưng chặn việc tách ở dấu cách và glob. Nháy đơn giữ nguyên mọi ký tự. Mặc định nên viết `"$x"`; dùng nháy đơn khi chuỗi chứa `$` hay `` ` ``
mà bạn muốn giữ, ví dụ chương trình `awk` hoặc dòng ghi vào `.bashrc`.

## Vì sao phải viết `"$file"` thay vì `$file`?

Không có nháy, giá trị bị tách theo khoảng trắng rồi còn bị hiểu là mẫu glob. Tên `giao hang.md` thành hai tham số, còn giá trị `*` thành danh sách mọi tệp. Nếu biến rỗng thì tham số biến mất hẳn. Với `rm -r $dir/`, một biến có dấu
cách hay rỗng có thể xoá nhầm chỗ.

## `export` làm gì? Tiến trình con có đổi được biến của cha không?

`export` đánh dấu biến để nó được chép vào môi trường của các tiến trình con. Con nhận bản sao, nên thay đổi ở con không quay lại cha. Đó là lý do script cấu hình phải được `source`, và lý do `cd` trong script không đổi thư mục của
shell gọi nó.

## `source script.sh` khác `./script.sh` thế nào?

`./script.sh` cần quyền chạy và chạy trong tiến trình mới, theo dòng shebang. `source` đọc từng dòng và chạy ngay trong shell hiện tại: biến, `cd`, alias đều ở lại. Vì vậy `exit` trong tệp được `source` sẽ đóng luôn shell của bạn.

## Bash tìm một lệnh theo thứ tự nào?

Nếu tên có dấu `/` thì chạy thẳng đường dẫn đó. Nếu không: alias, function, builtin, bảng hash các đường dẫn đã tìm trước đó, rồi các thư mục trong `PATH` từ trái sang phải. `type -a ten` cho thấy mọi ứng viên. Alias chỉ được thay trong shell tương tác, trừ
khi bật `expand_aliases`.

## Bạn vừa cài bản mới của một chương trình nhưng shell vẫn chạy bản cũ. Kiểm gì?

- `type -a ten`: thư mục nào đứng trước trong `PATH`?
- Bash nhớ đường dẫn lần trước. `hash -r` xoá bộ nhớ này, hoặc mở shell mới.
- Có alias hay function trùng tên không?
- Bản mới nằm ở thư mục có trong `PATH` chưa, và có quyền chạy chưa?

## Vì sao không nên đặt `.` vào PATH?

Khi bạn `cd` vào thư mục do người khác ghi được, một tệp tên `ls` hoặc một lỗi gõ quen tay như `sl` đặt sẵn ở đó sẽ được chạy với quyền của bạn. Đặt `.` ở cuối đỡ hơn ở đầu nhưng vẫn dính trường hợp gõ sai tên. Gõ `./ten` chỉ
tốn hai phím và nói rõ ý bạn.

## `.bashrc`, `.profile` và `.bash_profile` khác nhau thế nào?

Shell đăng nhập đọc tệp đầu tiên có mặt trong `.bash_profile`, `.bash_login`, `.profile`. Shell tương tác không đăng nhập đọc `.bashrc`. Vì vậy thông lệ là đặt alias và biến trong `.bashrc`, rồi để `.profile` gọi `.bashrc`. Script
không đọc tệp nào trong số này, nên đừng để script phụ thuộc vào alias hay biến khai báo ở đó.

## Một lệnh chạy tốt khi bạn gõ tay nhưng hỏng trong cron. Vì sao?

Cron chạy với môi trường rất nhỏ: `PATH` ngắn, không đọc `.bashrc`, thư mục hiện hành là thư mục nhà, và shell mặc định là `/bin/sh`. Cách xử lý: dùng đường dẫn đầy đủ hoặc đặt `PATH` ngay trong script, đặt các biến cần thiết trong script, và ghi cả
stdout lẫn stderr ra log để đọc lỗi. Tái hiện nhanh bằng `env -i /bin/sh -c 'lệnh'`.

## Vì sao `sudo echo x > /etc/tep` bị từ chối? Sửa thế nào?

Redirect do shell của bạn thực hiện trước khi `sudo` chạy, nên việc mở tệp dùng quyền của bạn. Để một tiến trình root mở tệp: `echo x | sudo tee /etc/tep`, thêm `-a` nếu muốn nối vào cuối, hoặc `sudo sh -c 'echo x > /etc/tep'`.

## `sudo` khác `su` ở đâu? Vì sao máy chủ thường khoá đăng nhập root?

`su` mở shell của người khác và cần mật khẩu của người đó. `sudo` chạy một lệnh, dùng mật khẩu của chính bạn, theo quy tắc trong `sudoers`, và ghi lại ai đã chạy gì. Với `sudo`, không ai phải biết mật khẩu root, thu hồi quyền của một người không ảnh hưởng người khác, và nhật ký chỉ
ra từng cá nhân. Khoá đăng nhập root còn chặn việc dò mật khẩu vào đúng tài khoản mà ai cũng biết tên.

## Bạn lỡ gõ `PATH=/opt/app/bin` và mọi lệnh biến mất. Xử lý ra sao?

Shell vẫn sống, và phép gán không cần chương trình ngoài: `PATH=/usr/local/bin:/usr/bin:/bin`. Hoặc gọi bằng đường dẫn đầy đủ như `/usr/bin/ls`. Nếu dòng sai nằm trong `.bashrc`, sửa nó từ shell này trước khi đăng xuất, rồi mở shell thứ hai để kiểm.

## Làm sao biết một chương trình đang dùng những biến môi trường nào?

Đọc `man` của nó, mục ENVIRONMENT. Muốn biết tiến trình đang chạy đã nhận những gì thì đọc `/proc/PID/environ` bằng `tr '\0' '\n' < /proc/PID/environ`; tệp này cho thấy môi trường lúc chương trình khởi động. Muốn thử ảnh hưởng của một
biến, đặt nó cho một lần chạy: `BIEN=giá-trị lệnh`.
