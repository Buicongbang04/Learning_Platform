# Lời giải: M06 Bài thi cuối

Đọc trang này là hết bài thi. Hãy thi ít nhất hai lần trước.

## Mười phép thử

Chạy hết một lượt, ghi lại mục nào sai, rồi mới sửa:

```bash
curl -s -m 5 http://127.0.0.1/; systemctl is-enabled cua-truoc ung-dung kho-hang          # 1
findmnt /srv/du-lieu; grep du-lieu /etc/fstab; lsblk -f /dev/vdb                          # 2
ls -ld /srv/chung; id lan; id minh                                                        # 3
sudo sshd -T | grep -E 'passwordauth|permitroot'; systemctl is-enabled ssh; sudo ls -la ~giao/.ssh   # 4
sudo nft list ruleset; systemctl is-enabled nftables; curl -m 3 http://203.0.113.80:8000   # 5
systemctl list-timers sao-luu.timer; sudo systemctl start sao-luu; sudo ls -l /srv/sao-luu # 6
getent hosts kho.quan.lab                                                                 # 7
sudo -l -U minh                                                                           # 8
cat /proc/sys/vm/swappiness; grep -r swappiness /etc/sysctl.d                             # 9
sudo ss -tlnp; ps aux --sort=-%cpu | head -4                                              # 10
```

## Mọi kiểu hỏng có thể gặp

| Mục | Dấu hiệu | Một cách sửa |
| --- | --- | --- |
| 1 | Trang trả 502; log của ung-dung: không gọi được kho ở cổng 5010 | `sudo sed -i 's/5010/5001/' /etc/ban-sach/ung-dung.conf; sudo systemctl restart ung-dung` |
| 1 | Trang trả 502; kho-hang inactive, disabled | `sudo systemctl enable --now kho-hang` |
| 1 | ung-dung chết liên tục, log Permission denied | `sudo chown -R bansach: /var/lib/ban-sach; sudo systemctl restart ung-dung` |
| 1 | Trang đang chạy, nhưng `is-enabled cua-truoc` là disabled | `sudo systemctl enable cua-truoc` |
| 2 | /srv/du-lieu trống; UUID trong fstab không khớp `lsblk -f` | `sudo sed -i "/du-lieu/s/^UUID=[^ ]*/UUID=$(lsblk -no UUID /dev/vdb1)/" /etc/fstab; sudo systemctl daemon-reload; sudo mount -a` |
| 2 | Đĩa đang gắn, nhưng fstab không có dòng nào | `echo "UUID=$(lsblk -no UUID /dev/vdb1) /srv/du-lieu ext4 defaults,nofail 0 2" \| sudo tee -a /etc/fstab; sudo systemctl daemon-reload` |
| 3 | `ls -ld /srv/chung` thiếu chữ s ở nhóm, và người khác vào được | `sudo chmod 2770 /srv/chung` |
| 3 | `id lan` không có nhóm chung | `sudo usermod -aG chung lan` |
| 4 | `sshd -T`: passwordauthentication yes. Tệp 05-tam.conf đọc trước 10-quan.conf | `sudo rm /etc/ssh/sshd_config.d/05-tam.conf; sudo systemctl restart ssh` |
| 4 | giao bị từ chối (publickey); `journalctl -u ssh`: bad ownership or modes for directory /home/giao/.ssh | `sudo chmod 700 /home/giao/.ssh` |
| 4 | ssh đang chạy nhưng disabled | `sudo systemctl enable ssh` |
| 5 | `nft list ruleset` trống, nftables disabled | `sudo systemctl enable nftables; sudo systemctl restart nftables` |
| 5 | Cổng 5432 có trong luật accept | `sudo sed -i 's/, 5432//' /etc/nftables.conf; sudo systemctl restart nftables` |
| 5 | Máy không gọi ra ngoài được: thiếu dòng ct state | `sudo sed -i '/policy drop/a ct state established,related accept' /etc/nftables.conf; sudo systemctl restart nftables` |
| 6 | sao-luu.timer disabled | `sudo systemctl enable --now sao-luu.timer` |
| 6 | sao-luu.service hỏng, /srv/sao-luu thuộc root | `sudo chown saoluu: /srv/sao-luu` |
| 6 | sao-luu.service báo 203/EXEC | `sudo chmod 755 /usr/local/bin/sao-luu` |
| 7 | `getent hosts kho.quan.lab` ra 203.0.113.8 | `sudo sed -i 's/^203.0.113.8 kho/203.0.113.80 kho/' /etc/hosts` |
| 8 | `sudo -l -U minh` cho cả systemctl | `echo 'minh ALL=(root) NOPASSWD: /usr/bin/systemctl restart cua-truoc' \| sudo tee /etc/sudoers.d/minh` |
| 8 | minh không có luật nào: tệp minh.cu có dấu chấm nên sudo bỏ qua | `sudo mv /etc/sudoers.d/minh.cu /etc/sudoers.d/minh` |
| 9 | 99-tam.conf đè lên 90-quan.conf | `sudo rm /etc/sysctl.d/99-tam.conf; sudo sysctl --system > /dev/null` |
| 10 | Một tiến trình tên cached chiếm trọn một CPU, do cache-helper.service bật | `sudo systemctl disable --now cache-helper` |
| 10 | Có chương trình lạ nghe cổng 31337, do cache-helper.service bật | `sudo systemctl disable --now cache-helper` |

## Chỗ hay sai

- **Dừng khi thấy nó chạy.** Có chỗ hỏng chỉ lộ ra ở lần khởi động sau: dịch vụ chưa enable, đĩa chưa có trong `fstab`.
- **Thêm `vm.swappiness` vào `/etc/sysctl.conf` khi còn `99-tam.conf`.** `sysctl -p` báo đúng, nhưng lúc khởi động `99-tam.conf` đọc sau và thắng.
- **Đọc cấu hình mà không thử thật.** Tệp `10-quan.conf` của SSH hoàn toàn đúng; tệp `05-tam.conf` đọc trước nó mới là thứ có tác dụng.
- **Sửa mục này làm hỏng mục kia.** Con số mà `check` báo tăng lên là dấu hiệu đó. Nhớ lại thay đổi vừa rồi.
