# Lời giải: M04 Đĩa, mạng và SSH

## 1. Dời dữ liệu

```bash
sudo parted -s /dev/vdb mklabel gpt mkpart donhang ext4 1MiB 100%
sudo mkfs.ext4 /dev/vdb1
sudo systemctl stop ghi-don
sudo mount /dev/vdb1 /mnt
sudo rsync -aHAX /srv/don-hang/ /mnt/
sudo umount /mnt
sudo mv /srv/don-hang /srv/don-hang.cu && sudo mkdir /srv/don-hang
echo "UUID=$(sudo blkid -s UUID -o value /dev/vdb1) /srv/don-hang ext4 defaults 0 2" | sudo tee -a /etc/fstab
sudo systemctl daemon-reload && sudo mount -a && sudo systemctl start ghi-don
sudo diff -rq /srv/don-hang.cu /srv/don-hang
sudo rm -rf /srv/don-hang.cu
```

Thứ tự quan trọng: dừng dịch vụ, chép, gắn, bật lại, so, rồi mới xoá. Đổi tên bản cũ thay vì gắn đè lên nó: gắn đè thì bản cũ bị che, vẫn chiếm chỗ mà không ai thấy. `rsync -a` với dấu `/` cuối nguồn chép cả quyền của chính thư mục.

`diff` sẽ báo `hom-nay.log` khác, vì dịch vụ đã ghi tiếp vào bản mới. Đó là điều mong đợi.

## 2. Log đầy

```bash
df -h /var/log/quan; sudo du -sh /var/log/quan
sudo lsof +L1
sudo systemctl restart thu-ngan
```

`df` tính cả tệp đã xoá mà chương trình còn mở. `lsof +L1` liệt kê đúng những tệp đó. Khởi động lại chương trình là nó thả tệp ra và mở tệp mới. Làm rỗng qua `/proc/PID/fd/` cũng lấy lại chỗ ngay, nhưng log mới vẫn rơi vào tệp đã bị xoá.

## 3. Khoá SSH

```bash
sudo install -d -m 700 -o giao -g giao ~giao/.ssh
sudo install -m 600 -o giao -g giao ~/giao.pub ~giao/.ssh/authorized_keys
grep -ri 'password\|rootlogin' /etc/ssh/sshd_config.d
sudo sed -i 's/^PasswordAuthentication.*/PasswordAuthentication no/; s/^PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config.d/*.conf
sudo sshd -t && sudo systemctl reload ssh
sudo sshd -T | grep -E 'passwordauth|permitroot'
```

sshd dùng giá trị **gặp đầu tiên**, ngược với phần lớn chương trình khác. Thêm `99-moi.conf` sau tệp của người cũ thì không có tác dụng. `sshd -T` in cấu hình thật sau khi gộp. Làm từ xa thì giữ cửa sổ đang mở, thử vào bằng cửa sổ thứ hai.

## 4. Tường lửa

Trong `/etc/nftables.conf` (thay địa chỉ trong đề vào):

```text
#!/usr/sbin/nft -f
flush ruleset

table inet loc {
    chain vao {
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        meta l4proto { icmp, ipv6-icmp } accept
        tcp dport { 80, 443 } accept
        ip saddr 10.40.7.0/24 tcp dport 22 accept
        ip saddr 10.40.7.31 tcp dport 5432 accept
    }
}
```

```bash
sudo nft -c -f /etc/nftables.conf
sudo systemctl enable --now nftables
```

Lọc theo `iifname "lan0"` cũng đạt cho cổng 22.

## 5. Bản sao

```bash
rsync -avn --delete -e 'ssh -p 2222 -i ~/.ssh/khoa-kho' /srv/hoa-don/ giao@10.40.7.31:/srv/ban-sao/
rsync -a   --delete -e 'ssh -p 2222 -i ~/.ssh/khoa-kho' /srv/hoa-don/ giao@10.40.7.31:/srv/ban-sao/
```

Viết khối `Host kho` trong `~/.ssh/config` thì lệnh ngắn lại còn `rsync -a --delete /srv/hoa-don/ kho:/srv/ban-sao/`. Đây là bản sao chứ chưa phải sao lưu: xoá nhầm ở đây thì lần đồng bộ sau bên kia cũng mất. M05 giải quyết việc đó.
