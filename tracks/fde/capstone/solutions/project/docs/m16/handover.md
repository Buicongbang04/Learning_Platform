---
site: insurer
version: 1.0.0
runtime: podman
port: 18080
open_risks:
  - risk: Script tuân thủ hay agent của IT chạy dưới tài khoản fde có thể lại đổi quyền ~/quillo hoặc làm đầy /.
    owner: Trưởng nhóm hạ tầng của IT công ty bảo hiểm
    mitigation: Loại ~/quillo khỏi chmod -R của script CIS; spool it-logship chuyển sang /var/spool có hạn mức; cảnh báo khi / trên 80%.
  - risk: Backup nằm cùng đĩa với database; mất đĩa là mất cả hai.
    owner: Bộ phận sao lưu của IT
    mitigation: Chép ~/quillo/backups sang kho sao lưu của IT mỗi đêm, giữ 14 bản, thử restore mỗi quý.
contacts:
  - {role: IT công ty bảo hiểm, name: Trưởng nhóm hạ tầng (ticket nhóm Infra)}
  - {role: Chủ sở hữu nghiệp vụ, name: Trưởng phòng tái bảo hiểm}
  - {role: Vendor, name: FDE quillo (kênh hỗ trợ của team product)}
next_steps:
  - "2026-12-30, IT: thêm ngoại lệ ~/quillo vào script CIS và hạn mức cho spool it-logship, gửi lại cho FDE xác nhận."
  - "2027-01-06, IT và FDE: chạy thử runbook restore cùng nhau trên bản backup của đêm trước."
  - "2027-01-15, FDE: đánh giá nâng lên quillo 1.1.0 sau khi khách nghiệm thu 1.0.0."
---

# Bàn giao quillo cho công ty bảo hiểm

**Đang chạy:** quillo 1.0.0 trên VM Debian 12 của IT (2 vCPU, 5 GB RAM), Podman rootless dưới tài khoản dịch vụ `fde`,
không sudo. Unit `systemctl --user` tên `quillo.service` (linger bật) tự dựng lại 5 container khi máy khởi động. Cài từ
bundle offline trong khoảng 60 giây; cài lại giữ nguyên database. Đã nạp 4 hợp đồng mẫu của phòng tái bảo hiểm.

**Điểm khác thường của máy và cách xử lý:**
- Không sudo: mọi thứ nằm trong `~/quillo`, image nạp bằng `podman load`, không cần IT chạy lệnh nào.
- `podman.socket` của user chưa bật: installer tự bật bằng quyền của `fde`.
- Proxy có TLS inspection, CA chưa trust: quillo không cần ra internet; lệnh gọi quillo tại chỗ dùng `--noproxy '*'`.
- `/tmp` noexec: không chạy binary nào từ `/tmp`; compose nằm ở `~/quillo/bin`.

**Sự cố sau bảo trì cuối tuần (ticket #882):** quillo không lên lại sau khi IT khởi động lại dịch vụ. Nguyên nhân gốc
nằm ở môi trường của khách, không ở quillo. Ca thứ nhất: spool của agent `it-logship` làm đầy ổ `/`, Podman báo
`no space left on device`. Ca thứ hai: script CIS chạy `chmod -R o-rwx` trên home, container không đọc được tệp model
(`Permission denied`). IT cần loại `~/quillo` khỏi script tuân thủ và đặt hạn mức cho spool của `it-logship`. Chi tiết
trong `reports/incident-m16-*.md`.

**Backup và restore:** `docs/m16/runbook.md`. Backup chạy hằng đêm từ cron của `fde` (dưới 10 giây, không gián đoạn).
Restore ghi đè database bằng bản mới nhất, dừng api và worker khoảng 30 giây; chỉ chạy khi trưởng phòng tái bảo hiểm
đồng ý. Người chạy: trực ca của IT, FDE hỗ trợ qua ticket.

**Rủi ro còn mở:** script và agent của IT dùng chung tài khoản `fde` với quillo (theo dõi: trưởng nhóm hạ tầng, hạn
30/12); backup nằm cùng đĩa với database (theo dõi: bộ phận sao lưu, hạn 06/01).

**Bước tiếp theo:** 30/12 IT gửi script CIS đã có ngoại lệ; 06/01 IT và FDE chạy thử restore cùng nhau; 15/01 FDE đánh
giá lên bản 1.1.0.
