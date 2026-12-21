---
cause: disk-full
evidence:
  - "no space left on device"
  - "/home/fde/.local/share/it-logship"
customer_commands: []
fix: >-
  IT dừng agent it-logship, chuyển hoặc xoá spool của nó trong ~/.local/share/it-logship (khoảng 16 GB, là log chưa
  gửi được tới SIEM, không phải dữ liệu của quillo), rồi FDE chạy systemctl --user restart quillo.service; kiểm df -h /
  còn trên 20% trống, podman ps đủ 5 container healthy, /healthz 200.
prevention: >-
  Spool của it-logship chuyển sang /var/spool (filesystem riêng hoặc có hạn mức) và có giới hạn kích thước khi SIEM mất
  kết nối; IT đặt cảnh báo khi / trên 80%; không chạy agent của IT dưới tài khoản dịch vụ fde của quillo; runbook bàn
  giao ghi lệnh df và du để IT tự nhận ra ca này.
---

# Báo cáo sự cố: quillo không lên lại sau bảo trì cuối tuần

## Tóm tắt

Sau khi IT khởi động lại dịch vụ, `quillo.service` dừng các container rồi không dựng lại được: Podman không tạo được
thư mục của container vì `/` đã hết chỗ (`no space left on device`). Thứ chiếm đĩa là spool của agent chuyển log
`it-logship` của IT, chạy dưới cùng tài khoản `fde`, không phải dữ liệu hay log của quillo.

## Bằng chứng (từ support bundle)

- `system/df.txt`: `/dev/vda1` 20 GB, dùng 100%, còn vài trăm KB.
- `system/home-usage.txt`: khoảng 16 GB nằm ở `/home/fde/.local/share/it-logship`.
- `podman/journal-user.txt`, `podman/units.txt`: lỗi `mkdir .../storage/...: no space left on device` lúc compose dựng
  container; `quillo.service` failed sau khoảng 2 giây.
- Journal của `it-logship` cho thấy agent đang dồn spool chờ lần gửi kế tiếp.

## Nguyên nhân

Agent `it-logship` mất kết nối tới SIEM nên giữ log lại trong home của `fde` cho tới khi đầy `/`. Database, backup và
storage của Podman cũng nằm trên `/`, nên quillo không khởi động lại được. Đây là `disk-full`, do môi trường của khách.

## Khắc phục và kiểm lại

Xem `fix`. Kiểm lại: `df -h /`, `podman ps -a`, `curl --noproxy '*' http://127.0.0.1:18080/healthz` trả 200.

## Phòng ngừa

Xem `prevention`.
