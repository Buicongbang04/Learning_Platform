# Câu hỏi phỏng vấn: Tiến trình

## Điều gì xảy ra khi bạn gõ `ls` rồi Enter?

Shell phân tích dòng lệnh, tìm `ls` trong `PATH`, rồi `fork` tạo một bản sao của mình. Bản sao đặt chuyển hướng nếu có, rồi `exec` để thay mình bằng `/usr/bin/ls`. Shell cha gọi `wait`, nhận exit code khi con kết thúc, đặt vào `$?` và in dấu nhắc. Lệnh có sẵn trong shell như `cd` thì không fork.

## `kill` và `kill -9` khác nhau thế nào? Vì sao không dùng `-9` ngay?

`kill` gửi TERM. Chương trình bắt được tín hiệu này để ghi nốt dữ liệu, xoá tệp khoá, đóng kết nối. `-9` là KILL, kernel xoá tiến trình ngay và chương trình không được biết. Dùng `-9` ngay có thể để lại dữ liệu dở dang, tệp khoá mồ côi và tiến trình con không ai quản. Gửi TERM, chờ, rồi mới KILL.

## Có tiến trình nào `kill -9` cũng không dừng được không?

Có. Tiến trình ở trạng thái `D` đang chờ kernel làm xong một việc, thường là đọc đĩa hỏng hoặc ổ mạng mất kết nối; tín hiệu chỉ được xử lý khi việc đó xong. Zombie cũng vậy vì nó đã chết, phải xử lý tiến trình cha. Trong container, tiến trình số 1 bỏ qua tín hiệu mà nó không đăng ký, trừ khi KILL được gửi từ
bên ngoài.

## Zombie là gì? Bạn có lo không?

Là tiến trình đã kết thúc nhưng cha chưa gọi `wait` để đọc exit code, nên kernel giữ lại một dòng trong bảng tiến trình. Nó không dùng CPU hay RAM. Vài cái thì không sao. Tăng liên tục thì tới lúc hết PID và máy không tạo được tiến trình mới: tìm cha qua PPID, sửa hoặc khởi động lại nó. Khi cha chết, zombie
được tiến trình số 1 nhận và dọn.

## Vì sao container hay dùng `--init` hoặc `tini`?

Trong container, chương trình của bạn là PID 1 và phải làm hai việc nó thường không biết: dọn tiến trình mồ côi, và xử lý TERM. Thiếu xử lý TERM thì `docker stop` phải chờ 10 giây rồi KILL. `tini` là một chương trình nhỏ đứng ở PID 1 để chuyển tín hiệu và dọn zombie.

## Bạn chạy một việc 6 giờ qua SSH rồi mạng rớt. Chuyện gì xảy ra? Lần sau làm sao?

Phiên SSH đóng, terminal ảo mất, tiến trình nhận HUP và thường dừng. Lần sau chạy trong `tmux`, hoặc `nohup lệnh > log 2>&1 &`. Nếu lỡ chạy ở phía trước: Ctrl-Z, `bg`, `disown`. Việc chạy định kỳ hay chạy mãi thì viết unit systemd.

## Load average là gì? Load 8 có cao không?

Là số tiến trình trung bình đang chạy hoặc đang chờ CPU, cộng những tiến trình ở trạng thái `D`, trong 1, 5 và 15 phút. So với số nhân: 8 trên máy 16 nhân là nhẹ, trên máy 2 nhân là quá tải. Load cao mà CPU rảnh thường là do chờ đĩa hoặc ổ mạng, xem cột `wa` của `top` và tìm tiến trình `D`.

## Một dịch vụ báo "Address already in use". Bạn làm gì?

Tìm ai giữ cổng: `sudo ss -ltnp 'sport = :8080'` hoặc `sudo lsof -nP -i :8080`. Xem nó là gì trước khi dừng: có thể là bản cũ của chính dịch vụ chưa tắt xong, hoặc một dịch vụ hợp lệ khác. Nếu không thấy ai đang nghe mà vẫn báo lỗi thì có thể kết nối cũ đang ở `TIME_WAIT`, và chương trình thiếu `SO_REUSEADDR`.

## Làm sao biết một tiến trình đang treo ở đâu?

Xem trạng thái (`ps -o stat,wchan -p PID`), log, rồi tệp và kết nối đang mở (`lsof -p PID`). `strace -p PID` cho thấy lời gọi hệ thống mà nó đang kẹt, ví dụ đọc một socket không bao giờ trả lời hay chờ một khoá. Với chương trình Java hay Python thì dùng `jstack`, `py-spy dump` để thấy dòng code.

## Khác nhau giữa `nohup`, `disown` và `setsid`?

`nohup` chạy chương trình với HUP bị bỏ qua và chuyển output ra `nohup.out` nếu bạn không tự chuyển hướng. `disown` áp cho việc đã chạy: shell xoá nó khỏi danh sách job nên không gửi HUP khi thoát. `setsid` chạy chương trình trong một phiên mới, tách hẳn khỏi terminal. Cả ba không tự khởi động lại chương trình khi nó chết.

## `ps aux` hiện mật khẩu database trong dòng lệnh. Vấn đề là gì?

Dòng lệnh của mọi tiến trình được ghi ở `/proc/PID/cmdline` và mặc định ai trên máy cũng đọc được. Mật khẩu phải đi qua tệp chỉ chủ đọc được, qua stdin, hoặc biến môi trường (`/proc/PID/environ` chỉ chủ và root đọc được, nhưng con kế thừa hết). Đổi mật khẩu đó, vì nó còn có thể nằm trong lịch sử lệnh và log.

## `nice` có làm chương trình của bạn chạy nhanh hơn không?

Không trực tiếp. Nó chỉ quyết định phần chia khi nhiều tiến trình tranh CPU. Máy rảnh thì `nice 19` chạy nhanh như `nice 0`. Nó cũng không giúp gì khi nút thắt là đĩa hay mạng. Dùng để những việc nặng không gấp (nén, sao lưu, biên dịch) không làm chậm việc đang phục vụ người dùng. Muốn giới hạn cứng thì dùng cgroup.

## Ctrl-C không dừng được chương trình. Thử gì tiếp?

Chương trình có thể bắt hoặc bỏ qua INT. Thử Ctrl-\ (QUIT), nhiều chương trình kèm theo bản ghi bộ nhớ. Hoặc Ctrl-Z để lấy lại dấu nhắc rồi `kill %1`, cuối cùng `kill -9 %1`. Nếu cả Ctrl-Z cũng không ăn thì mở terminal khác, tìm PID bằng `pgrep`. Trong pipe, Ctrl-C gửi cho mọi lệnh của pipe.
