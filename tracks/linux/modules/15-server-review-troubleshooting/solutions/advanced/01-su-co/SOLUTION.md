# Lời giải: Sự cố trên trang bán sách

| Nhiệm vụ | Bằng chứng | Chỗ cần sửa |
| --- | --- | --- |
| Trang 502 | `curl` từng cổng, `journalctl -u ung-dung` | Tuỳ seed: cổng, địa chỉ kho, dịch vụ tắt, quyền dữ liệu, quyền cấu hình |
| Đĩa đầy lại | `du -ah`, `lsof +D` | `muc=debug` trong `/etc/theo-doi.conf` |
| Sau khởi động | `systemctl is-enabled`, `findmnt`, `/etc/fstab` | `enable`, hoặc thêm dòng vào `fstab` |
| Lại hỏng | `systemctl list-timers`, `journalctl` | Bản gốc mà việc đồng bộ chép từ đó |
| Hỏng đầu tiên | `journalctl -p err -o short-precise` | |

Ở nhiệm vụ đầu, đi theo thứ tự này là đủ cho mọi nguyên nhân:

```bash
for p in 80 8000 5001; do echo "$p: $(curl -s -m 5 http://127.0.0.1:$p/ || echo hỏng)"; done
systemctl status kho-hang ung-dung cua-truoc
journalctl -u ung-dung -u cua-truoc -n 20
```

## Chỗ hay sai

- **Khởi động lại tầng báo lỗi.** Tầng ngoài báo 502 vì tầng trong hỏng. Khởi động lại nó không đổi gì.
- **Sửa hậu quả.** Dọn đĩa, sửa bản chép, gắn đĩa bằng tay: hôm nay chạy, vài giờ hay lần khởi động sau lại hỏng.
- **Tắt luôn thứ gây phiền.** Dịch vụ theo dõi và việc đồng bộ còn làm việc khác. Sửa đúng chỗ sai của nó.
- **Đổi ba thứ cùng lúc rồi thấy chạy.** Bạn không biết cái nào chữa được, và có thể đã để lại một chỗ hỏng mới.
