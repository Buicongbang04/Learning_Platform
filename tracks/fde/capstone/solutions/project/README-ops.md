# Vận hành quillo ở công ty luật (bàn giao cho IT)

Tài liệu cho người vận hành sau ngày bàn giao: hệ thống gồm gì, chạy ở đâu, ai làm gì, và gặp chuyện thì mở tài liệu
nào. Thủ tục chạy được từng chữ nằm ở [docs/runbook.md](docs/runbook.md).

## Hệ thống

| Thành phần | Ở đâu | Ghi chú |
| --- | --- | --- |
| quillo 1.0.0 (api, worker, llm, embed, db) | k3s, namespace `quillo`, release Helm `quillo` | Cài bằng `make deploy SITE=lawfirm-prod` từ laptop FDE qua jump host |
| Connector file share | CronJob `quillo-connector` (15 phút một lần) | Đọc share `contracts` trên file server `10.0.2.103` bằng tài khoản `svc-quillo` |
| Đăng nhập | Keycloak của IT, realm `lawfirm`, client `quillo` | Nhóm `legal` thấy `legal/`, `finance` thấy `finance/` |
| Bản backup | `~/quillo/backups` trên jump host | Chứa toàn văn hợp đồng: không chép ra ngoài |
| Bản phát hành | `~/quillo/releases/<bản>` trên jump host | Có `ops/backup.sh`, `ops/restore.sh` của đúng bản đang chạy |

## Ai làm gì

| Việc | Ai | Tài liệu |
| --- | --- | --- |
| Backup hằng đêm, restore khi mất dữ liệu | Người trực IT | `docs/runbook.md` mục backup, restore |
| Xoay client secret OIDC | IT đặt secret mới, FDE hoặc người trực chạy runbook | `docs/runbook.md` mục xoay client secret |
| Xoay mật khẩu `svc-quillo` | IT, rồi `make deploy SECRETS_DIR=…` | `reports/incident-m08-smb-password-rotated.md` |
| Nâng cấp, rollback | FDE (cửa sổ bảo trì) | `reports/upgrade-runbook.md` |
| Sự cố lạ | Người trực thu support bundle (`make support-bundle`) gửi FDE | `reports/incident-m08.md` (mẫu báo cáo) |

## Giới hạn đã biết

- Quota namespace không đủ cho pod api thứ hai: mọi lần khởi động lại api là thay tại chỗ, gián đoạn ~30 giây.
- quillo 1.0.0 không có API xoá tài liệu; tài liệu xoá ở share được connector gỡ ở lần chạy sau.
- Chất lượng trích dẫn đo ở M09 còn thấp (`reports/eval-m09.md`): luật sư phải mở điều khoản gốc trước khi dùng câu trả
  lời.
