#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
[ -n "${SSH:-}" ] || { echo "acceptance: đặt SSH=<lệnh ssh tới jump host>" >&2; exit 2; }
[ -n "${SECRETS_DIR:-}" ] || { echo "acceptance: đặt SECRETS_DIR=<thư mục ngoài repo có acceptance-users.json>" >&2; exit 2; }
exec "${PYTHON:-python3}" "$root/tools/remote.py" --ssh "$SSH" --input "$root/acceptance/acceptance.json" \
    --set namespace="${K8S_NAMESPACE:-quillo}" --set release="${K8S_RELEASE:-quillo}" \
    --secret acceptance-users.json="$SECRETS_DIR/acceptance-users.json" \
    "$root/tools/quillo_job.py" "$root/acceptance/acceptance.py"
