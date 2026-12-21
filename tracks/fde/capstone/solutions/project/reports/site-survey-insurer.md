---
customer: Công ty bảo hiểm (phòng tái bảo hiểm)
host: VM do IT khách quản (Debian 12)
surveyed: 2026-12-14
product: quillo 1.0.0
survey: survey/site_survey.sh (chạy bằng user fde, không root)
blockers: []
warnings:
  - check: sudo
    detail: >-
      fde không có sudo. Cài rootless dưới Podman của fde (SITE=insurer, QUILLO_RUNTIME=podman), không đụng /etc, không
      cần IT chạy lệnh nào; image nạp tại chỗ bằng podman load vì khách không có registry nội bộ.
  - check: podman-socket
    detail: >-
      Linger đã bật cho fde nhưng podman.socket của user chưa bật; docker-compose cần API socket. Installer tự
      `systemctl --user enable --now podman.socket` (quyền của chính fde), không cần IT.
  - check: tls-inspection
    detail: >-
      Ra internet chỉ qua proxy 10.0.2.100:3128 có TLS inspection; CA của proxy chưa được trust nên mọi HTTPS ra ngoài lỗi
      chứng chỉ (curl mã 60). quillo cài và chạy offline từ bundle nên không cần internet; không xin IT trust CA cho fde.
  - check: proxy
    detail: >-
      http_proxy/https_proxy nằm trong /etc/environment nên có cả trong phiên SSH lẫn user manager systemd. Mọi lệnh
      gọi quillo tại chỗ dùng --noproxy '*'; no_proxy chỉ có localhost,127.0.0.1.
  - check: tmp-noexec
    detail: >-
      /tmp là tmpfs 512 MB noexec. Không chạy binary nào từ /tmp: compose đặt ở ~/quillo/bin, bundle ở ~/bundle; script
      tạm chỉ đọc bằng sh/bash chứ không exec trực tiếp.
  - check: nofile
    detail: >-
      nofile mềm và cứng 2048 cho phiên lẫn service systemd. Đủ cho quillo 1.0.0 với 5 container (đo lúc cài); ghi vào
      rủi ro khi tăng số worker hay số kết nối Postgres.
  - check: disk
    detail: >-
      / còn khoảng 18 GB, cùng filesystem với /home. Installer cần 10 GB trống cộng 3 lần bản release; database và
      backup cùng nằm trên /, nên bất cứ thứ gì của IT ghi vào home của fde cũng ăn vào chỗ của quillo.
asks:
  - Xác nhận cửa sổ bảo trì cuối tuần và báo trước khi chạy script tuân thủ hay dọn dẹp trên tài khoản fde.
  - Đầu mối nhận sha256 của SHA256SUMS qua điện thoại khi giao bundle.
  - Mở cổng 18080 từ mạng phòng tái bảo hiểm tới VM (API bind 0.0.0.0).
---

# Báo cáo khảo sát máy của công ty bảo hiểm

Gửi: IT công ty bảo hiểm. Người khảo sát: FDE triển khai quillo. Ngày: 2026-12-14.

Khảo sát chạy `survey/site_survey.sh` bằng user `fde`, không cần root, không đọc dữ liệu nghiệp vụ, không lưu biến môi
trường hay lịch sử shell. Ngoài 13 khoá của survey, tôi kiểm thêm bằng tay các điểm mà máy Rocky của khách trước không
có: `findmnt /tmp`, `ulimit -n`, `systemctl --user is-active podman.socket`, `loginctl show-user fde -p Linger`, và một
lệnh `curl https://pypi.org` qua proxy (lỗi chứng chỉ, mã 60).

## Tóm tắt

**Cài được, không có blocker.** Debian 12, 2 vCPU, MemTotal 4929 MB, `/` còn khoảng 18 GB, không GPU. quillo chạy
rootless dưới `fde`; máy không cần ra internet vì mọi thứ nằm trong bundle.

## Khác với khách trước

| Điểm | Công ty luật (lawfirm-hardened) | Công ty bảo hiểm |
| --- | --- | --- |
| OS | Rocky 8, SELinux enforcing | Debian 12, không SELinux |
| Image | registry nội bộ HTTP | không registry, `podman load` tại chỗ |
| Mạng ra | không có | proxy có TLS inspection, CA chưa trust |
| `/tmp` | thường | tmpfs `noexec` |
| `nofile` | mặc định | 2048 |
