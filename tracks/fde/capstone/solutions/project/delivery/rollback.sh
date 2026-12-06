#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
say() { echo "rollback: $*"; }
die() { echo "rollback: LỖI: $*" >&2; exit 1; }

[ -n "${SSH:-}" ] || die "đặt SSH=<lệnh ssh tới jump host>"
sh "$root/delivery/check_args.sh" K8S_NAMESPACE K8S_RELEASE REMOTE_BUNDLE ROLLBACK_TO || exit 2
printf '%s' "${REGISTRY:-}" | grep -Eqx '[A-Za-z0-9.-]+(:[0-9]{1,5})?' || die "REGISTRY phải có dạng host[:cổng]"
$SSH bash -s -- "${K8S_NAMESPACE:-quillo}" "${K8S_RELEASE:-quillo}" "$REGISTRY" "${REMOTE_BUNDLE:-bundle}" "${ROLLBACK_TO:-}" \
    < "$root/delivery/k3s/rollback.sh" || die "rollback trên cluster lỗi (xem output phía trên)"
sh "$root/acceptance/run.sh" || die "đã rollback nhưng acceptance FAIL; gọi IT, đừng chạy lại mù quáng"
say "xong, acceptance PASS"
