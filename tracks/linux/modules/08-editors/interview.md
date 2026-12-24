# Câu hỏi phỏng vấn: Vim và Nano

## Làm sao thoát Vim?

`Esc` để về chế độ Normal, rồi `:q`. Đã sửa mà muốn bỏ thì `:q!`, muốn lưu thì `:wq`. Nếu nhiều cửa sổ đang mở thì `:qa!`. Câu hỏi này nghe như đùa, nhưng nó kiểm xem bạn có hiểu Vim có nhiều chế độ hay không.

## Vì sao Vim có nhiều chế độ? Được gì?

Khi sửa tệp, ta di chuyển và chỉnh nhiều hơn là gõ chữ mới. Tách chế độ cho phép mọi phím thường trở thành lệnh, không cần giữ Ctrl hay Alt. Các lệnh ghép được với nhau (động từ + phạm vi), nên học n động từ và m phạm vi là có n×m cách sửa. Cái giá là thời gian làm quen.

## Bạn phải sửa một tệp cấu hình trên máy chủ lạ chỉ có `vi`. Những lệnh nào là đủ?

`/chữ` để tìm, `i` hoặc `A` để gõ, `Esc`, `x` và `dd` để xoá, `u` để hoàn tác, `:wq` hoặc `:q!`. Trước khi sửa thì `cp -p tep tep.bak`. Sau khi sửa thì chạy lệnh kiểm cú pháp của dịch vụ (`nginx -t`, `sshd -t`, `visudo -c`) rồi mới nạp lại. Trên máy tối giản, `vi` có thể là `vim.tiny`, chạy ở chế độ tương thích nên `u` chỉ
hoàn tác được một bước, hoặc là bản của BusyBox với ít lệnh hơn. Gõ `:set nocompatible` giúp được với `vim.tiny`.

## `ciw`, `cw` và `caw` khác nhau thế nào?

`cw` đổi từ vị trí con trỏ tới cuối từ, nên đứng giữa từ thì chỉ đổi nửa sau. `ciw` đổi trọn từ dù con trỏ ở đâu trong từ. `caw` gồm cả khoảng trắng theo sau, nên khi gõ từ mới phải tự gõ lại dấu cách. Để đổi từ, `ciw` là lựa chọn ít sai nhất, và lặp lại được bằng dấu chấm.

## Đổi một tên biến xuất hiện 12 lần, nhưng 3 chỗ phải giữ. Làm thế nào?

`:%s/\<ten_cu\>/ten_moi/gc`: Vim dừng ở từng chỗ, `y` để thay, `n` để bỏ qua. Hoặc đứng trên từ, bấm `*`, sửa bằng `ciw`, rồi `n` và `.` cho từng chỗ cần đổi. `\<` và `\>` giữ cho `ten_cu_2` không bị trúng.

## Chú thích 30 dòng liền nhau, làm sao nhanh?

Ctrl-V ở cột đầu, `29j`, `I# `, Esc. Hoặc `:.,+29s/^/# /`. Bỏ chú thích thì Ctrl-V chọn hai cột đầu rồi `d`. Nếu phải làm lại thường xuyên thì cài plugin comment, hoặc dùng `gc` có sẵn trong Neovim từ bản 0.10.

## Khi nào dùng macro thay cho `:s`?

Khi mỗi dòng cần nhiều bước khác nhau, ví dụ cắt một phần ở cuối đem lên đầu rồi thêm nháy. `:s` hợp với phép thay diễn tả được bằng một regex. Để macro chạy ổn: bắt đầu ở vị trí cố định (`0`), di chuyển theo ý nghĩa (`f,`, `w`) chứ không theo số lần bấm `l`, và kết thúc ở dòng kế.

## Mở tệp thì Vim báo có swap file. Bạn làm gì?

Đọc thông báo: nó ghi PID và máy đang mở tệp. Nếu tiến trình đó còn sống thì ai đó, có thể là chính bạn ở cửa sổ khác, đang sửa; thoát ra. Nếu nó đã chết thì chọn `R` để khôi phục, lưu ra tên khác, `diff` với bản trên đĩa, rồi xoá tệp `.swp`. Không chọn "Edit anyway" theo thói quen, vì hai phiên sẽ đè lên nhau.

## Sửa xong `/etc/hosts` bằng Vim mới biết không có quyền ghi. Xử lý thế nào?

`:w !sudo tee % > /dev/null` đưa nội dung cho `tee` chạy bằng root, `%` là tên tệp hiện tại; sau đó `:e!` để nạp lại. Cách sạch hơn là `sudoedit /etc/hosts` ngay từ đầu: nó chép ra tệp tạm, mở trình soạn thảo bằng quyền của bạn, rồi mới chép lại bằng root. Nhờ vậy trình soạn thảo và plugin không chạy bằng root.

## Vì sao dùng `visudo` thay cho `vim /etc/sudoers`?

`visudo` khoá tệp để hai người không sửa cùng lúc, và kiểm cú pháp trước khi lưu. Dòng sai cú pháp trong `sudoers` bị bỏ qua, và nếu đó là dòng cấp quyền cho bạn thì bạn không còn `sudo` để sửa lại. Nó mở trình soạn thảo theo `EDITOR`, nên vẫn dùng Vim được.

## `git commit` mở Nano mà bạn muốn Vim. Đổi ở đâu?

Git xét lần lượt `GIT_EDITOR`, cấu hình `core.editor`, `VISUAL`, rồi `EDITOR`. Đặt `git config --global core.editor vim` nếu chỉ muốn cho Git, hoặc `export EDITOR=vim VISUAL=vim` trong `~/.bashrc` cho mọi chương trình. Trên Debian còn có `sudo update-alternatives --config editor` cho mặc định của cả máy.

## Nên học Vim hay chỉ dùng Nano?

Sửa vài dòng mỗi tháng thì Nano là đủ, và dùng nó không có gì đáng ngại. Làm việc nhiều trên máy chủ, hoặc sửa văn bản cả ngày, thì Vim trả lại công học: `less`, `man`, và chế độ `vi` của Bash dùng chung nhiều phím, VS Code và các IDE lớn đều có chế độ Vim. Mức tối thiểu ai cũng nên có là mở, sửa một chỗ, lưu
và thoát được `vi`, vì có những máy chỉ có nó.

## Mở một tệp log 5 GB bằng Vim có ổn không?

Không nên. Vim đọc cả tệp và tạo swap file, rất chậm và tốn chỗ. Dùng `less`, nó chỉ đọc phần đang xem: `/` để tìm, `G` tới cuối, `F` để theo dõi. Cần sửa thì cắt phần cần ra bằng `sed -n` hoặc `grep`, hoặc sửa bằng `sed`.
