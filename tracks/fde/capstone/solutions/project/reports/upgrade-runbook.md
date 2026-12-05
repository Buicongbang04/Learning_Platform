# Runbook: nâng cấp quillo trên cluster production (1.0.0 → 1.1.0)

Cửa sổ bảo trì: tối thứ Bảy, api được gián đoạn vài phút, không được mất dữ liệu. Người chạy: FDE từ laptop, IT trực.

## Trước cửa sổ

1. Nhận `quillo-1.1.0.tar` và sha256 qua ticket; ghi sha vào `delivery/release.lock` (`QUILLO_SHA256_1_1_0`).
2. `make bundle SITE=lawfirm-prod VERSION=1.1.0 QUILLO_RELEASE_DIR=...`, đọc sha256 của `SHA256SUMS` cho IT, chép bundle
   sang jump host (`~/bundle`).
3. Xin IT hai tài khoản nghiệm thu (nhóm `legal`, `finance`), ghi `acceptance-users.json` (0600) vào thư mục secret ngoài
   repo.
4. `make acceptance` trên bản đang chạy: phải PASS (nếu không, sửa trước, đừng nâng cấp lên một hệ thống đã hỏng).

## Trong cửa sổ

```bash
make upgrade SITE=lawfirm-prod SSH="ssh fde@jump" VERSION=1.1.0 SECRETS_DIR=~/.config/quillo-lawfirm
```

| Bước | Thay đổi | Hỏng thì |
| --- | --- | --- |
| backup (`ops/backup.sh --kubectl` của bản đang chạy → `~/quillo/backups/quillo-<UTC>.dump` + `.sha256`) | không | dừng, chưa đổi gì |
| installer của bundle mới: giải nén, đẩy image 1.1.0, NetworkPolicy, ConfigMap extension | registry, ConfigMap | dừng; tự rollback |
| quota không đủ cho pod api thứ hai ⇒ api thay pod tại chỗ (`maxSurge: 0`) | strategy của Deployment api | (không hỏng; api gián đoạn ~20 s) |
| `helm upgrade --wait`; migration `0002` chạy khi api 1.1.0 khởi động | release, schema 2 | tự rollback |
| acceptance (health, p95, trích dẫn, ACL) | không | tự rollback |

## Rollback

`make rollback ...`: `helm rollback` về revision trước có bản khác, đưa CronJob connector về image cũ, đếm tài liệu/chunk
trước/sau (khác thì dừng), acceptance. **Không** restore backup: schema 2 chỉ thêm cột `tags` có `DEFAULT`, bản 1.0.0 chạy
được trên nó; restore sẽ xoá hợp đồng nạp sau nâng cấp.

## Điểm không quay lại

Với 1.0.0 → 1.1.0: không có. Bản nào có migration xoá hay đổi kiểu cột thì đường lui duy nhất là restore backup (mất dữ
liệu ghi sau backup): runbook của bản đó phải ghi mốc này và CAB duyệt riêng.

## Đã gặp khi chạy trên production (theo thứ tự)

1. `helm upgrade --wait` hết giờ: ReplicaSet mới của api `FailedCreate ... exceeded quota: quillo-quota ...
   limits.memory`. Agent backup của IT dùng chung quota; rolling update cần thêm một pod api. Không xin nới quota, không
   đụng agent: installer kiểm chỗ trống và thay pod api tại chỗ.
2. Sau `helm --wait` với `maxUnavailable: 1`, acceptance chạy khi api chưa Ready (helm coi 0/1 là đủ): thêm `kubectl
   rollout status` sau helm.
3. Registry nội bộ không còn image 1.0.0 lúc rollback (IT dọn): rollback đẩy lại từ `~/quillo/releases/1.0.0`.
4. CronJob connector vẫn chạy image 1.1.0 sau `helm rollback` (nó nằm ngoài Helm): rollback đặt lại image.
