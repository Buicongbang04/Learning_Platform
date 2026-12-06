#!/bin/bash
set -euo pipefail

bundle=$(cd "$(dirname "$0")" && pwd)
prefix=$HOME/quillo
log=$prefix/install.log
version=?
logged=0
work=""
stage=""
registry_arg=""
secrets_from_stdin=0

say() { echo "deploy: $*"; }
record() {
    mkdir -p "$prefix" 2>/dev/null && printf '%s %s %s\n' "$(date -Is)" "$version" "$*" >> "$log" 2>/dev/null || true
    logged=1
}
die() {
    echo "deploy: LỖI: $*" >&2
    record "failed $*"
    exit 1
}
finish() {
    local rc=$?
    [ -z "$stage" ] || rm -rf "$stage"
    [ -z "$work" ] || rm -rf "$work"
    if [ "$rc" -ne 0 ] && [ "$logged" -eq 0 ]; then
        echo "deploy: LỖI: dừng bất ngờ (mã $rc); xem output phía trên" >&2
        record "failed mã $rc"
    fi
}
trap finish EXIT

while [ $# -gt 0 ]; do
    case $1 in
        --registry) registry_arg=${2:-}; shift 2 ;;
        --secrets-stdin) secrets_from_stdin=1; shift ;;
        *) echo "deploy: tham số lạ: $1 (dùng --registry HOST:PORT, --secrets-stdin)" >&2; exit 2 ;;
    esac
done

[ "$(id -u)" -ne 0 ] || { echo "deploy: chạy bằng user có kubeconfig của namespace (fde), không phải root" >&2; exit 1; }
secret_manifest=""
if [ "$secrets_from_stdin" -eq 1 ]; then
    read_secrets=$(cat <<'PY'
import base64, json, sys, tarfile
values = {}
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    for member in tar:
        if member.isfile() and member.name in ("oidc-client-secret", "smb-password"):
            values[member.name] = tar.extractfile(member).read().rstrip(b"\r\n")
if set(values) != {"oidc-client-secret", "smb-password"} or not all(values.values()):
    sys.exit("stdin phải là tar có oidc-client-secret và smb-password, không rỗng")
def secret(name, key, value):
    return {"apiVersion": "v1", "kind": "Secret", "type": "Opaque",
            "metadata": {"name": name, "labels": {"app.kubernetes.io/instance": "quillo",
                                                  "app.kubernetes.io/managed-by": "fde-deploy"}},
            "data": {key: base64.b64encode(value).decode()}}
json.dump({"apiVersion": "v1", "kind": "List", "items": [
    secret("quillo-oidc", "client-secret", values["oidc-client-secret"]),
    secret("quillo-connector-smb", "password", values["smb-password"])]}, sys.stdout)
PY
)
    secret_manifest=$(python3 -c "$read_secrets") || { echo "deploy: không đọc được secret từ stdin" >&2; exit 1; }
fi
exec < /dev/null
work=$(mktemp -d)
cd "$bundle"

say "1/9 kiểm toàn vẹn bundle (SHA256SUMS)"
[ -f SHA256SUMS ] || die "thiếu $bundle/SHA256SUMS"
if ! sha256sum --strict -c SHA256SUMS > "$work/sums.log" 2>&1; then
    bad=$(sed -n 's/: FAILED.*$//p' "$work/sums.log" | tr '\n' ' ')
    die "tệp không khớp SHA256SUMS: ${bad:-xem $work/sums.log}; chép lại bundle từ bản gốc, đừng cài"
fi
listed=$(awk '{sub(/^\*/, "", $2); print $2}' SHA256SUMS)
release_tar=$(printf '%s\n' "$listed" | grep -E '^quillo-[0-9]+\.[0-9]+\.[0-9]+\.tar$' || true)
[ "$(printf '%s\n' "$release_tar" | grep -c .)" -eq 1 ] || die "SHA256SUMS phải liệt kê đúng một quillo-X.Y.Z.tar"
for need in site.conf REQUIREMENTS.yaml install.sh tools/push_images.py deploy/values-lawfirm.yaml \
        deploy/networkpolicy.yaml deploy/values-sso.yaml deploy/networkpolicy-integration.yaml deploy/connector.yaml \
        connector/sync_share.py connector/smbprotocol-1.17.0-py3-none-any.whl connector/pyspnego-0.12.4-py3-none-any.whl; do
    printf '%s\n' "$listed" | grep -qx "$need" || die "SHA256SUMS không liệt kê $need"
