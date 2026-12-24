# Lời giải: sudo và quyền quản trị

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đọc tệp root | `sudo cat /etc/kho.key > ~/tra-loi.txt` | `sudo cp` ra thư mục nhà |
| Ghi tệp root | `echo dòng \| sudo tee -a tệp` | `sudo bash -c 'echo dòng >> tệp'` |
| Người khác | `sudo -u ketoan touch /srv/chung/ketoan.txt` | `sudo su -s /bin/bash ketoan -c '...'` |
| Cài cho cả máy | `sudo cp`, rồi `sudo chmod 755` | `sudo install x.sh /usr/local/bin/x` |
| Tệp lạc chủ | `sudo chown -R hoc:hoc du-an` | `find -user root -exec chown ...` |

## Chỗ hay sai

- **`sudo echo ... >> tệp`.** Shell của bạn mở tệp, không phải `echo`. Lỗi `Permission denied` đến từ `bash`, hãy để ý chữ đầu dòng báo lỗi.
- **`tee` quên `-a`.** Tệp cấu hình bị ghi đè còn một dòng.
- **Nới quyền để đọc cho dễ.** `chmod 644` lên khoá bí mật giải quyết việc của bạn và mở khoá cho mọi người.
- **`sudo mv` script từ thư mục nhà.** `mv` giữ nguyên chủ, nên lệnh toàn máy vẫn do bạn sở hữu. `cp` thì tạo tệp mới thuộc về root.
- **`chown du-an/*`.** Mẫu `*` bỏ qua tệp ẩn và không vào thư mục con.
