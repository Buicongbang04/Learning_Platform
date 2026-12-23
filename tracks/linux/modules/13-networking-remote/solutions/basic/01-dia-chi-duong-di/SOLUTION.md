# Lời giải: Địa chỉ và đường đi

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đọc địa chỉ | `ip -br addr` | `ip addr show dev CARD` |
| Cùng mạng | `ip route get` từng địa chỉ | Tính từ `/n` |
| Đường đi | `ip route get ĐÍCH` | Đọc `ip route`, chọn mạng hẹp nhất |
| MAC | `ping` rồi `ip neigh` | `sudo arping -c 1 -I lan0 ĐỊA-CHỈ` |
| Đặt địa chỉ | `ip addr add A/24 dev lan0`, `ip link set lan0 up` | Viết mặt nạ dài: `A/255.255.255.0` |
| Thêm đường | `ip route add MẠNG/24 via ROUTER` |  |
| Giữ lại | Tệp `.network` trong `/etc/systemd/network` | Tách ra `[Address]` và `[Route]` |

Tệp `/etc/systemd/network/10-lan0.network` hoàn chỉnh trông như sau (thay bằng địa chỉ trong đề):

```ini
[Match]
Name=lan0

[Network]
Address=10.20.0.5/24
Gateway=10.20.0.1
```

## Chỗ hay sai

- **Quên `/24` khi đặt địa chỉ.** `ip` hiểu là `/32`: máy có địa chỉ nhưng không có hàng xóm nào.
- **Đoán "cùng mạng" bằng ba số đầu.** Mạng `/26` cắt giữa số cuối, mạng `/22` trải qua bốn giá trị của số thứ ba.
- **Đổi đường mặc định để tới một mạng.** Mạng đó thông, mọi nơi khác mất.
- **Đặt đuôi tệp là `.conf`.** systemd-networkd chỉ đọc `.network`, `.netdev` và `.link`, và không báo gì khi bỏ qua.
