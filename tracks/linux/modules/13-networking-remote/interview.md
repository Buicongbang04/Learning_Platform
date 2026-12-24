# Câu hỏi phỏng vấn: Mạng và làm việc từ xa

## Người dùng báo "không vào được web". Bạn kiểm tra theo thứ tự nào?

Hỏi trước: mọi người hay một người, từ lúc nào, có gì vừa đổi. Rồi đi từng tầng: từ máy tôi, `getent hosts` xem tên ra đúng địa chỉ không, `nc -vz` cổng 443 xem refused hay timed out, `curl -v` xem dừng ở kết nối, ở TLS hay ở HTTP. Trên máy chủ: dịch vụ có chạy, `ss -tlnp` nghe ở đâu, tường lửa, rồi log. Dừng ở bước đầu tiên hỏng, sửa một thứ rồi thử lại.

## "Connection refused" khác "Connection timed out" thế nào?

Refused: gói đã tới máy kia và nó trả lời "không có ai nghe" bằng một gói RST. Mạng ổn, xem dịch vụ: chưa chạy, sai cổng, hoặc chỉ nghe ở 127.0.0.1. Timed out: không có gì quay về. Nghĩ tới tường lửa `drop`, sai đường đi, hoặc máy không tồn tại. Một tường lửa dùng `reject` cũng có thể cho ra refused, nên đây là manh mối chứ chưa phải kết luận.

## Dịch vụ chạy tốt với `curl localhost:8000` nhưng máy khác không vào được. Vì sao?

Lý do hay gặp nhất: nó nghe ở `127.0.0.1`. `ss -tln` cho thấy ngay. Đổi sang `0.0.0.0` hoặc địa chỉ của card cần dùng. Nếu đã nghe đúng thì tới tường lửa trên máy, rồi tường lửa của nhà cung cấp (security group). Cũng nên hỏi ngược: nó có cần cho máy khác vào không, hay nên đứng sau một reverse proxy?

## `/24` nghĩa là gì? `10.0.5.200/22` có cùng mạng với `10.0.7.10` không?

24 bit đầu là phần mạng, còn 8 bit cho máy: 256 địa chỉ, 254 máy dùng được. Với `/22`, số thứ ba đi theo nhóm bốn: 4, 5, 6, 7 là một mạng, nên `10.0.5.200` và `10.0.7.10` cùng mạng `10.0.4.0/22`. Trên máy, `ip route get` trả lời luôn: không có `via` là cùng mạng.

## Một máy tự nhiên có địa chỉ `169.254.10.7`. Chuyện gì xảy ra?

Máy được đặt để xin địa chỉ qua DHCP mà không ai trả lời, nên nó tự đặt một địa chỉ chỉ dùng trong mạng đó. Nhiều máy chủ Linux không tự đặt mà để card không có IPv4: cùng một nguyên nhân. Kiểm dây và cổng switch, VLAN, rồi máy chủ DHCP: có chạy không, còn địa chỉ để cấp không. `sudo tcpdump -ni eth0 port 67 or port 68` cho thấy câu hỏi có đi ra và có câu trả lời về không.

## Máy có hai đường: `10.0.0.0/8 via A` và `10.1.0.0/16 via B`. Gói tới `10.1.2.3` đi đâu?

Qua B. Đường có phần mạng dài nhất thắng, không phụ thuộc thứ tự trong bảng. Metric chỉ dùng để chọn giữa hai đường có cùng mạng.

## Vì sao đăng nhập SSH bằng khoá an toàn hơn mật khẩu?

Khoá riêng không bao giờ gửi đi: máy chủ chỉ nhận một chữ ký. Khoá không đoán thử được như mật khẩu, và máy chủ giả không lấy được thứ gì để dùng lại. Mất một máy thì chỉ gỡ đúng khoá đó. Phần còn lại phải tự làm: đặt passphrase cho khoá riêng, tắt `PasswordAuthentication`, và dọn `authorized_keys` khi người rời đội.

## Khoá đã nằm trong `authorized_keys` mà SSH vẫn hỏi mật khẩu. Bạn tìm ở đâu?

