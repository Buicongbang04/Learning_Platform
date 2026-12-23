# Lời giải: Tường lửa với nftables

```bash
sudo nft list ruleset                                      # đọc
sudo nft insert rule inet loc vao tcp dport 8080 accept    # thêm vào đầu
sudo nft -a list chain inet loc vao                        # hiện handle của từng luật
sudo nft delete rule inet loc vao handle 9                 # xoá một luật
```

Bộ luật tối thiểu cho một máy chủ (thay mạng trong đề vào):

```text
flush ruleset

table inet loc {
    chain vao {
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        ip protocol icmp accept
        meta l4proto ipv6-icmp accept
        ip saddr 10.20.0.0/24 tcp dport 22 accept
        tcp dport 80 accept
    }
}
```

Cách khác cũng đạt: để `policy accept` và đặt `drop` làm luật cuối; đặt luật chặn trong một table riêng chạy sớm hơn (`priority -10`).

## Chỗ hay sai

- **Thêm luật vào sau luật chặn tất cả.** `add rule` luôn thêm vào cuối. Dùng `insert`, hoặc `add … handle`.
- **Quên `ct state established,related accept`.** Máy gọi ra ngoài được, nhưng gói trả lời bị chặn khi quay về: trông như mất mạng.
- **Quên `iif "lo" accept`.** Web không nối được tới cơ sở dữ liệu trên cùng máy.
- **Đặt `policy drop` trước khi cho phép cổng 22, trong lúc đang ngồi qua SSH.** Nạp cả tệp một lượt, và hẹn giờ tự gỡ: `sudo systemd-run --on-active=2min nft flush ruleset`.
- **`sudo nft list ruleset > /etc/nftables.conf`.** "Permission denied": dấu `>` là của shell bạn, không phải của `sudo`.
