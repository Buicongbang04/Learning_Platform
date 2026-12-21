#!/bin/bash
set -euo pipefail

bundle=$(cd "$(dirname "$0")" && pwd)
prefix=$HOME/quillo
config=$prefix/quillo.env
log=$prefix/install.log
registries=$HOME/.config/containers/registries.conf
units=$HOME/.config/systemd/user
unit=quillo.service
compose_bin=$prefix/bin/docker-compose
project=quillo
version=?
logged=0
work=""
stage=""

say() { echo "install: $*"; }
record() {
    mkdir -p "$prefix" 2>/dev/null && printf '%s %s %s\n' "$(date -Is)" "$version" "$*" >> "$log" 2>/dev/null || true
    logged=1
}
die() {
    echo "install: LỖI: $*" >&2
    record "failed $*"
    exit 1
}
finish() {
    local rc=$?
    [ -z "$stage" ] || rm -rf "$stage"
    [ -z "$work" ] || rm -rf "$work"
    if [ "$rc" -ne 0 ] && [ "$logged" -eq 0 ]; then
        echo "install: LỖI: dừng bất ngờ (mã $rc); xem output phía trên" >&2
        record "failed mã $rc"
    fi
}
trap finish EXIT

[ "$(id -u)" -ne 0 ] || { echo "install: chạy bằng user dịch vụ (vd. fde), không phải root: Podman rootless" >&2; exit 1; }
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
socket=$XDG_RUNTIME_DIR/podman/podman.sock
python=$(command -v python3 || command -v /usr/libexec/platform-python || true)
[ -n "$python" ] || { echo "install: không có python3 lẫn /usr/libexec/platform-python" >&2; exit 1; }
work=$(mktemp -d)
cd "$bundle"

say "1/10 kiểm toàn vẹn bundle (SHA256SUMS)"
[ -f SHA256SUMS ] || die "thiếu $bundle/SHA256SUMS"
if ! sha256sum --strict -c SHA256SUMS > "$work/sums.log" 2>&1; then
    bad=$(sed -n 's/: FAILED.*$//p' "$work/sums.log" | tr '\n' ' ')
    die "tệp không khớp SHA256SUMS: ${bad:-xem $work/sums.log}; chép lại bundle từ bản gốc, đừng cài"
fi
listed=$(awk '{sub(/^\*/, "", $2); print $2}' SHA256SUMS)
release_tar=$(printf '%s\n' "$listed" | grep -E '^quillo-[0-9]+\.[0-9]+\.[0-9]+\.tar$' || true)
[ "$(printf '%s\n' "$release_tar" | grep -c .)" -eq 1 ] || die "SHA256SUMS phải liệt kê đúng một quillo-X.Y.Z.tar"
for need in tools/docker-compose site.conf REQUIREMENTS.yaml verify.sh install.sh; do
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
registry=$(conf_value QUILLO_REGISTRY '|[A-Za-z0-9.-]+(:[0-9]{1,5})?') || die "site.conf: QUILLO_REGISTRY không hợp lệ"
bind=$(conf_value QUILLO_BIND '[0-9]{1,3}(\.[0-9]{1,3}){3}') || die "site.conf: QUILLO_BIND phải là địa chỉ IPv4"
port=$(conf_value QUILLO_PORT '[0-9]{1,5}') || die "site.conf: QUILLO_PORT phải là số"
[ "$port" -ge 1024 ] || die "site.conf: QUILLO_PORT $port < 1024, user không root không bind được"

say "2/10 preflight theo REQUIREMENTS.yaml (rootless)"
for tool in podman systemctl loginctl curl openssl tar sha256sum ss; do
    command -v "$tool" >/dev/null || die "thiếu lệnh $tool"