`ssh -v` xem khoá nào được đưa ra: có khi nó dùng khoá khác, cần `IdentityFile`. Rồi tới quyền: khoá riêng 600, và ở máy chủ `~`, `~/.ssh`, `authorized_keys` không được cho người khác ghi. Log của sshd nói rõ: `journalctl -u ssh`, dòng "bad ownership or modes". Cũng kiểm đúng user chưa, khoá có bị xuống dòng giữa chừng khi dán không.

## ssh báo "REMOTE HOST IDENTIFICATION HAS CHANGED". Bạn làm gì?

Không xoá ngay. Khoá máy chủ đổi vì máy vừa được cài lại, địa chỉ được giao cho máy khác, hoặc có người đứng giữa. Hỏi người quản lý, lấy dấu vân tay qua một kênh khác, xoá đúng dòng cũ bằng `ssh-keygen -R`, nối lại và so. Tắt `StrictHostKeyChecking` là tắt đúng thứ đang bảo vệ mình.

## Cơ sở dữ liệu chỉ nghe ở 127.0.0.1 trên máy chủ. Bạn nối tới nó từ máy mình thế nào?

Đường hầm: `ssh -fN -L 5433:127.0.0.1:5432 may-chu`, rồi nối `127.0.0.1:5433`. `127.0.0.1` thứ hai được hiểu từ phía máy chủ. Không phải mở cơ sở dữ liệu ra mạng, và quyền vào đi theo quyền SSH. Nếu nhiều người cần thường xuyên thì nên dùng VPN hoặc máy trung chuyển.

## `rsync` hơn `scp` ở chỗ nào?

Nó chỉ gửi phần khác nhau, chạy tiếp được khi đứt giữa chừng (`--partial`), giữ quyền và giờ sửa (`-a`), và xoá thứ thừa (`--delete`). Hai điều phải cẩn thận: dấu `/` cuối nguồn, và luôn chạy `-n` trước khi dùng `--delete`.

## Bạn chạy một việc bốn tiếng trên máy chủ rồi mất mạng. Làm sao để nó không chết?

Chạy trong tmux trên chính máy chủ: mất kết nối cũng như tách ra, vào lại bằng `tmux a`. Việc không cần tương tác thì `sudo systemd-run` hoặc một unit, có log và biết mã thoát. `nohup … &` dùng được nhưng khó theo dõi. Lỡ chạy rồi mà không có tmux thì Ctrl-Z, `bg`, `disown`.

## Viết luật tường lửa cho một máy chủ web. Cần những dòng nào, và thứ tự ra sao?

`policy drop` cho chain input. Rồi: cho qua `ct state established,related`; cho qua `lo`; cho qua ICMP và ICMPv6; cổng 22 từ mạng quản trị; 80 và 443 từ mọi nơi. Thiếu dòng đầu thì máy gọi ra ngoài không nhận được trả lời. Chặn ICMPv6 thì IPv6 hỏng. Nạp cả tệp một lượt bằng `nft -f`, và hẹn giờ tự gỡ khi đang làm qua SSH.

## Bạn sửa DNS rồi mà vài người vẫn thấy địa chỉ cũ. Vì sao?

Bản ghi cũ còn trong bộ nhớ của các máy chủ DNS trung gian, của hệ điều hành và của trình duyệt cho tới hết TTL. `dig @ns1…` hỏi thẳng máy chủ giữ tên miền (authoritative) để chắc bản ghi đã đúng, `dig` thường cho thấy TTL còn lại. Lần sau hạ TTL xuống vài phút trước ngày chuyển, và giữ máy cũ chạy thêm ít nhất một TTL.

## Kết nối mở được, gõ lệnh ngắn được, nhưng chép tệp lớn thì đứng. Bạn nghĩ tới gì?

MTU. Gói nhỏ lọt, gói đầy cỡ bị bỏ ở một chặng có MTU nhỏ hơn, thường là VPN hay đường hầm, và thông báo ICMP "cần chia nhỏ" bị tường lửa chặn mất. Thử `ping -M do -s` với cỡ giảm dần. Sửa: đặt MTU thấp hơn cho card của đường hầm, hoặc cho ICMP đi qua.
