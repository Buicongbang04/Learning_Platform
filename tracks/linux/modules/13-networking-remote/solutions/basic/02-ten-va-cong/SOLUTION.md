# Lời giải: Tên máy và cổng

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đặt tên | Thêm một dòng vào `/etc/hosts` | Thêm tên vào dòng của địa chỉ đó nếu đã có |
| Hỏi DNS | `dig +short @MÁY-CHỦ TÊN` | `nslookup TÊN MÁY-CHỦ` |
| Đặt DNS | `sudo resolvectl dns lan0 ĐỊA-CHỈ` | Thay `/etc/resolv.conf`; `DNS=` trong `resolved.conf` |
| Tên sai | Xoá tên đó khỏi `/etc/hosts` | Sửa bằng `nano` |
| Cổng ngoài | `ss -tln`, bỏ `127.` và `[::1]` |  |
| Ai giữ cổng | `sudo ss -tlnp`, rồi `kill` | `sudo fuser -k CỔNG/tcp` |
| Đóng hay chặn | `nc -vz -w 2` | `/dev/tcp` cùng `timeout` |

## Chỗ hay sai

- **Dùng `dig` để kiểm `/etc/hosts`.** `dig` không đọc tệp đó. `getent hosts` mới là thứ mà `curl`, `ssh` và mọi chương trình thấy.
- **Sửa địa chỉ trong `/etc/hosts` thay vì xoá.** Hôm nay đúng, lần DNS đổi sau lại sai, và không ai nhớ vì sao.
- **Chạy `ss -tlnp` không có `sudo`.** Cột chương trình để trống khi chương trình của người khác.
- **Coi "refused" là tường lửa.** Tường lửa thường im lặng. Từ chối ngay thường là chương trình chưa chạy, hoặc chỉ nghe ở 127.0.0.1.