done
podman info >/dev/null 2>&1 || die "podman info lỗi dưới user $(id -un) (subuid/subgid?)"
systemctl --user show-environment >/dev/null 2>&1 || die "không nói chuyện được với systemd --user (XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR)"
[ "$(loginctl show-user "$(id -un)" -p Linger --value 2>/dev/null)" = yes ] \
    || die "linger chưa bật: quillo sẽ dừng khi bạn đăng xuất; nhờ IT chạy 'loginctl enable-linger $(id -un)'"
requirement() { awk -F': *' -v key="$1" '$1 == key {print $2; exit}' REQUIREMENTS.yaml; }
min_cpus=$(requirement min_cpus)
min_mem=$(requirement min_mem_mb)
min_disk=$(requirement min_disk_free_gb)
cpus=$(nproc)
mem=$(awk '/^MemTotal:/ {printf "%d", $2 / 1024}' /proc/meminfo)
[ "$cpus" -ge "$min_cpus" ] || die "máy có $cpus CPU, quillo cần tối thiểu $min_cpus"
[ "$((mem * 10))" -ge "$((min_mem * 9))" ] || die "MemTotal $mem MB, quillo cần tối thiểu $min_mem MB"
need_mb=$(( min_disk * 1024 ))
if [ ! -d "$prefix/releases/$version" ]; then
    need_mb=$(( need_mb + $(stat -c %s "$release_tar") / 1048576 * 3 ))
fi
free_home=$(df -Pm "$HOME" | awk 'NR==2 {print $4}')
[ "$free_home" -ge "$need_mb" ] || die "cần ~${need_mb} MB trống ở $HOME (release + image Podman của user), còn ${free_home} MB"
if [ -n "$registry" ]; then
    curl -q -fsS --noproxy '*' -m 10 -o /dev/null "http://$registry/v2/" || die "không tới được registry nội bộ http://$registry"
fi
if [ -n "$(ss -Hltn "sport = :$port")" ]; then
    owner=$(podman ps -q --filter "label=com.docker.compose.project=$project" --filter "label=com.docker.compose.service=api")
    [ -n "$owner" ] || die "cổng $port đã có tiến trình khác nghe; đổi QUILLO_PORT trong site.conf hoặc hỏi IT"
fi

