# Câu hỏi phỏng vấn: Khám máy chủ và tìm lỗi

## Bạn được giao một máy chủ lạ, không có tài liệu. Mười phút đầu làm gì?

Chỉ xem. `w`, `nproc`, `free -m`, `df -h` cho sức khoẻ chung. `systemctl --failed` và `journalctl -p err -b` cho chỗ đang hỏng. `sudo ss -tlnp` cho biết máy này làm nghề gì và mở gì ra ngoài. `systemctl list-timers` và crontab cho việc chạy ngầm. `last` cho biết ai dùng. Rồi ghi lại, hỏi xem có sao lưu không, trước khi đổi bất cứ thứ gì.

## Load average 12. Có đáng lo không?

Còn tuỳ số CPU và ai góp vào load. Trên 32 CPU thì không, trên 4 CPU thì có. Trên Linux, load còn tính tiến trình đang chờ đĩa, nên load cao mà CPU rảnh là dấu hiệu đĩa hoặc ổ mạng bị nghẽn. Tôi xem `vmstat 1`: cột `r` cao là thiếu CPU, cột `b` và `wa` cao là chờ đĩa. So ba con số để biết đang tăng hay đang giảm.

## `free` báo chỉ còn 200 MB trên 16 GB. Máy có thiếu RAM không?

Chưa chắc. Nhìn cột `available`: phần lớn RAM "đã dùng" là bộ nhớ đệm cho đĩa, trả lại được ngay. Thiếu RAM thật thì `available` thấp, `si` và `so` trong `vmstat` khác 0 liên tục, `/proc/pressure/memory` tăng, và cuối cùng là OOM killer trong log của kernel.

## Dịch vụ chết mà log của nó không có dòng nào. Bạn tìm ở đâu?

`systemctl status` cho mã thoát hoặc tín hiệu. Tín hiệu 9 thì nghĩ tới OOM: `journalctl -k` tìm "Killed process", và xem dịch vụ có `MemoryMax` không, vì khi đó nó bị giết dù máy còn RAM. Tín hiệu 11 là lỗi của chính chương trình, xem `coredumpctl`. Cũng có thể có người hay script `kill` nó: xem timer, cron và lịch sử sudo quanh giờ đó.

## Trang web trả 502. Bạn làm gì?

502 là cửa trước (nginx) sống nhưng không nói chuyện được với tầng sau. Đọc log lỗi của nginx: "connection refused" là ứng dụng không chạy hoặc sai cổng, "prematurely closed connection" là nó chết giữa chừng. Nếu nó treo thì nginx thường trả 504 chứ không phải 502. Gọi thẳng ứng dụng bằng `curl` từ chính máy đó. Rồi `systemctl status` và log của ứng dụng. Không khởi động lại nginx: nó không phải chỗ hỏng.

## Dịch vụ chậm nhưng CPU, RAM, đĩa của máy đều thảnh thơi. Còn lý do nào?

Nó bị giới hạn: `CPUQuota` hay giới hạn của container, xem `nr_throttled` trong `cpu.stat`. Nó đang chờ thứ khác: cơ sở dữ liệu, một API, DNS chậm; `strace -p` hoặc `ss -tnp` cho thấy. Nó hết thứ bên trong: luồng, kết nối trong pool. Hoặc nó chờ khoá. Điểm chung là máy không bận, nên nhìn vào chính tiến trình chứ không nhìn vào máy.

## Trong log SSH có hàng nghìn lần sai mật khẩu. Bạn có báo động không?

Không, nếu chỉ có vậy: máy nào mở cổng 22 ra Internet cũng bị dò cả ngày. Điều tôi kiểm là có địa chỉ nào trong số đó có dòng `Accepted` không. Sau đó tắt đăng nhập bằng mật khẩu, giới hạn cổng 22 theo mạng hoặc VPN. `fail2ban` giảm bớt rác trong log, nhưng không thay được hai việc trên.

## Bạn thấy một địa chỉ dò mật khẩu rồi vào được. Bước tiếp theo?

Coi là máy đã bị chiếm. Báo người phụ trách an ninh theo quy trình. Cô lập mạng nhưng không tắt máy, chép log và bộ nhớ nếu có thể. Khoá tài khoản, thu hồi mọi khoá và mật khẩu từng nằm trên máy, vì chúng có thể đã lộ. Tìm xem nó đi tiếp tới đâu. Máy thì dựng lại từ bản sạch chứ không dọn: không ai chắc mình đã tìm hết cửa sau.

## Sự cố đang diễn ra và khách không mua được hàng. Bạn tìm nguyên nhân hay khôi phục trước?

Khôi phục trước: quay về bản cũ, chuyển sang máy dự phòng, tắt tính năng vừa bật. Nhưng dành ra nửa phút chụp lại bằng chứng, như log, `ps`, `ss`, vì khởi động lại là mất. Có người chỉ huy và người ghi lại dòng thời gian. Nguyên nhân gốc tìm sau, khi không còn áp lực.

## Bạn sửa một tệp trong /etc, mấy phút sau nó trở lại như cũ. Chuyện gì?

Có thứ khác quản tệp đó: Ansible, Puppet, cloud-init, một timer chép từ mẫu, hoặc nó là symlink tới tệp được sinh ra, như `resolv.conf`. Tìm dòng chú thích đầu tệp, xem `systemctl list-timers` và journal quanh lúc nó đổi, hoặc đặt `auditctl -w` để bắt quả tang. Rồi sửa ở nguồn. Tắt công cụ quản lý là tạo ra một máy không giống máy nào khác.

## Mười dịch vụ cùng báo lỗi. Làm sao biết bắt đầu từ đâu?

Xếp mọi lỗi lên một trục thời gian và tìm cái đầu tiên, bỏ qua những lỗi lẻ tẻ vẫn có hằng ngày. Dịch vụ kêu to nhất thường chỉ là nạn nhân gọi nhiều nhất. Song song đó vẽ xem ai phụ thuộc vào ai: thứ mà mọi nạn nhân cùng dùng là ứng viên số một, thường là cơ sở dữ liệu, DNS, đĩa hoặc mạng.

## Thế nào là một bản tường trình sự cố tốt?

Ngắn, có dòng thời gian bằng giờ thật, nói rõ khách bị ảnh hưởng gì và bao lâu, nguyên nhân gốc chứ không dừng ở "do lỗi cấu hình", và vài việc cụ thể có người nhận, có hạn. Không đổ lỗi cho người: nếu một lần gõ nhầm làm sập hệ thống thì điều cần sửa là hệ thống cho phép điều đó. Phần hay bị quên là: vì sao mất từng ấy thời gian mới phát hiện.
