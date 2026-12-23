# Lời giải: Container hỏng

| Triệu chứng | Nhìn ở đâu | Sửa |
| --- | --- | --- |
| Mã 137 | `journalctl -k`, dòng `oom-kill` | Nới `ram=`, hoặc chữa chỗ tốn RAM |
| Không ra ngoài | `ping` từng chặng, `ip_forward`, `nft list ruleset` | Bật chuyển gói, thêm `masquerade`, mở chain forward, bật `hop0` |
| Cổng không vào được | `ss -tln` **bên trong** container | Nghe ở `0.0.0.0`, ánh xạ đúng cổng |
| Mất dữ liệu | Dữ liệu nằm trong lớp ghi | Chép ra, rồi gắn thư mục của máy vào |
| Dừng chậm | Ai là PID 1 | `exec` trong script khởi động |

Với Docker, cùng những bước đó là:

```bash
docker inspect -f '{{.State.OOMKilled}} {{.State.ExitCode}}' kho-anh
docker exec trang ss -tln          # hoặc: nsenter -t PID -n ss -tln khi image không có ss
docker cp so-tay:/data/so.txt .
docker run -v /srv/so-tay:/data …
```

## Chỗ hay sai

- **Dựng lại container trước khi chép dữ liệu ra.** Lớp ghi bị xoá theo container cũ.
- **Kiểm cổng từ trên máy rồi kết luận ứng dụng tốt.** Phải nhìn địa chỉ nó nghe từ bên trong.
- **Sửa bên trong container đang chạy.** Lần dựng lại sau là mất. Sửa trong image hoặc trong cấu hình.
- **Thêm `kill -9` cho nhanh dừng.** Ứng dụng không kịp ghi, dữ liệu có thể hỏng.
