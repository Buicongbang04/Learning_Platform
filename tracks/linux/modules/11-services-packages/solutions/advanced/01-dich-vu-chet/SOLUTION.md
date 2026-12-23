# Lời giải: Dịch vụ không chịu lên

Quy trình giống nhau cho mọi dịch vụ:

```bash
systemctl status cua-hang        # trạng thái, mã thoát, vài dòng log
journalctl -u cua-hang -n 30     # nó nói gì trước khi chết
systemctl cat cua-hang           # nó được khai báo thế nào
```

| Dấu hiệu | Nguyên nhân | Sửa |
| --- | --- | --- |
| `status=203/EXEC` | Đường dẫn sai, hoặc tệp không có quyền chạy | Sửa `ExecStart`, `chmod +x` |
| `status=217/USER` | Không có user trong `User=` | Sửa tên |
| `status=200/CHDIR` | Không có thư mục trong `WorkingDirectory=` | Tạo thư mục hoặc sửa đường dẫn |
| `Permission denied` trong log | User của dịch vụ thiếu quyền với tệp dữ liệu | `chown`, `chgrp`, hoặc `StateDirectory=` |
| `Dependency failed` | Đơn vị trong `Requires=` hỏng | Sửa đơn vị đó trước |
| `Address already in use` | Cổng đã có người giữ | `ss -ltnp`, rồi `disable --now` bản cũ |
| `Start request repeated too quickly` | Chết quá nhiều lần | Sửa nguyên nhân, rồi `reset-failed` |

Cách khác cũng đạt: dùng drop-in thay cho sửa tệp unit; `StateDirectory=` để systemd tự tạo thư mục dữ liệu; xoá hẳn tệp unit của dịch vụ cũ rồi `daemon-reload`.

## Chỗ hay sai

- **Cho chạy bằng root cho xong.** Lỗi quyền biến mất, và mọi lỗ hổng của chương trình thành lỗ hổng của cả máy.
- **`chmod 777` thư mục dữ liệu và tệp khoá.** Mật khẩu thành công khai.
- **Khởi động lại nhiều lần mong nó tự khỏi.** Bạn chỉ chạm ngưỡng nhanh hơn. Đọc log trước.
- **Dừng bản cũ mà không `disable`.** Lỗi quay lại sau lần khởi động máy kế tiếp, lúc không ai nhớ chuyện hôm nay.