say "3/10 kiểm manifest.json bên trong $release_tar (đọc luồng, chưa ghi gì ra đĩa)"
verify_stream() {
    "$python" - "$release_tar" "$version" <<'PY'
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
}
verify_tree() {
    (cd "$1" && "$python" - <<'PY'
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
verify_stream 2> "$work/stream.log" || die "$release_tar không khớp manifest.json bên trong: $(tail -n 1 "$work/stream.log")"

say "4/10 giải nén bản $version vào $prefix/releases"
release=$prefix/releases/$version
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

say "5/10 docker compose ($compose_bin)"
if ! cmp -s tools/docker-compose "$compose_bin"; then
    install -D -m 0755 tools/docker-compose "$compose_bin" || die "không cài được $compose_bin"
fi
"$compose_bin" version >/dev/null || die "$compose_bin không chạy được"

say "6/10 podman.socket của user (API cho docker-compose)"
systemctl --user is-enabled --quiet podman.socket 2>/dev/null || systemctl --user enable podman.socket >/dev/null 2>&1 \
    || die "không bật được podman.socket (systemctl --user)"
systemctl --user start podman.socket || die "không khởi động được podman.socket"
[ -S "$socket" ] || die "không thấy socket Podman ở $socket"

if [ -n "$registry" ]; then
    say "7/10 khai registry nội bộ $registry (HTTP) trong $registries của user"
    if ! grep -qs "^location *= *\"$registry\"" "$registries"; then
        mkdir -p "$(dirname "$registries")"
        [ ! -f "$registries" ] || cp -p "$registries" "$registries.bak-quillo"
        printf '\n[[registry]]\nlocation = "%s"\ninsecure = true\n' "$registry" >> "$registries"
        podman info >/dev/null 2>&1 || {
            if [ -f "$registries.bak-quillo" ]; then mv -f "$registries.bak-quillo" "$registries"; else rm -f "$registries"; fi
            die "podman không đọc được $registries sau khi sửa; đã trả lại như trước"
        }
    fi
else
    say "7/10 site không có registry nội bộ: dùng image nạp tại chỗ"
fi

say "8/10 nạp image${registry:+ và đẩy lên $registry}"
short() {
    local name=$1
    name=${name#localhost/}
    name=${name#docker.io/library/}
    name=${name#docker.io/}
    printf '%s' "$name"
}
path_of() {
    local name=$1 first=${1%%/*}
    if [ "$first" != "$name" ] && { [[ $first == *.* ]] || [[ $first == *:* ]]; }; then
        name=${name#*/}
    fi
    printf '%s' "$name"
}
: > "$work/images"
for archive in "$release"/images/*.tar; do
    podman load -q -i "$archive" > "$work/load.log" 2>&1 || die "podman load $archive lỗi: $(tail -n 1 "$work/load.log")"
    loaded=$(sed -n -e 's/^Loaded image: *//p' -e 's/^Loaded image(s): *//p' "$work/load.log" | head -n 1)
    [ -n "$loaded" ] || die "podman load $archive không ra image có tag"
    name=$(short "$loaded")
    target=$loaded
    if [ -n "$registry" ]; then
        target=$registry/$(path_of "$name")
        podman tag "$loaded" "$target" || die "podman tag $loaded lỗi"
        podman push -q "$target" >/dev/null || die "push $target lỗi"
    fi
    printf '%s %s\n' "$name" "$target" >> "$work/images"
done

say "9/10 cấu hình $config, compose của site và unit systemd --user $unit"
if [ ! -f "$config" ]; then
    (
        umask 077
        printf 'QUILLO_VERSION=%s\nQUILLO_ADMIN_TOKEN=%s\nQUILLO_DB_PASSWORD=%s\nQUILLO_BIND=%s\nQUILLO_PORT=%s\n' \
            "$version" "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" "$bind" "$port" > "$config"
    )
fi
chmod 0600 "$config"
sed -i -e "s/^QUILLO_VERSION=.*/QUILLO_VERSION=$version/" -e "s/^QUILLO_BIND=.*/QUILLO_BIND=$bind/" \
    -e "s/^QUILLO_PORT=.*/QUILLO_PORT=$port/" "$config"
site=$prefix/site/$version
inbox=$prefix/data/inbox
mkdir -p "$site" "$inbox"
podman unshare chown 10001:10001 "$inbox" || die "không chuyển $inbox cho uid 10001 trong user namespace"
podman unshare chmod 0750 "$inbox"
base=("$compose_bin" -p "$project" --project-directory "$release" --env-file "$config" -f "$release/compose.yaml")
DOCKER_HOST=unix://$socket "${base[@]}" config --format json > "$work/config.json" \
    || die "compose.yaml của bundle không hợp lệ với $config"
"$python" - "$work/config.json" "$work/images" "$site/compose.site.yaml" "$inbox" "$release/models" <<'PY' \
    || die "không dựng được compose.site.yaml"
import json, sys
services = json.load(open(sys.argv[1]))["services"]
mapping = dict(line.split() for line in open(sys.argv[2]) if line.strip())
inbox, models = sys.argv[4], sys.argv[5]
probe = ("__import__('urllib.request').request.urlopen("
         "'http://127.0.0.1:8080/healthz',timeout=4)")
lines = ["services:"]
for name, service in sorted(services.items()):
    image = service.get("image", "")
    if image not in mapping:
        sys.exit("bundle không có image %r mà dịch vụ %s cần" % (image, name))
    lines.append("  %s:\n    image: %s" % (name, mapping[image]))
    mounts = []
    for volume in service.get("volumes", []):
        if volume.get("target") == "/data/inbox":
            mounts.append("%s:/data/inbox:Z" % inbox)
        elif volume.get("target") == "/models":
            mounts.append("%s:/models:ro,z" % models)
    if mounts:
        lines.append("    volumes:")
        lines.extend("      - " + mount for mount in mounts)
    if name == "api":
        lines.append('    healthcheck:\n      test: ["CMD", "python", "-c", "%s"]\n      interval: 10s\n'
                     "      timeout: 5s\n      retries: 30" % probe)
open(sys.argv[3], "w").write("\n".join(lines) + "\n")
PY
compose=("${base[@]}" -f "$site/compose.site.yaml")
mkdir -p "$units"
{
    printf '[Unit]\nDescription=quillo %s (compose trên Podman rootless)\n' "$version"
    printf 'Requires=podman.socket\nAfter=podman.socket\n\n'
    printf '[Service]\nType=oneshot\nRemainAfterExit=yes\nTimeoutStartSec=300\n'
    printf 'Environment=DOCKER_HOST=unix://%%t/podman/podman.sock\n'
    printf 'ExecStart=%s up -d --wait --wait-timeout 180 --pull never --remove-orphans\n' "${compose[*]}"
    printf 'ExecStop=%s stop\n\n' "${compose[*]}"
    printf '[Install]\nWantedBy=default.target\n'
} > "$work/$unit"
if ! cmp -s "$work/$unit" "$units/$unit"; then
    install -m 0644 "$work/$unit" "$units/$unit"
fi
systemctl --user daemon-reload
systemctl --user enable "$unit" >/dev/null 2>&1 || die "không enable được $unit"
ln -sfn "$release" "$prefix/current.tmp"
mv -T "$prefix/current.tmp" "$prefix/current"

applied=$prefix/.applied
health_wait=60
reuse_wait=20
healthz() {
    local until=$((SECONDS + $1))
    while true; do
        body=$(curl -q -fsS --noproxy '*' -m 5 "http://127.0.0.1:$port/healthz" 2> "$work/health.log") && return 0
        [ "$SECONDS" -lt "$until" ] || return 1
        sleep 2
    done
}
running() {
    local want_n have_n
    want_n=$("$python" -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["services"]))' "$work/config.json") || return 1
    have_n=$(podman ps -q --filter "label=com.docker.compose.project=$project" --filter status=running | wc -l)
    [ "$have_n" -eq "$want_n" ]
}
images=$(awk '{print $2}' "$work/images" | xargs podman image inspect --format '{{.Id}}') || die "không đọc được id image"
want=$(printf '%s\n' "$images" | cat - "$site/compose.site.yaml" "$units/$unit" "$config" | sha256sum | cut -c1-64)
if systemctl --user is-active --quiet "$unit" && [ "$(cat "$applied" 2>/dev/null)" = "$want" ] && running \
    && healthz "$reuse_wait"; then
    say "10/10 cấu hình, image và unit như lần cài trước, đủ container đang chạy, quillo khoẻ: giữ nguyên container"
else
    say "10/10 compose up qua $unit và /healthz"
    rm -f "$applied"
    if systemctl --user is-active --quiet "$unit"; then
        DOCKER_HOST=unix://$socket "${compose[@]}" up -d --wait --wait-timeout 180 --pull never --remove-orphans \
            || die "compose up không khoẻ; xem: podman ps -a, podman logs <container>"
    elif ! systemctl --user start "$unit"; then
        podman ps -a --format '{{.Names}} {{.Status}}' >&2 || true
        die "$unit không lên; xem: journalctl --user -u $unit, podman logs <container>"
    fi
    healthz "$health_wait" || {
        podman ps -a --format '{{.Names}} {{.Status}}' >&2 || true
        die "/healthz không trả 200 sau ${health_wait} s: $(tail -n 1 "$work/health.log"); xem: podman logs <container>"
    }
fi
say "healthz: $body"
printf '%s\n' "$want" > "$applied"
record installed
say "xong: quillo $version chạy rootless dưới $(id -un)${registry:+, image từ $registry}; unit: systemctl --user status $unit"
