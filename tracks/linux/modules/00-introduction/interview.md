# Câu hỏi phỏng vấn: Linux và terminal cơ bản

## Terminal, shell và kernel khác nhau thế nào?

Terminal nhận phím và hiện chữ. Shell đọc dòng lệnh, xử lý mẫu và biến, rồi chạy chương trình. Kernel quản lý phần cứng, bộ nhớ, tiến trình và filesystem; chương trình nhờ kernel qua system
call.

Cách kiểm hiểu bài: đổi từ GNOME Terminal sang cửa sổ khác không đổi cú pháp lệnh, còn đổi từ Bash sang fish thì có.

## Bản phân phối Linux là gì? Khi chọn một bản cho máy chủ, bạn nhìn vào đâu?

Là kernel Linux đi kèm phần mềm hệ thống, công cụ quản lý gói, cấu hình mặc định và chính sách cập nhật. Khi chọn cho máy chủ:

- Thời gian hỗ trợ bảo mật và lịch phát hành.
- Phần mềm bạn cần có hỗ trợ chính thức bản đó không.
- Đội vận hành quen họ nào (`apt` hay `dnf`).
- Yêu cầu hợp đồng hỗ trợ hoặc chứng nhận.

## Làm sao biết một máy lạ đang chạy bản phân phối và kernel nào?

`cat /etc/os-release` cho tên và phiên bản bản phân phối, `uname -r` cho phiên bản kernel, `uname -m` cho kiến trúc. Trong script nên đọc `ID` và `ID_LIKE` của `os-release` thay vì đoán qua
việc có tệp nào, vì định dạng này có tài liệu và có ở hầu hết bản phân phối hiện nay.

## Trong container, `uname -r` và `/etc/os-release` có thể "không khớp" nhau. Vì sao?

Container dùng chung kernel với máy chủ nhưng mang theo filesystem riêng. `uname -r` hỏi kernel nên trả về bản của máy chủ. `/etc/os-release` là tệp trong image nên cho biết bản phân phối của image. Vì vậy
image Debian chạy được trên máy chủ Ubuntu, nhưng không tự mang theo kernel mới hơn.

## Phân tích dòng lệnh `tar -czf sao-luu.tar.gz --exclude=tmp webshop`.

`tar` là lệnh. `-czf` là ba tuỳ chọn ngắn gộp lại: tạo mới, nén gzip, và ghi vào tệp. `-f` cần giá trị nên nó đứng cuối nhóm, `sao-luu.tar.gz` là giá trị đó. `--exclude=tmp` là tuỳ chọn dài kèm giá
trị. `webshop` là tham số.

## `command not found` có thể do những nguyên nhân nào?

- Gõ sai tên hoặc thiếu dấu cách.
- Phần mềm chưa cài.
- Đã cài nhưng thư mục chứa nó không nằm trong `PATH`.
- Lệnh là script ở thư mục hiện hành: phải gõ `./ten`, vì Bash không tự tìm ở đó.
- Lệnh là alias hoặc function chỉ có trong shell tương tác, còn script thì không thấy.

## Exit code là gì và vì sao quan trọng?

Là số từ 0 tới 255 mà mỗi lệnh để lại khi kết thúc. 0 là thành công. `$?` giữ số của lệnh vừa chạy. Các toán tử `&&` và `||`, câu `if`, CI và systemd đều dựa vào nó. Một script in chữ "lỗi" nhưng thoát với
mã 0 vẫn được coi là thành công.

Hai mã Bash hay trả về: 127 là không tìm thấy lệnh, 126 là tìm thấy nhưng không chạy được.

## Lệnh builtin khác lệnh ngoài thế nào? Vì sao `cd` phải là builtin?

Builtin chạy ngay trong tiến trình shell; lệnh ngoài chạy trong một tiến trình con. Thư mục hiện hành là thuộc tính của từng tiến trình. Nếu `cd` là chương trình ngoài thì nó chỉ đổi thư mục của chính nó rồi
kết thúc, còn shell vẫn đứng yên. `export` và `alias` cũng là builtin vì chúng sửa trạng thái của shell.

## `type`, `which` và `command -v` khác nhau ra sao?

`type` là builtin của Bash nên biết cả alias, function, builtin và tệp chương trình. `command -v` cũng là builtin, có trong chuẩn POSIX, hợp để dùng trong script. `which` là chương trình ngoài, chỉ dò `PATH`,
nên không thấy alias hay function và có thể trả lời khác với thứ shell thật sự chạy.

## Bạn gõ một lệnh và nó đứng im. Bạn làm gì?

Xem nó đang chờ gì trước khi ngắt:

- Lệnh đang đọc từ bàn phím, ví dụ `cat` không tham số. Ctrl-D báo hết dữ liệu.
- Dấu nháy chưa đóng: dấu nhắc là `>`. Ctrl-C bỏ dòng đó.
- Lệnh đang làm việc thật hoặc chờ mạng. Mở terminal khác để xem.
- Lỡ bấm Ctrl-S làm terminal ngừng hiện chữ. Ctrl-Q cho chạy tiếp.

Ctrl-C ngắt lệnh khi bạn chắc nó không đang ghi dữ liệu dở dang.

## Vì sao người ta nói "không in gì là thành công"?

Quy ước Unix là chỉ nói khi có điều đáng nói, để kết quả của lệnh này đưa thẳng vào lệnh khác mà không lẫn chữ thừa. Muốn chắc chắn thì xem `$?`, hoặc thêm `-v` cho những lệnh có tuỳ chọn này như `cp`, `mv`,
`rm`.

## Bạn cần dùng một lệnh chưa từng gặp trên máy chủ không có internet. Tra thế nào?

Bắt đầu bằng `lệnh --help` để xem dòng Usage. Cần kỹ hơn thì `man lệnh`, tìm bằng `/từ-khoá`, và xem mục EXAMPLES ở cuối. Với builtin của Bash thì dùng `help lệnh`. Chưa biết tên lệnh thì `apropos từ-khoá`. Trước khi
chạy trên dữ liệu thật, tìm tuỳ chọn chạy thử như `--dry-run` hoặc thử trên bản sao.

## Làm việc bằng tài khoản `root` cả ngày có gì không ổn?

Mọi lỗi gõ đều có toàn quyền: `rm` nhầm thư mục hệ thống sẽ không bị chặn. Chương trình bạn chạy cũng có toàn quyền, và nhật ký không cho biết ai trong nhóm đã làm gì. Cách làm thông thường là dùng tài khoản riêng, chỉ dùng
`sudo` cho từng lệnh cần quyền.
