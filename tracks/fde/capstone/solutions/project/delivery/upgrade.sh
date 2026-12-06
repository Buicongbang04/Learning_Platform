#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
ns=${K8S_NAMESPACE:-quillo}
name=${K8S_RELEASE:-quillo}
bundle=${REMOTE_BUNDLE:-bundle}
say() { echo "upgrade: $*"; }
die() { echo "upgrade: LỖI: $*" >&2; exit 1; }
remote() { $SSH "$1"; }

[ -n "${SSH:-}" ] || die "đặt SSH=<lệnh ssh tới jump host>"
sh "$root/delivery/check_args.sh" K8S_NAMESPACE K8S_RELEASE REMOTE_BUNDLE ROLLBACK_TO || exit 2
printf '%s' "${VERSION:-}" | grep -Eqx '[0-9]+\.[0-9]+\.[0-9]+' || die "đặt VERSION=<bản đích>, vd. VERSION=1.1.0"
printf '%s' "${REGISTRY:-}" | grep -Eqx '[A-Za-z0-9.-]+(:[0-9]{1,5})?' || die "REGISTRY phải có dạng host[:cổng]"
[ -f "${SECRETS_DIR:-}/acceptance-users.json" ] || die "SECRETS_DIR phải có acceptance-users.json (tài khoản nghiệm thu IT cấp)"
remote "test -f $bundle/quillo-$VERSION.tar && test -f $bundle/install.sh" \
    || die "chưa có bundle bản $VERSION ở $bundle trên jump host (make bundle VERSION=$VERSION, chép sang)"

current=$(remote "helm -n $ns history $name -o json --max 50" | "${PYTHON:-python3}" -c '
import json, sys
deployed = [r for r in json.load(sys.stdin) if r["status"] == "deployed"]
print(deployed[-1]["app_version"] if deployed else "")') || die "không đọc được helm history của $name"
[ -n "$current" ] || die "release $name không có bản nào đang deployed; sửa tay trước khi nâng cấp"
say "bản đang chạy $current, bản đích $VERSION"

if [ "$current" != "$VERSION" ]; then
    say "1/4 backup database bằng ops/backup.sh của bản $current (trước khi đổi bất cứ thứ gì)"
    dump=$(remote "sh ~/quillo/releases/$current/ops/backup.sh --kubectl -n $ns ~/quillo/backups") \
        || die "backup lỗi; chưa đổi gì trên cluster"
    say "   $dump (giữ trên jump host; chỉ dùng khi migration làm hỏng dữ liệu, rollback thường không restore)"
else
    say "1/4 đã ở $VERSION: không backup lại (bản dump sau migration không phải bản trước nâng cấp)"
fi

say "2/4 cài $VERSION bằng installer của bundle (đẩy image, helm upgrade --wait)"
if ! remote "bash $bundle/install.sh --registry $REGISTRY" < /dev/null; then
    say "installer lỗi: rollback về $current"
    ROLLBACK_TO=$current sh "$root/delivery/rollback.sh" || true
    die "nâng cấp lên $VERSION thất bại ở bước cài; đã thử rollback (xem output phía trên)"
fi

say "3/4 acceptance test trên $VERSION"
if ! sh "$root/acceptance/run.sh"; then
    say "acceptance FAIL: rollback về $current"
    ROLLBACK_TO=$current sh "$root/delivery/rollback.sh" || true
    die "acceptance FAIL sau khi lên $VERSION; đã thử rollback về $current"
fi
say "4/4 quillo $VERSION đã nghiệm thu"
