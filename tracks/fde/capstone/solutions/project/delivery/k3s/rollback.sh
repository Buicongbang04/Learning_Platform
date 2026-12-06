#!/bin/bash
set -euo pipefail

PY_HISTORY='
import json, sys
history = sorted(json.load(open(sys.argv[1])), key=lambda r: r["revision"])
wanted, latest = sys.argv[2], history[-1]
def key(version):
    try:
        return tuple(int(part) for part in version.split("."))
    except ValueError:
        return ()
older = [r for r in history[:-1] if r["status"] in ("deployed", "superseded")]
if wanted:
    older = [r for r in older if r["app_version"] == wanted and key(wanted) < key(latest["app_version"])]
else:
    older = [r for r in older if key(r["app_version"]) < key(latest["app_version"])]
if wanted and latest["status"] == "deployed" and latest["app_version"] == wanted:
    print(latest["app_version"], "done", wanted)
else:
    print(latest["app_version"], older[-1]["revision"] if older else "-", older[-1]["app_version"] if older else "-")
'
PY_QUOTA='
import json, sys
units = {"Ki": 2**10, "Mi": 2**20, "Gi": 2**30, "Ti": 2**40, "k": 1e3, "M": 1e6, "G": 1e9, "m": 1e-3}
def qty(text):
    text = str(text)
    for suffix in sorted(units, key=len, reverse=True):
        if text.endswith(suffix):
            return float(text[: -len(suffix)]) * units[suffix]
    return float(text)
need = {}
for c in json.loads(sys.argv[1])["spec"]["template"]["spec"]["containers"]:
    for kind in ("requests", "limits"):
        for res, value in ((c.get("resources") or {}).get(kind) or {}).items():
            need[kind + "." + res] = need.get(kind + "." + res, 0) + qty(value)
short = []
for quota in json.loads(sys.argv[2])["items"]:
    hard, used = quota["status"].get("hard", {}), quota["status"].get("used", {})
    short += ["%s %s" % (quota["metadata"]["name"], res) for res, amount in need.items()
              if res in hard and qty(hard[res]) - qty(used.get(res, 0)) < amount]
print(", ".join(short))
'

main() {
    ns=${1:?namespace} name=${2:?release} registry=${3:?registry} bundle=${4:-bundle} wanted=${5:-}
    prefix=$HOME/quillo
    work=$(mktemp -d)
    trap 'rm -rf "$work"' EXIT

    say() { echo "rollback: $*"; }
    record() { mkdir -p "$prefix" && printf '%s rollback %s\n' "$(date -Is)" "$*" >> "$prefix/install.log" || true; }
    die() { echo "rollback: LỖI: $*" >&2; record "failed $*"; exit 1; }
    k() { kubectl -n "$ns" "$@"; }

    [[ $ns =~ ^[a-z0-9]([-a-z0-9]*[a-z0-9])?$ && $name =~ ^[a-z0-9]([-a-z0-9]*[a-z0-9])?$ ]] || die "namespace/release lạ"
    [[ $registry =~ ^[A-Za-z0-9.-]+(:[0-9]{1,5})?$ ]] || die "registry không hợp lệ: $registry"
    [[ -z $wanted || $wanted =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || die "bản đích không hợp lệ: $wanted"

    counts() {
        k exec "statefulset/$name-db" -- psql -X -q -At -U quillo -d quillo \
            -c 'SELECT count(*) FROM documents' -c 'SELECT count(*) FROM chunks' | tr '\n' ' '
    }

    say "1/6 chọn bản quay về từ helm history"
    helm -n "$ns" history "$name" -o json --max 50 > "$work/history.json" || die "không đọc được helm history của $name"
    read -r current target target_version < <(python3 -c "$PY_HISTORY" "$work/history.json" "$wanted") \
        || die "không phân tích được helm history"
    if [ "$target" = "done" ]; then
        say "   revision cuối đã là bản $wanted và đang deployed: không rollback (không bao giờ đi tới bản mới hơn)"
        return 0
    fi
    [ "$target" != "-" ] || die "không có revision cũ hơn bản $current${wanted:+ với bản $wanted} để quay về"
    say "   đang chạy $current, quay về revision $target (bản $target_version)"

    before=$(counts) || die "không đếm được tài liệu/chunk trước rollback"
    say "2/6 dữ liệu trước rollback (tài liệu, chunk): $before"

    release=$prefix/releases/$target_version
    push=$prefix/tools/push_images.py
    [ -f "$push" ] || push=$bundle/tools/push_images.py
    if [ -d "$release/images" ] && [ -f "$push" ]; then
        say "3/6 đẩy lại image $target_version vào $registry (registry có thể đã được IT dọn; chỉ đẩy blob còn thiếu)"
        python3 "$release/ops/models_image.py" "$release" "$work/quillo-models.tar" > "$work/models.log" 2>&1 \
            || die "dựng quillo-models:$target_version lỗi: $(tail -n 1 "$work/models.log")"
        python3 "$push" "$registry" "$release"/images/*.tar "$work/quillo-models.tar" > "$work/push.log" 2>&1 \
            || die "đẩy image $target_version lỗi: $(tail -n 1 "$work/push.log")"
        rm -f "$work/quillo-models.tar"
    else
        say "3/6 không có $release hay push_images.py: dựa vào image $target_version còn trong containerd của node"
    fi

    say "4/6 chỗ trống trong quota cho pod api"
    spec=$(k get deployment "$name-api" -o json) || die "không đọc được deployment $name-api"
    quotas=$(k get resourcequota -o json) || die "không đọc được ResourceQuota"
    short=$(python3 -c "$PY_QUOTA" "$spec" "$quotas") || die "không tính được chỗ trống trong quota"
    if [ -n "$short" ]; then
        say "   quota không đủ cho pod api thứ hai ($short): thay pod tại chỗ (maxSurge 0)"
        k patch deployment "$name-api" --type=merge \
            -p '{"spec":{"strategy":{"type":"RollingUpdate","rollingUpdate":{"maxSurge":0,"maxUnavailable":1}}}}' \
            > /dev/null || die "không đổi được chiến lược rollout của $name-api"
    fi

    say "5/6 helm rollback $name $target (không restore backup, không hạ schema: bản cũ chạy được trên schema mới)"
    helm rollback "$name" "$target" -n "$ns" --wait --timeout 150s > "$work/helm.log" 2>&1 || {
        cat "$work/helm.log" >&2
        k get pods -o wide >&2 || true
        die "helm rollback không xong"
    }
    k rollout status "deployment/$name-api" --timeout=150s > /dev/null || die "api không sẵn sàng sau rollback"
    if k get cronjob "$name-connector" > /dev/null 2>&1; then
        k set image "cronjob/$name-connector" "connector=$registry/quillo-api:$target_version" > /dev/null \
            || die "không đưa CronJob connector về image $target_version"
        say "   CronJob $name-connector (ngoài Helm) về quillo-api:$target_version"
    fi

    after=$(counts) || die "không đếm được tài liệu/chunk sau rollback"
    running=$(k exec "deployment/$name-api" -c api -- python -c "import json, urllib.request; print(json.load(urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=10))['version'])") \
        || die "api sau rollback không trả /healthz 200"
    [ "$running" = "$target_version" ] || die "api báo bản $running, cần $target_version"
    [ "$before" = "$after" ] || die "số tài liệu/chunk đổi sau rollback: $before -> $after"
    say "6/6 quillo $target_version đang chạy, dữ liệu giữ nguyên ($after)"
    record "ok $current -> $target_version revision $target"
}

main "$@"
