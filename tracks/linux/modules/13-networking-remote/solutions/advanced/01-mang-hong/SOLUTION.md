# Lời giải: Mạng hỏng ở đâu?

Cùng một thứ tự cho mọi sự cố mạng. Dừng ở câu hỏi đầu tiên có câu trả lời "không":

| Câu hỏi | Lệnh | Nếu không |
| --- | --- | --- |
| Card có bật, có địa chỉ đúng không? | `ip -br addr` | `ip link set … up`, `ip addr` |
| Tới được hàng xóm và gateway không? | `ping GATEWAY`, `ip neigh` | Sai mạng, sai mặt nạ, dây hoặc switch |
| Gói tin đi đúng đường không? | `ip route get ĐÍCH` | Thiếu hoặc sai route |
| Tới được máy xa không? | `ping`, `traceroute -n` | Hỏng ở giữa đường, hoặc máy kia chặn ping |
| Tên ra đúng địa chỉ không? | `getent hosts TÊN`, `dig +short TÊN` | `/etc/hosts`, `resolv.conf`, `nsswitch.conf`, máy chủ DNS |
| Cổng có mở không? | `nc -vz -w 2 ĐÍCH CỔNG` | Refused: dịch vụ. Timed out: tường lửa |
| Dịch vụ nghe ở đâu? | `sudo ss -tlnp` | Nghe ở `127.0.0.1`, sai cổng, hoặc không chạy |

Khi mọi thứ trông đúng mà vẫn không chạy, nhìn chính gói tin: `sudo tcpdump -ni lan0 host ĐÍCH`. Gói đi mà không có gói về thì lỗi ở phía kia hoặc trên đường.

## Chỗ hay sai

- **Đổi nhiều thứ cùng lúc.** Mạng thông lại, bạn không biết nhờ đâu, và có thể đã để lại một chỗ hỏng khác.
- **Kết luận "máy chết" vì không ping được.** Nhiều máy chặn ICMP. Thử đúng cổng mình cần.
- **Thêm vào `/etc/hosts` để chữa lỗi DNS.** Nó che lỗi trên một máy, những máy khác vẫn hỏng.
- **Tắt hẳn tường lửa để thử rồi quên bật.** Nếu phải thử, thêm đúng một luật `accept` tạm.
