# Runbook vận hành quillo ở lawfirm-prod

Dành cho người trực của IT công ty luật và FDE kế nhiệm. Mọi lệnh chạy trên **jump host** của `lawfirm-prod`, bằng user
`fde` (kubeconfig chỉ có quyền trong namespace của quillo, không sudo). Không thủ tục nào cần quyền cluster-admin hay
sửa workload của IT (`it-backup-agent`, `quillo-quota`, `default-deny`).

Mỗi khối ` ```sh runbook:<thủ tục> ` là một bước chạy được nguyên văn: mở một phiên SSH mới tới jump host, đặt hai biến
dưới đây, rồi chạy `sh -eu` với nội dung khối. Khối nào thoát khác 0 thì dừng, đọc mục "Khi một bước lỗi", đừng chạy
khối sau.

| Biến | Giá trị ở lawfirm-prod | Ý nghĩa |
| --- | --- | --- |
| `NS` | `quillo` | Namespace của quillo |
| `SECRETS_DIR` | thư mục tạm 0700 IT tạo cho mỗi lần xoay secret | IT đặt secret mới ở đây (tệp 0600), xoá thư mục sau khi xong |

Ví dụ chạy một khối đã lưu vào `khoi.sh`:

```bash
ssh fde@jump-host "NS=quillo SECRETS_DIR=/dev/shm/it-drop sh -eu -s" < khoi.sh
```

## Backup database

Dùng trước mọi thay đổi có rủi ro dữ liệu (nâng cấp, restore, sửa tay database), và hằng đêm. Mất khoảng 5–10 giây,
không gián đoạn người dùng. Bản backup là `~/quillo/backups/quillo-<giờ UTC>.dump` kèm `.dump.sha256`, mode 0600: nó
chứa toàn văn hợp đồng của khách, không chép ra khỏi jump host.

```sh runbook:backup
ver=$(helm -n "$NS" list --filter '^quillo$' -o json | python3 -c 'import json, sys; print(json.load(sys.stdin)[0]["app_version"])')
sh "$HOME/quillo/releases/$ver/ops/backup.sh" --kubectl -n "$NS" "$HOME/quillo/backups"
ls -l "$HOME/quillo/backups" | tail -n 4
```

## Restore từ bản backup mới nhất

Dùng khi dữ liệu trong quillo bị xoá hay hỏng (tài liệu mất, migration lỗi). Restore **ghi đè toàn bộ** database bằng
bản backup mới nhất: mọi hợp đồng nạp sau giờ của bản đó sẽ mất và connector nạp lại ở lần chạy sau. Người dùng không
dùng được quillo khoảng 1 phút (api và worker dừng trong lúc restore). Báo phòng pháp chế trước khi chạy.

```sh runbook:restore
ver=$(helm -n "$NS" list --filter '^quillo$' -o json | python3 -c 'import json, sys; print(json.load(sys.stdin)[0]["app_version"])')
dump=$(ls -1 "$HOME"/quillo/backups/quillo-*.dump | sort | tail -n 1)
echo "restore từ $dump"
api=$(kubectl -n "$NS" get deployment quillo-api -o jsonpath='{.spec.replicas}')
worker=$(kubectl -n "$NS" get deployment quillo-worker -o jsonpath='{.spec.replicas}')
kubectl -n "$NS" scale deployment quillo-api quillo-worker --replicas=0
n=0
while kubectl -n "$NS" get pods -l 'app.kubernetes.io/component in (api,worker)' -o name | grep -q .; do
    n=$((n + 1))
    [ "$n" -le 60 ] || { echo "api/worker chưa dừng sau 120 s" >&2; exit 1; }
    sleep 2
done
sh "$HOME/quillo/releases/$ver/ops/restore.sh" --force --kubectl -n "$NS" "$dump"
kubectl -n "$NS" scale deployment quillo-worker --replicas="$worker"
kubectl -n "$NS" scale deployment quillo-api --replicas="$api"
kubectl -n "$NS" rollout status deployment/quillo-api --timeout=150s
kubectl -n "$NS" rollout status deployment/quillo-worker --timeout=150s
kubectl -n "$NS" exec deploy/quillo-api -c api -- python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=10).status)"
```

## Xoay client secret OIDC

Dùng khi IT xoay client secret của client `quillo` trong Keycloak (định kỳ hoặc khi lộ). Từ lúc IT đổi tới khi khối này
chạy xong, luật sư **không đăng nhập UI được** (Keycloak từ chối secret cũ); token API đang có vẫn dùng được. IT đặt
secret mới vào `$SECRETS_DIR/oidc-client-secret` (0600), FDE chạy khối, IT xoá thư mục. Khối không in secret: nó chỉ
đi từ tệp vào Secret `quillo-oidc` qua pipe. quillo đọc secret lúc khởi động nên pod api phải khởi động lại; quota của
namespace không đủ cho pod api thứ hai nên pod được thay tại chỗ, gián đoạn khoảng 30 giây.

```sh runbook:rotate-oidc-secret
f="$SECRETS_DIR/oidc-client-secret"
[ -s "$f" ] || { echo "không có $f (IT chưa đặt secret mới)" >&2; exit 1; }
kubectl -n "$NS" create secret generic quillo-oidc --from-file=client-secret="$f" --dry-run=client -o json \
    | kubectl -n "$NS" apply --server-side --field-manager=fde-deploy --force-conflicts -f - > /dev/null
kubectl -n "$NS" patch deployment quillo-api --type=merge \
    -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":0,"maxUnavailable":1}}}}' > /dev/null
kubectl -n "$NS" rollout restart deployment/quillo-api
kubectl -n "$NS" rollout status deployment/quillo-api --timeout=150s
want=$(sha256sum < "$f" | cut -c1-64)
got=$(kubectl -n "$NS" exec deploy/quillo-api -c api -- python -c "import hashlib, os; print(hashlib.sha256(open(os.environ['QUILLO_OIDC_CLIENT_SECRET_FILE'], 'rb').read()).hexdigest())")
[ "$want" = "$got" ] || { echo "pod api chưa đọc secret mới" >&2; exit 1; }
echo "đã xoay client secret OIDC; nhờ một luật sư đăng nhập UI để xác nhận"
```

## Khi một bước lỗi

- `backup.sh` báo thiếu chỗ: dọn bản cũ trong `~/quillo/backups` (giữ ít nhất 3 bản gần nhất) rồi chạy lại.
- Restore dừng ở `restore.sh` (sha256 sai, `pg_restore` lỗi): database giữ nguyên như trước (một transaction). api và
  worker vẫn đang 0 replica: chạy hai lệnh `scale` cuối của khối với số replica cũ (1) để quillo chạy lại, rồi gọi FDE.
- `rollout status` hết giờ: `kubectl -n quillo get pods`, `kubectl -n quillo get events --sort-by=.lastTimestamp | tail`;
  `exceeded quota` nghĩa là có workload mới chiếm quota, gửi IT số liệu đó, đừng tự sửa quota.
- Xoay secret xong mà luật sư vẫn không đăng nhập được: so secret IT đặt trong Keycloak với tệp IT đưa (IT so, FDE
  không cần thấy secret). Token API không bị ảnh hưởng.
