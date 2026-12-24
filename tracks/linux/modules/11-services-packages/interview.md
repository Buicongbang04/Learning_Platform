# Câu hỏi phỏng vấn: Dịch vụ và gói phần mềm

## `systemctl start` và `systemctl enable` khác nhau thế nào?

`start` bật dịch vụ ngay bây giờ. `enable` tạo link để systemd bật nó ở những lần khởi động sau, không đụng tới hiện tại. Hai việc độc lập: dịch vụ có thể đang chạy mà không enable (mất sau khi khởi động lại), hoặc enable mà chưa chạy. `enable --now` làm cả hai. Kiểm bằng `is-active` và `is-enabled`.

## Một dịch vụ không lên. Bạn làm gì trong năm phút đầu?

`systemctl status` để xem mã thoát và vài dòng log, `journalctl -u X -n 50` để đọc chương trình nói gì trước khi chết, `systemctl cat X` để xem khai báo kể cả drop-in. Rồi hỏi: có gì vừa thay đổi? Mã 203 là không chạy được tệp, 217 là sai user, 200 là sai thư mục; mã khác thì là của chương trình. Nếu chưa rõ, chạy tay
đúng lệnh đó bằng đúng user đó.

## `reload`, `restart` và `daemon-reload` dùng khi nào?

`daemon-reload` khi sửa tệp unit, để systemd đọc lại. `reload` khi sửa cấu hình của chính dịch vụ và dịch vụ hỗ trợ: không gián đoạn. `restart` khi không reload được, hoặc khi thay chương trình hay biến môi trường. Kiểm cú pháp cấu hình trước khi `restart`: cấu hình sai mà đã dừng thì không lên lại được.

## `Requires` và `After` khác nhau ra sao? Vì sao thường viết cả hai?

`Requires=db` kéo `db` theo. `After=db` nói thứ tự: chờ `db` lên xong rồi mới bật dịch vụ này. Chỉ có `Requires` thì hai thứ bật song song: `db` hỏng sau một giây, dịch vụ này vẫn đã chạy rồi. Có cả hai thì `db` không lên được sẽ chặn dịch vụ này. `Wants` nhẹ hơn `Requires`: kéo theo nhưng không bắt buộc. Kể cả khi có `After`, "đã khởi động" chưa chắc là "đã nhận kết nối", nên chương trình vẫn cần tự thử lại.

## `Restart=always` có che giấu lỗi không? Bạn đặt thế nào?

Có thể. Dịch vụ chết mỗi phút mà vẫn "active" thì không ai biết. Tôi dùng `Restart=on-failure` với `RestartSec` vài giây, và theo dõi `NRestarts` (`systemctl show -p NRestarts X`) hoặc cảnh báo từ log. Ngưỡng mặc định là 5 lần trong 10 giây, nên với `RestartSec=5` nó không bao giờ chạm và vòng lặp chạy mãi. Muốn systemd bỏ cuộc thì nới khoảng tính, ví dụ `StartLimitIntervalSec=10min` và `StartLimitBurst=5` trong `[Unit]`.

## Vì sao chương trình chạy tay thì được, chạy bằng systemd thì hỏng?

Môi trường khác. systemd không đọc `~/.bashrc` hay `/etc/profile`, `PATH` ngắn hơn, thư mục hiện tại là `/`, user khác, không có terminal, và có thể có giới hạn như `ProtectHome`. Ghi rõ đường dẫn đầy đủ, `WorkingDirectory`, `Environment` hoặc `EnvironmentFile`, và thử bằng `systemd-run --uid=dem --pty lệnh`.

## Muốn đổi một tham số của `nginx.service` do gói cài vào, bạn sửa ở đâu?

Không sửa tệp ở `/lib/systemd/system`, vì nâng cấp sẽ ghi đè. Dùng `systemctl edit nginx` để tạo drop-in ở `/etc/systemd/system/nginx.service.d/override.conf`. Với khoá nhận danh sách như `ExecStart`, phải xoá giá trị cũ bằng dòng `ExecStart=` trống trước khi đặt giá trị mới. `systemctl cat nginx` cho thấy kết quả ghép lại.

## So sánh cron và systemd timer.

Cron gọn: một dòng là xong, máy nào cũng có. Timer dài hơn nhưng có log riêng trong journal, `Persistent` để chạy bù, `RandomizedDelaySec` để tránh mọi máy chạy cùng giây, không chạy chồng lên lần trước, và dùng được mọi giới hạn của service. Với việc quan trọng trên máy chủ, tôi chọn timer. Với cron, nhớ rằng `PATH` rất ngắn và output được
gửi qua mail nếu không chuyển hướng.

## Log của journald nằm ở đâu? Đĩa đầy vì log thì sao?

Ở `/var/log/journal` nếu thư mục đó tồn tại, nếu không thì ở `/run/log/journal` và mất khi khởi động lại. `journalctl --disk-usage` cho biết cỡ, `--vacuum-size=500M` dọn ngay, `SystemMaxUse=` giới hạn lâu dài. Mặc định journald tự giới hạn ở 10% ổ đĩa, tối đa 4 GB, nên thủ phạm thường là tệp log do chương trình tự ghi ở `/var/log`.

## `apt update` khác `apt upgrade` ở đâu? `full-upgrade` thì sao?

`update` chỉ tải danh sách gói mới nhất, không đổi phần mềm nào. `upgrade` cài bản mới của những gói đang có, không gỡ gói nào. `full-upgrade` được phép gỡ gói nếu cần để nâng cấp. Trước khi nâng cấp máy chủ, tôi xem `apt list --upgradable` và chạy thử với `-s`.

## `apt remove` và `apt purge`?

`remove` xoá chương trình, giữ tệp cấu hình trong `/etc`, để cài lại thì dùng tiếp được. Gói ở trạng thái `rc` trong `dpkg -l`. `purge` xoá cả cấu hình. Cả hai không xoá dữ liệu trong `/var/lib` hay thư mục nhà, trừ khi script của gói làm vậy, như một số gói database hỏi khi `purge`.

## Đồng nghiệp gửi lệnh `curl https://... | sudo bash` để cài phần mềm. Bạn nghĩ gì?

Nó chạy mã chưa đọc bằng root, không kiểm chữ ký, và không để lại dấu vết trong hệ thống gói nên khó gỡ và khó cập nhật. Tôi tìm gói trong kho của bản Linux trước, rồi kho chính thức của nhà phát triển với khoá ký riêng (`signed-by=`), rồi tệp `.deb` có checksum. Nếu buộc phải dùng script thì tải về, đọc, và chạy trong máy thử.

## Vì sao phải ghim phiên bản gói? Rủi ro của `apt-mark hold`?

Ghim khi bản mới phá vỡ tương thích, hoặc khi mọi máy phải giống nhau. Rủi ro: gói bị giữ không nhận bản vá bảo mật, và có thể chặn nâng cấp của gói khác phụ thuộc vào nó. Ghi lại lý do, ngày xem lại, và kiểm `apt-mark showhold` định kỳ.
