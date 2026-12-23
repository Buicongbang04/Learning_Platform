# Lời giải: M03 User, quyền và dịch vụ

Ví dụ dưới dùng lan, minh là người mới và quang là người cũ. Trong phòng tập, tên khác đi.

## 1. Chỗ làm việc chung

```bash
sudo groupadd sach
for u in lan minh; do sudo useradd -m -s /bin/bash -G sach "$u"; done
sudo chgrp -R sach /srv/sach
sudo chmod -R u=rwX,g=rwX,o= /srv/sach
sudo find /srv/sach -type d -exec chmod g+s {} +
```

`g+s` trên **mọi** thư mục con làm tệp mới thuộc nhóm `sach`. Thiếu nó, tệp mới thuộc nhóm riêng của người tạo: người kia chỉ đọc được nhờ quyền dành cho mọi người, và với umask 027 thì mất. `X` hoa chỉ thêm quyền chạy cho thư mục, không biến tệp thường thành chương trình.

## 2. Người đã nghỉ

```bash
sudo usermod -L -e 1 -s /usr/sbin/nologin quang
sudo pkill -KILL -u quang
sudo grep -rl '^quang' /etc/sudoers.d
sudo rm /etc/sudoers.d/TỆP-VỪA-TÌM-THẤY
sudo mv /home/quang/.ssh /home/quang/.ssh-da-thu-hoi
```

`usermod -L` chỉ khoá mật khẩu; khoá SSH vẫn dùng được. `-e 1` đặt ngày hết hạn trong quá khứ, chặn mọi cách đăng nhập. Tệp trong `sudoers.d` có thể mang tên bất kỳ nên phải tìm theo nội dung. Ngoài đời còn: khoá của người này trong `authorized_keys` của **tài khoản khác**, mật khẩu dùng chung, token trên các dịch vụ ngoài.

## 3. Dịch vụ ban-sach

```bash
sudo useradd -r -s /usr/sbin/nologin bansach
sudo chown root:bansach /etc/ban-sach.conf && sudo chmod 640 /etc/ban-sach.conf
sudo chown -R bansach: /var/lib/ban-sach && sudo chmod 750 /var/lib/ban-sach
sudo pkill -f /opt/ban-sach/chay.py
```

```ini
[Unit]
Description=Trang bán sách
After=network.target

[Service]
User=bansach
ExecStart=/opt/ban-sach/chay.py
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

Hai bẫy: bản chạy tay vẫn giữ cổng 8000, và tệp `khoi-dong.txt` do root tạo khiến dịch vụ chết vì không ghi được (`chown` phải có `-R`). `640 root:bansach` tốt hơn `600 bansach:`: chương trình đọc được cấu hình của mình mà không sửa được.

## 4. Quyền vừa đủ

```bash
echo 'minh ALL=(root) NOPASSWD: /usr/bin/systemctl restart ban-sach' | sudo tee /etc/sudoers.d/minh
sudo chmod 440 /etc/sudoers.d/minh
sudo visudo -c
sudo -u minh sudo -n -l
```

Không dùng `*` ở cuối: nó khớp cả `restart ban-sach dich-vu-khac`. Không cho `systemctl` trần: `systemctl edit` là một cách lấy quyền root.

## 5. Báo cáo đêm

```bash
systemctl status bao-cao-dem.service bao-cao-dem.timer
journalctl -u bao-cao-dem -n 20
sudo systemctl start bao-cao-dem.service      # thử ngay, không chờ tới đêm
sudo systemctl enable --now bao-cao-dem.timer
```

Có hai tầng hỏng. Dịch vụ không chạy được vì một trong ba lý do: thư mục đích thuộc root, tệp cấu hình chỉ root đọc được, hoặc script mất quyền chạy (`203/EXEC`). Và timer không được bật, hoặc chỉ bật cho lần này mà chưa `enable`.
