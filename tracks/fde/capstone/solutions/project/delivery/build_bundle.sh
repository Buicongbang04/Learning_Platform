#!/bin/sh
set -eu

die() { echo "build_bundle: $*" >&2; exit 1; }

[ $# -eq 2 ] || die "cách dùng: sh delivery/build_bundle.sh <site> <thư mục bundle>"
root=$(cd "$(dirname "$0")/.." && pwd)
site=$1
out=$2
conf=$root/sites/$site.conf

case $site in
    ""|*/*|.*) die "tên site không hợp lệ: '$site'" ;;
esac
[ -f "$conf" ] || die "không có sites/$site.conf; các site đang có: $(ls "$root/sites" | sed 's/\.conf$//' | tr '\n' ' ')"
case $out in
    ""|/|.|..) die "thư mục bundle không hợp lệ: '$out'" ;;
esac
if [ -e "$out" ] && [ -n "$(ls -A "$out")" ] && { [ ! -f "$out/SHA256SUMS" ] || [ ! -f "$out/install.sh" ]; }; then
    die "$out đã có tệp nhưng không phải bundle cũ (thiếu SHA256SUMS hoặc install.sh); không ghi đè"
fi

parent=$(dirname "$out")
mkdir -p "$parent"
stage=$(mktemp -d "$parent/.bundle.XXXXXX")
trap 'rm -rf "$stage"' EXIT

sh "$root/delivery/fetch_release.sh" "$stage"
version=${VERSION:-$(sed -n 's/^QUILLO_VERSION=//p' "$root/delivery/release.lock")}
sh "$root/delivery/fetch_compose.sh" "$stage/tools/docker-compose"
tar -xOf "$stage/quillo-$version.tar" "quillo-$version/REQUIREMENTS.yaml" > "$stage/REQUIREMENTS.yaml"
runtime=$(sed -n 's/^QUILLO_RUNTIME=//p' "$conf" | tail -n 1)
case ${runtime:-docker} in
    docker) cp "$root/delivery/install.sh" "$stage/install.sh" ;;
    podman) cp "$root/delivery/podman/install.sh" "$stage/install.sh" ;;
    k3s)
        (cd "$root/connector/wheelhouse" && sha256sum --quiet --strict -c ../wheels.sha256) \
            || die "wheel của connector không khớp connector/wheels.sha256"
        cp "$root/delivery/k3s/install.sh" "$stage/install.sh"
        cp "$root/delivery/k3s/push_images.py" "$stage/tools/push_images.py"
        mkdir -p "$stage/deploy" "$stage/connector"
        cp "$root"/deploy/*.yaml "$stage/deploy/"
        cp "$root/connector/sync_share.py" "$root"/connector/wheelhouse/*.whl "$stage/connector/"
        chmod 0755 "$stage/deploy" "$stage/connector"
        chmod 0644 "$stage"/deploy/* "$stage"/connector/* "$stage/tools/push_images.py"
        for ext in $(printf '%s' "${EXTENSIONS:-}" | tr ',' ' '); do
            case $ext in
                [a-z_]*) printf '%s' "$ext" | grep -Eqx '[a-z_][a-z0-9_]*' || die "tên extension không hợp lệ: '$ext'" ;;
                *) die "tên extension không hợp lệ: '$ext'" ;;
            esac
            [ -f "$root/extensions/$ext/__init__.py" ] || die "không có extensions/$ext/__init__.py"
            mkdir -p "$stage/extensions"
            (cd "$root/extensions" && find "$ext" -name __pycache__ -prune -o -type f ! -name '*.pyc' -print) |
                while IFS= read -r file; do
                    mkdir -p "$stage/extensions/$(dirname "$file")"
                    cp "$root/extensions/$file" "$stage/extensions/$file"
                done
        done
        if [ -d "$stage/extensions" ]; then
            cp "$root/tools/ext_configmap.py" "$stage/tools/ext_configmap.py"
            python3 "$root/tools/ext_configmap.py" check "$stage/extensions" "$stage/deploy/values-extension.yaml" \
                || die "deploy/values-extension.yaml lệch với extensions/ (python3 tools/ext_configmap.py values extensions)"
            find "$stage/extensions" -type d -exec chmod 0755 {} +
            find "$stage/extensions" -type f -exec chmod 0644 {} +
            chmod 0644 "$stage/tools/ext_configmap.py"
        fi
        ;;
    *) die "sites/$site.conf: QUILLO_RUNTIME phải là docker, podman hoặc k3s, nhận '$runtime'" ;;
esac
cp "$root/delivery/verify.sh" "$stage/verify.sh"
cp "$conf" "$stage/site.conf"
chmod 0644 "$stage/quillo-$version.tar" "$stage/REQUIREMENTS.yaml" "$stage/site.conf"
chmod 0755 "$stage" "$stage/tools" "$stage/tools/docker-compose" "$stage/install.sh" "$stage/verify.sh"
(
    cd "$stage"
    find . -type f ! -name SHA256SUMS ! -name SHA256SUMS.partial | sed 's#^\./##' | LC_ALL=C sort |
        while IFS= read -r file; do
            sha256sum "$file"
        done
) > "$stage/SHA256SUMS.partial"
mv "$stage/SHA256SUMS.partial" "$stage/SHA256SUMS"

rm -rf "$out"
mv "$stage" "$out"
trap - EXIT
echo "build_bundle: $out (site $site, quillo $version)"
echo "Gửi riêng cho IT khách (email/ticket), không để chung với bundle:"
echo "  sha256(SHA256SUMS) = $(sha256sum "$out/SHA256SUMS" | cut -d' ' -f1)"