done
version=${release_tar#quillo-}
version=${version%.tar}

conf_value() {
    local value
    value=$(sed -n "s/^$1=//p" site.conf | tail -n 1)
    [[ $value =~ ^($2)$ ]] || return 1
    printf '%s' "$value"
}
registry=$(conf_value QUILLO_REGISTRY '[A-Za-z0-9.-]+(:[0-9]{1,5})?') || die "site.conf: QUILLO_REGISTRY không hợp lệ"
ns=$(conf_value QUILLO_NAMESPACE '[a-z0-9]([-a-z0-9]*[a-z0-9])?') || die "site.conf: QUILLO_NAMESPACE không hợp lệ"
name=$(conf_value QUILLO_RELEASE '[a-z0-9]([-a-z0-9]*[a-z0-9])?') || die "site.conf: QUILLO_RELEASE không hợp lệ"
if [ -n "$registry_arg" ]; then
    [[ $registry_arg =~ ^[A-Za-z0-9.-]+(:[0-9]{1,5})?$ ]] || die "--registry không hợp lệ: $registry_arg"
    registry=$registry_arg
fi
k() { kubectl -n "$ns" "$@"; }

say "2/9 preflight: công cụ, quyền trong namespace $ns, registry, đĩa"
for tool in kubectl helm python3 curl tar sha256sum; do
    command -v "$tool" >/dev/null || die "thiếu lệnh $tool"
done
k get --raw=/readyz >/dev/null 2>&1 || die "kubectl không nói chuyện được với API server (kubeconfig của $(id -un)?)"
missing=""
for res in deployments.apps statefulsets.apps services secrets configmaps persistentvolumeclaims \
        networkpolicies.networking.k8s.io cronjobs.batch jobs.batch; do
    [ "$(k auth can-i create "$res" 2>/dev/null)" = yes ] || missing="$missing $res"
done
[ -z "$missing" ] || die "kubeconfig không được create trong namespace $ns:$missing; gửi IT yêu cầu quyền (xem README)"
curl -q -fsS --noproxy '*' -m 10 -o /dev/null "http://$registry/v2/" || die "không tới được registry nội bộ http://$registry"
release=$prefix/releases/$version
need_mb=1024
[ -d "$release" ] || need_mb=$(( need_mb + $(stat -c %s "$release_tar") / 1048576 * 2 ))
mkdir -p "$prefix"
free_mb=$(df -Pm "$prefix" | awk 'NR==2 {print $4}')
[ "$free_mb" -ge "$need_mb" ] || die "cần ~${need_mb} MB trống ở $prefix, còn ${free_mb} MB"

say "3/9 kiểm manifest.json bên trong $release_tar (đọc luồng, chưa ghi gì ra đĩa)"
python3 - "$release_tar" "$version" > /dev/null 2> "$work/stream.log" <<'PY' \
    || die "$release_tar không khớp manifest.json bên trong: $(tail -n 1 "$work/stream.log")"
import hashlib, json, sys, tarfile
path, version = sys.argv[1], sys.argv[2]
root = "quillo-%s/" % version
digests, manifest = {}, None
try:
    with tarfile.open(path, "r:") as tar:
        for member in tar:
            name = member.name
            if name.startswith("/") or ".." in name.split("/") or not (name + "/").startswith(root):
                sys.exit("đường dẫn lạ trong bundle: " + name)
            if member.isdir():
                continue
            if not member.isfile():
                sys.exit("phần tử không phải tệp thường: " + name)
            rel = name[len(root):]
            handle = tar.extractfile(member)
            if rel == "manifest.json":
                manifest = json.loads(handle.read().decode("utf-8"))
                continue
            digest = hashlib.sha256()
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
            digests[rel] = digest.hexdigest()
except (tarfile.TarError, OSError, ValueError) as error:
    sys.exit("không đọc được %s: %s" % (path, error))
if manifest is None or manifest.get("version") != version:
    sys.exit("thiếu manifest.json hoặc version khác " + version)
expected = manifest["files"]
problems = ["thiếu " + p for p in sorted(set(expected) - set(digests))]
problems += ["thừa " + p for p in sorted(set(digests) - set(expected))]
problems += ["sha256 sai " + p for p in sorted(set(expected) & set(digests)) if digests[p] != expected[p]]
if problems:
    sys.exit("manifest: " + "; ".join(problems))
PY
verify_tree() {
    (cd "$1" && python3 - <<'PY'
import hashlib, json, os, sys
expected = json.load(open("manifest.json"))["files"]
found = set()
for root, dirs, files in os.walk("."):
    for name in files:
        rel = os.path.relpath(os.path.join(root, name), ".")
        if rel != "manifest.json":
            found.add(rel)
problems = ["thiếu " + p for p in sorted(set(expected) - found)]
problems += ["thừa " + p for p in sorted(found - set(expected))]
for rel in sorted(set(expected) & found):
    digest = hashlib.sha256()
    with open(rel, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected[rel]:
        problems.append("sha256 sai " + rel)
if problems:
    sys.exit("manifest: " + "; ".join(problems))
PY
    )
}

say "4/9 giải nén bản $version vào $prefix/releases"
if [ -d "$release" ]; then
    verify_tree "$release" 2> "$work/tree.log" \
        || die "$release đã có nhưng không còn khớp manifest.json ($(tail -n 1 "$work/tree.log")); kiểm tay trước khi cài lại"
else
    mkdir -p "$prefix/releases"
    stage=$prefix/releases/.$version.partial
    rm -rf "$stage"
    mkdir -p "$stage"
    tar -xf "$release_tar" -C "$stage" --strip-components=1 --no-same-owner || die "giải nén $release_tar lỗi"
    verify_tree "$stage" 2> "$work/tree.log" || die "bản giải nén không khớp manifest.json: $(tail -n 1 "$work/tree.log")"
    mv -T "$stage" "$release"
    stage=""
fi
chart=$release/chart/quillo-$version.tgz
[ -f "$chart" ] || die "bản $version không có chart/quillo-$version.tgz"

say "5/9 dựng quillo-models:$version và đẩy image lên $registry (từ máy này, không cần Docker)"
python3 "$release/ops/models_image.py" "$release" "$work/quillo-models.tar" > "$work/models.log" 2>&1 \
    || die "dựng image quillo-models lỗi: $(tail -n 1 "$work/models.log")"
python3 tools/push_images.py "$registry" "$release"/images/*.tar "$work/quillo-models.tar" > "$work/push.log" 2>&1 \
    || die "đẩy image lên $registry lỗi: $(tail -n 1 "$work/push.log")"
sed 's/^/deploy:   /' "$work/push.log"
rm -f "$work/quillo-models.tar"
mkdir -p "$prefix/tools" && cp tools/push_images.py "$prefix/tools/push_images.py" \
    || die "không giữ được tools/push_images.py ở $prefix/tools (rollback cần nó)"

secret_digest() { { k get secret "$1" -o jsonpath='{.data}' 2>/dev/null || true; } | sha256sum | cut -d' ' -f1; }
configmap_digest() { { k get configmap "$1" -o jsonpath='{.data}{.binaryData}' 2>/dev/null || true; } | sha256sum | cut -d' ' -f1; }
make_room() {
    local spec quotas verdict
    spec=$(k get deployment "$name-api" -o json 2>/dev/null) || return 0
    quotas=$(k get resourcequota -o json) || die "không đọc được ResourceQuota của $ns"
    verdict=$(python3 -c '
import json, sys
units = {"Ki": 2**10, "Mi": 2**20, "Gi": 2**30, "Ti": 2**40, "k": 1e3, "M": 1e6, "G": 1e9, "m": 1e-3}
def qty(text):
    text = str(text)
    for suffix in sorted(units, key=len, reverse=True):
        if text.endswith(suffix):
            return float(text[: -len(suffix)]) * units[suffix]
    return float(text)
spec = json.loads(sys.argv[1])["spec"]["template"]["spec"]
need = {}
for c in spec["containers"]:
    for kind in ("requests", "limits"):
        for res, value in ((c.get("resources") or {}).get(kind) or {}).items():
            need[kind + "." + res] = need.get(kind + "." + res, 0) + qty(value)
short = []
for quota in json.loads(sys.argv[2])["items"]:
    hard, used = quota["status"].get("hard", {}), quota["status"].get("used", {})
    for res, amount in need.items():
        if res in hard and qty(hard[res]) - qty(used.get(res, 0)) < amount:
            short.append("%s %s: còn %g, pod api mới cần %g" % (quota["metadata"]["name"], res,
                                                                qty(hard[res]) - qty(used.get(res, 0)), amount))
print("; ".join(short))
' "$spec" "$quotas") || die "không tính được chỗ trống trong quota"
    if [ -n "$verdict" ]; then
        say "   quota không đủ cho pod api thứ hai lúc rolling update ($verdict)"
        say "   → thay pod api tại chỗ (maxSurge 0): api gián đoạn vài chục giây trong cửa sổ bảo trì, không xin nới quota"
        k patch deployment "$name-api" --type=merge \
            -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":0,"maxUnavailable":1}}}}' \
            > /dev/null || die "không đổi được chiến lược rollout của $name-api"
    fi
}
oidc_before=$(secret_digest quillo-oidc)
ext_before=$(configmap_digest quillo-extensions)
if [ "$secrets_from_stdin" -eq 1 ]; then
    say "6/9 tạo Secret quillo-oidc, quillo-connector-smb từ tệp của FDE (qua stdin, không ghi ra đĩa máy này)"
    printf '%s' "$secret_manifest" | k apply --server-side --field-manager=fde-deploy --force-conflicts -f - > /dev/null \
        || die "không tạo được Secret trong $ns"
    secret_manifest=""
else
    say "6/9 không nhận secret mới (SECRETS_DIR rỗng): giữ Secret đang có trong $ns"
fi
integration=0
if k get secret quillo-oidc >/dev/null 2>&1 && k get secret quillo-connector-smb >/dev/null 2>&1; then
    integration=1
fi
oidc_after=$(secret_digest quillo-oidc)

say "7/9 NetworkPolicy của quillo (default-deny của IT giữ nguyên)"
k apply -f deploy/networkpolicy.yaml > /dev/null || die "không áp được deploy/networkpolicy.yaml"
if [ "$integration" -eq 1 ]; then
    k apply -f deploy/networkpolicy-integration.yaml > /dev/null || die "không áp được deploy/networkpolicy-integration.yaml"
fi

values=(-f deploy/values-lawfirm.yaml)
[ "$integration" -eq 0 ] || values+=(-f deploy/values-sso.yaml)
if [ -d extensions ]; then
    say "   extension của khách ($(ls extensions | tr '\n' ' ')) → ConfigMap quillo-extensions (server-side apply)"
    python3 tools/ext_configmap.py manifest extensions deploy/values-extension.yaml > "$work/extensions.json" \
        || die "đóng gói extension lỗi"
    k apply --server-side --field-manager=fde-deploy --force-conflicts -f "$work/extensions.json" > /dev/null \
        || die "không áp được ConfigMap quillo-extensions"
    values+=(-f deploy/values-extension.yaml)
fi
ext_after=$(configmap_digest quillo-extensions)

sso=tắt
[ "$integration" -eq 0 ] || sso=bật
say "8/9 helm upgrade --install $name (namespace $ns, SSO + ACL $sso)"
make_room
generation_before=$(k get deployment "$name-api" -o jsonpath='{.metadata.generation}' 2>/dev/null || true)
if ! helm upgrade --install "$name" "$chart" -n "$ns" "${values[@]}" --set "image.registry=$registry" \
        --wait --timeout 150s > "$work/helm.log" 2>&1; then
    cat "$work/helm.log" >&2
    k get pods -o wide >&2 || true
    k get events --sort-by=.lastTimestamp 2>/dev/null | tail -n 15 >&2 || true
    die "helm upgrade --install không xong (pod chưa sẵn sàng); xem pod và event ở trên"
fi
generation_after=$(k get deployment "$name-api" -o jsonpath='{.metadata.generation}')
if [ -n "$generation_before" ] && [ "$generation_before" = "$generation_after" ] \
        && { [ "$oidc_before" != "$oidc_after" ] || [ "$ext_before" != "$ext_after" ]; }; then
    say "   client secret OIDC hay mã extension đổi mà pod api không đổi: khởi động lại api để đọc bản mới"
    k rollout restart "deployment/$name-api" > /dev/null || die "không khởi động lại được api"
fi
k rollout status "deployment/$name-api" --timeout=150s > /dev/null || {
    k get pods -o wide >&2 || true
    k logs "deployment/$name-api" --tail=20 >&2 || true
    die "api không sẵn sàng sau helm upgrade (xem log ở trên)"
}

if [ "$integration" -eq 1 ]; then
    say "9/9 connector file share (ConfigMap mã + wheel, PVC trạng thái, CronJob)"
    k create configmap quillo-connector --from-file=connector --dry-run=client -o yaml \
        | k apply --server-side --field-manager=fde-deploy --force-conflicts -f - > /dev/null \
        || die "không áp được ConfigMap quillo-connector"
    sed -e "s#@REGISTRY@#$registry#g" -e "s#@VERSION@#$version#g" deploy/connector.yaml \
        | k apply -f - > /dev/null || die "không áp được deploy/connector.yaml"
else
    say "9/9 chưa có Secret của Keycloak/file share: bỏ qua connector"
fi

record "deployed integration=$integration registry=$registry"
k get pods -o wide
say "xong: quillo $version trong namespace $ns, image từ $registry"
