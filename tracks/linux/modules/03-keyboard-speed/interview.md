# Câu hỏi phỏng vấn: Dòng lệnh, lịch sử, alias và function

## Bạn gõ xong một lệnh dài thì thấy sai một chữ ở giữa. Sửa thế nào cho nhanh?

Gọi lại bằng mũi tên lên hoặc `!!:p`, nhảy theo từ bằng Alt-B, Alt-F, xoá từ sai bằng Alt-D hoặc Ctrl-W, gõ chữ đúng rồi Enter ngay tại đó. Nếu chỉ thay một chữ thì `^cũ^mới` ngắn hơn. Nhiều chỗ sai thì Ctrl-X Ctrl-E mở dòng trong
trình soạn thảo.

## Ctrl-C, Ctrl-D và Ctrl-Z khác nhau thế nào?

Ctrl-C gửi tín hiệu ngắt (SIGINT) cho chương trình đang chạy; ở dấu nhắc thì bỏ dòng đang gõ. Ctrl-D không phải tín hiệu: nó báo hết dữ liệu vào, nên `cat` kết thúc bình thường và shell ở dòng trống thì đóng. Ctrl-Z tạm dừng chương trình (SIGTSTP); `fg` cho
chạy tiếp ở phía trước, `bg` cho chạy tiếp ở phía sau.

## Terminal bỗng không hiện gì khi gõ. Bạn thử gì trước?

Có thể đã bấm Ctrl-S, phím dừng luồng hiển thị. Ctrl-Q cho chạy tiếp. Nếu chữ gõ không hiện nhưng lệnh vẫn chạy, terminal bị một chương trình để lại trạng thái tắt echo; gõ `reset` rồi Enter. Nếu vẫn không, kiểm từ một terminal khác xem tiến trình có đang treo không.

## `!!`, `!$` và Alt-. dùng vào việc gì? Có rủi ro gì?

`!!` là nguyên lệnh trước, `!$` là tham số cuối của nó. Rủi ro là bạn không thấy nội dung trước khi chạy, đáng ngại với `rm !$`. Alt-. chèn tham số ra màn hình nên kiểm được bằng mắt. Có thể thêm `:p` để chỉ in, hoặc bật `shopt -s histverify` để Bash đưa lệnh đã thay ra dấu
nhắc và chờ bạn bấm Enter lần nữa.

## Bạn vừa gõ mật khẩu vào dòng lệnh. Dọn thế nào, và lần sau tránh ra sao?

Dọn: `history -d SỐ` xoá khỏi bộ nhớ; nếu đã ghi ra thì xoá cả trong `~/.bash_history`. Nhưng hãy coi mật khẩu như đã lộ và đổi nó: trong lúc lệnh chạy, người khác trên máy có thể thấy tham số qua `ps`, và lịch sử có thể đã được sao lưu.

Lần sau: để chương trình tự hỏi, dùng `read -rs`, đọc từ tệp có quyền 600, hoặc dùng trình quản lý bí mật. Dấu cách ở đầu dòng chỉ giấu khỏi lịch sử, không giấu khỏi `ps`.

## Mở hai terminal, lịch sử của cái này không thấy ở cái kia. Vì sao? Sửa thế nào?

Mỗi shell giữ lịch sử trong bộ nhớ và chỉ ghi ra `~/.bash_history` khi đóng. Nếu không bật `histappend`, một phiên dài vượt quá `HISTSIZE` sẽ ghi đè cả tệp khi đóng và làm mất phần của shell khác; Debian đã bật sẵn tuỳ chọn này.
Cách hay dùng: giữ `shopt -s histappend` và đặt `PROMPT_COMMAND='history -a'` để ghi ngay sau mỗi lệnh. Muốn đọc phần mới của
cửa sổ khác thì `history -n`.

## Alias và function khác nhau thế nào? Khi nào dùng script?

Alias là phép thay chuỗi ở đầu lệnh, không có tham số riêng. Function là đoạn code có tham số, điều kiện, vòng lặp, chạy trong chính shell hiện tại nên đổi được thư mục và biến. Script chạy trong tiến trình riêng, dùng được từ cron, từ người khác và viết được bằng ngôn ngữ khác.

Quy tắc ngắn: chỉ là tuỳ chọn mặc định thì alias; cần `cd` hoặc tham số ở giữa thì function; cần chia sẻ hay chạy tự động thì script.

## `"$@"` khác `"$*"` thế nào?

`"$@"` mở ra thành từng tham số riêng, giữ nguyên dấu cách bên trong mỗi cái. `"$*"` ghép tất cả thành một chuỗi, ngăn bằng ký tự đầu của `IFS`. Chuyển tiếp tham số cho lệnh khác thì luôn dùng `"$@"`. In thông báo hay ghi log thì `"$*"` tiện hơn.

## Vì sao alias trong `.bashrc` không chạy trong script?

Script chạy bằng shell không tương tác: nó không đọc `~/.bashrc`, và Bash cũng tắt việc thay alias trong chế độ này. Nên coi đó là điều tốt, vì script không phụ thuộc vào máy của ai. Trong script, viết lệnh đầy đủ hoặc khai báo function ngay trong tệp.

## Đặt `alias rm='rm -i'` có phải ý hay không?

Có người thích vì nó cứu khỏi xoá nhầm. Mặt trái: bạn quen tay trả lời y mà không đọc, và trên máy chủ không có alias đó, bạn vẫn giữ thói quen gõ `rm` thoải mái. Cách cân bằng hơn: đặt tên riêng như `xoa='rm -I'`, và giữ thói quen `ls` mẫu trước khi `rm`.

## Tab completion biết tuỳ chọn của `git` hay `tar` bằng cách nào?

Bash cho phép gắn một hàm completion cho từng lệnh bằng `complete`. Gói `bash-completion` cung cấp hàm cho hàng trăm lệnh và nạp chúng khi cần. Sau khi bấm Tab với `git` một lần, `complete -p git` cho biết hàm nào đang được dùng. Nếu Tab chỉ điền tên tệp mà không điền tuỳ chọn, có thể gói này chưa cài hoặc chưa được nạp trong `.bashrc`.

## Dấu nhắc bị vỡ dòng khi gõ lệnh dài sau khi bạn thêm màu. Vì sao?

Mã màu không chiếm chỗ trên màn hình, nhưng Bash không biết điều đó nên đếm chúng vào độ dài dòng và xuống dòng sai chỗ. Bọc mỗi mã trong `\[` và `\]` để Bash bỏ qua khi đếm.

## Bạn phải làm việc nhiều giờ trên máy chủ mà không được sửa cấu hình ở đó. Làm sao vẫn gõ nhanh?

Các phím của readline, lịch sử và Tab có sẵn ở gần như mọi máy dùng Bash, nên không phụ thuộc cấu hình. Với function riêng, có thể dán vào phiên hiện tại; chúng mất khi thoát và không để lại gì trên máy. Vì vậy nên luyện phím tắt mặc định trước, rồi mới xây bộ cấu hình cá nhân.
