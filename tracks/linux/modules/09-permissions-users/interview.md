# Câu hỏi phỏng vấn: Quyền và người dùng

## Quyền 640 trên một tệp nghĩa là gì? Còn 750 trên một thư mục?

640: chủ đọc và ghi, nhóm chỉ đọc, người khác không có gì. 750 trên thư mục: chủ làm được mọi thứ, nhóm xem được danh sách và đi vào, người khác không vào được. Với thư mục, `r` là xem tên, `x` là đi vào, `w` là tạo và xoá thứ bên trong.

## Tệp có quyền 644 mà user vẫn bị "Permission denied" khi đọc. Bạn kiểm gì?

Mọi thư mục trên đường tới tệp: thiếu `x` ở một chỗ là đủ chặn. `namei -l /duong/dan` in ra cả đường. Sau đó là ACL (dấu `+` ở cuối cột quyền, xem bằng `getfacl`), SELinux hoặc AppArmor, và cách mount. Kiểm trực tiếp bằng `sudo -u ten cat tep` nhanh hơn suy luận.

## User thường có xoá được tệp của root không?

Được, nếu tệp nằm trong thư mục mà user có quyền `w` và `x`, và thư mục không có sticky bit. Xoá là sửa thư mục, không phải sửa tệp. `/tmp` dùng sticky bit chính vì lý do này.

## Tại sao `chmod 777` là câu trả lời tồi? Bạn làm gì thay vào đó?

Nó cho mọi tài khoản trên máy sửa tệp, kể cả tài khoản của một dịch vụ bị chiếm; nếu là script hay cấu hình thì đó là đường leo quyền. Tôi xác định tiến trình nào cần truy cập và chạy bằng user nào, rồi cho đúng user hoặc nhóm đó: `chgrp www-data`, `chmod 640`, setgid nếu nhiều người cùng ghi.

## setuid là gì? Vì sao `passwd` cần nó?

Chương trình có setuid chạy với quyền của chủ tệp thay vì của người gọi. `passwd` phải ghi `/etc/shadow`, nơi chỉ root ghi được, nên nó thuộc về root và có setuid; bên trong, nó tự kiểm rằng bạn chỉ đổi mật khẩu của mình. Lỗi trong một chương trình như vậy là lỗi leo quyền, nên cần giữ danh sách này ngắn và
theo dõi thay đổi. Linux bỏ qua setuid trên script.

## `umask 022` và `umask 077` khác nhau ra sao?

`umask` là các bit bị bỏ khi tạo mới. Tệp bắt đầu từ 666, thư mục từ 777. Với 022: tệp 644, thư mục 755, mọi người đọc được. Với 077: 600 và 700, chỉ chủ dùng được. Đây là phép bỏ bit chứ không phải phép trừ: `umask 033` cho tệp 644, không phải 633.

## Nhóm 5 người cần cùng sửa tệp trong một thư mục. Bạn dựng thế nào?

Tạo nhóm, thêm 5 người, `chgrp` thư mục và `chmod 2770`. Setgid giữ cho tệp mới thuộc về nhóm. Còn quyền ghi của nhóm trên tệp mới phụ thuộc `umask` của từng người: đặt `umask 002`, hoặc dùng ACL mặc định `setfacl -d -m g:nhom:rwX thu-muc` để không phụ thuộc vào từng người.

## `usermod -G docker lan` có gì sai?

Thiếu `-a`. Lệnh này đặt lại toàn bộ danh sách nhóm phụ, nên `lan` mất các nhóm khác, có thể gồm cả `sudo`. Đúng là `usermod -aG docker lan`. Ngoài ra nên biết: thuộc nhóm `docker` gần như có quyền root, vì có thể mount cả ổ đĩa vào container.

## Bạn cần cho đội hỗ trợ khởi động lại một dịch vụ. Cấp quyền thế nào?

Một tệp trong `/etc/sudoers.d` với đúng lệnh và đúng tham số: `%ho-tro ALL=(root) NOPASSWD: /usr/bin/systemctl restart web.service`. Không cho `systemctl` không kèm tham số, vì nó mở trình phân trang và chạy được mọi dịch vụ. Kiểm bằng `visudo -c` và `sudo -l -U ten`.

## Vì sao cho `sudo vim /etc/app.conf` là cho cả quyền root?

Từ Vim gõ `:!bash` là có shell root, và `:e /etc/shadow` mở được tệp khác. Nhiều chương trình có đường tương tự: `less`, `man`, `find -exec`, `tar --checkpoint-action`, `awk`. Dùng `sudoedit /etc/app.conf`: trình soạn thảo chạy bằng quyền của người dùng, sudo chỉ chép tệp vào và ra.

## Một nhân viên nghỉ việc hôm nay. Bạn làm gì với tài khoản Linux của họ?

Trước hết chặn truy cập: hết hạn tài khoản (`usermod -e 1`), khoá mật khẩu (`-L`), bỏ `~/.ssh/authorized_keys`, kết thúc phiên đang mở, gỡ khỏi `sudo` và các tệp trong `sudoers.d`. Chỉ khoá mật khẩu là chưa đủ vì SSH key vẫn vào được. Sau đó tìm tệp và cron job của họ, bàn giao. Xoá tài khoản sau
cùng, khi chắc không còn gì chạy dưới tên đó.

## Xoá user xong, `ls -l` hiện số 1004 thay cho tên. Nguy hiểm ở đâu?

Tệp chỉ lưu UID. Tên được tra từ `/etc/passwd` lúc hiển thị, và giờ không còn dòng nào. User tạo sau này có thể nhận UID 1004 và lập tức thành chủ của mọi tệp đó. Tìm bằng `find / -xdev -nouser` rồi chuyển chủ.

## Đặt UID khác nhau giữa hai máy thì chuyện gì xảy ra khi chép tệp hoặc dùng chung ổ mạng?

Chủ được giữ theo số, nên `lan` (1001) ở máy này có thể thành `binh` (1001) ở máy kia. `tar` lưu cả tên lẫn số và ưu tiên tên khi mở bằng root, thêm `--numeric-owner` để dùng số. `rsync` cũng khớp theo tên trừ khi có `--numeric-ids`. NFS kiểu cũ tin vào số. Container cũng vậy: UID trong container là UID trên host nếu không bật
user namespace.
