# Câu hỏi phỏng vấn: Đĩa và quá trình khởi động

## Máy chủ báo "No space left on device". Bạn làm gì?

`df -h` để biết filesystem nào đầy, `df -i` để loại trừ hết inode. Rồi `du -xsh` từ gốc filesystem đó, đi dần vào nhánh to nhất. Nếu tổng của `du` nhỏ hơn `df` nhiều, `lsof +L1` tìm tệp đã xoá mà chương trình còn mở. Dọn thứ an toàn trước (log cũ, cache của apt), không xoá thứ chưa biết là gì. Xong thì tìm nguyên nhân: logrotate không chạy, hay log đang nói quá nhiều.

## `df` báo đầy nhưng `du` cộng lại chỉ một nửa. Vì sao?

Ba lý do hay gặp. Tệp đã xoá nhưng chương trình còn mở, chỗ chỉ được trả khi nó đóng tệp. Có tệp nằm dưới một điểm gắn, bị đĩa gắn đè lên che mất. Hoặc `du` chạy không có quyền root nên bỏ qua thư mục. ext4 còn để dành khoảng 5% cho root, nên người dùng thường gặp "đầy" sớm hơn.

## `df -h` còn trống mà vẫn không tạo được tệp. Chuyện gì?

Hết inode: `df -i` là 100%. Thường do hàng triệu tệp nhỏ, như session hay hàng đợi thư. Tìm thư mục có nhiều tệp nhất bằng `du --inodes -x / | sort -n | tail`, xoá, rồi sửa thứ sinh ra chúng. Số inode của ext4 cố định lúc định dạng; muốn nhiều hơn phải nới filesystem hoặc định dạng lại. Ngoài ra còn quota và filesystem đang ở chế độ chỉ đọc, nhưng hai thứ đó báo lỗi khác.

## Thêm một ổ mới vào máy chủ, bạn làm những bước nào?

`lsblk -f` để chắc đúng đĩa và nó trống. Phân vùng GPT, `mkfs`, tạo thư mục, gắn thử, đặt chủ và quyền. Lấy UUID ghi vào `/etc/fstab`, thêm `nofail` nếu máy vẫn cần lên khi thiếu ổ này. `systemctl daemon-reload`, `umount`, `mount -a`, `findmnt --verify`. Nếu được thì khởi động lại thử ngay, khi còn đang nhớ mình vừa đổi gì.

## Vì sao fstab nên dùng UUID chứ không phải `/dev/sdb1`?

Tên `sdX` theo thứ tự kernel tìm thấy đĩa. Thêm một ổ, đổi cổng, hoặc khởi động nhanh chậm khác đi là `sdb` thành `sdc`, và máy gắn nhầm hoặc không gắn được. UUID nằm trong filesystem nên đi theo dữ liệu. Volume LVM có tên ổn định nên dùng `/dev/kho/anh` cũng được. Lưu ý: chép nguyên một đĩa bằng `dd` thì hai đĩa trùng UUID.

## Sau khi khởi động lại, máy đứng ở "Give root password for maintenance". Bạn xử lý ra sao?

Đó là emergency mode, đa số do một dòng `fstab` sai. Đăng nhập root, đọc `journalctl -xb -p err`, rồi `systemctl --failed`. Đĩa không tìm thấy chỉ hiện trong journal ("Timed out waiting for device"), không nằm trong danh sách `--failed`. Nếu ổ gốc đang chỉ đọc thì `mount -o remount,rw /`. Sửa dòng sai hoặc tạm thêm `#` ở đầu, `mount -a` để chắc không còn lỗi, rồi khởi động lại. Để lần sau không gặp: chạy `findmnt --verify` sau mỗi lần sửa và dùng `nofail` cho ổ phụ.

## Kể lại những gì xảy ra từ lúc bật máy tới lúc đăng nhập được.

Firmware kiểm phần cứng và nạp GRUB. GRUB đọc cấu hình, nạp kernel và initramfs. Kernel khởi động driver, chạy initramfs: một hệ thống nhỏ trong RAM có đủ thứ để tìm và gắn ổ gốc (LVM, mã hoá). Rồi nó chuyển sang ổ gốc và chạy systemd với PID 1. systemd gắn các đĩa trong `fstab`, bật dịch vụ theo phụ thuộc tới target mặc định. Biết các chặng này thì nhìn máy dừng ở đâu là khoanh được vùng lỗi.

## Quên mật khẩu root, không có tài khoản nào khác. Bạn vào lại bằng cách nào?

Ở GRUB bấm `e`, thêm `init=/bin/bash` vào cuối dòng `linux`, Ctrl-X. Trong shell: `mount -o remount,rw /`, `passwd`, `sync`, `exec /sbin/init`. Trên máy dùng SELinux cần thêm `touch /.autorelabel`. Điều này cũng có nghĩa ai chạm được vào máy là vào được. Chặn thì phải mã hoá đĩa; mật khẩu GRUB chỉ làm khó thêm.

## LVM giải quyết việc gì? Khi nào bạn không dùng?

Nó tách dung lượng khỏi đĩa vật lý: nới volume khi đang chạy, thêm đĩa vào nhóm, chụp snapshot, chuyển dữ liệu sang đĩa khác bằng `pvmove`. Đổi lại là thêm một tầng phải hiểu khi cứu máy. Trên cloud, nơi nới được đĩa ảo trực tiếp, một filesystem trên một đĩa thường đơn giản hơn. LVM thông thường không chống hỏng đĩa.

## Đã `lvextend` mà `df` không thay đổi. Vì sao?

Volume rộng ra nhưng filesystem bên trong chưa biết. Chạy `resize2fs /dev/kho/anh` cho ext4 hoặc `xfs_growfs /srv/anh` cho XFS, cả hai làm được khi đang gắn. Lần sau dùng `lvextend -r` để nó làm luôn. Chiều ngược lại phải cẩn thận: thu filesystem trước, volume sau, sai thứ tự là mất dữ liệu.

## Máy chủ có nên có swap không? Đặt swappiness bao nhiêu?

Thường là nên có một ít: nó để kernel cất phần bộ nhớ không dùng tới và cho ta thời gian phản ứng trước khi OOM killer ra tay. Nhưng máy liên tục đọc ghi swap thì chậm tới mức như treo, nên swap không thay được RAM. Máy cơ sở dữ liệu hay hạ `vm.swappiness` xuống khoảng 1–10. kubelet mặc định không chịu chạy khi có swap. Tôi nhìn `si`, `so` của `vmstat` thay vì nhìn lượng swap đang dùng.

## `umount` báo "target is busy". Bạn làm gì?

Có tiến trình đang mở tệp hoặc đứng trong đó. `fuser -vm /srv/kho` hoặc `lsof +f -- /srv/kho` cho biết là ai, có khi là chính shell của tôi. Dừng dịch vụ đó đàng hoàng rồi gỡ. `umount -l` chỉ giấu điểm gắn đi: tiến trình vẫn ghi vào đĩa, nên rút đĩa ra lúc đó là mất dữ liệu.

## Hệ thống tệp tự nhiên chuyển sang chỉ đọc. Bạn nghĩ tới gì?

ext4 gặp lỗi thì chuyển sang chỉ đọc để không làm hỏng thêm. `dmesg` cho biết lỗi filesystem hay lỗi I/O của đĩa. Nếu là lỗi đĩa, ưu tiên cứu dữ liệu và thay đĩa (`smartctl -a`). `fsck` chỉ chạy khi filesystem **không** gắn. Gắn lại đọc ghi mà không tìm nguyên nhân là đánh cược với dữ liệu.
