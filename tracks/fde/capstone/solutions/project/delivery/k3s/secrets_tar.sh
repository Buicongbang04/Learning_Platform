#!/bin/sh
set -eu

die() { echo "secrets: $*" >&2; exit 1; }

[ $# -eq 1 ] || die "cách dùng: sh delivery/k3s/secrets_tar.sh <thư mục secret ngoài repo> > secrets.tar"
root=$(cd "$(dirname "$0")/../.." && pwd -P)
[ -d "$1" ] || die "không có thư mục $1"
dir=$(cd "$1" && pwd -P)
case $dir/ in
    "$root"/*) die "$dir nằm trong repo; secret phải ở ngoài repo (vd. ~/.config/quillo-lawfirm/)" ;;
esac
for name in oidc-client-secret smb-password; do
    file=$dir/$name
    [ -f "$file" ] && [ ! -L "$file" ] || die "thiếu tệp $name trong $dir"
    [ -s "$file" ] || die "$name rỗng"
    mode=$(stat -c %a "$file")
    case $mode in
        [4-7]00) ;;
        *) die "$name có quyền $mode, người khác đọc được; chmod 600 rồi chạy lại" ;;
    esac
done
[ -t 1 ] && die "không in secret ra terminal; pipe output vào install.sh trên máy khách"
tar -C "$dir" -cf - oidc-client-secret smb-password
