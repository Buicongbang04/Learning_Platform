#!/bin/sh
set -eu
: "${SSH:?đặt SSH là lệnh ssh tới fde@máy staging}"
: "${SRC:?đặt SRC là thư mục chứa riskreview/}"

[ -f "$SRC/riskreview/_vendor/yaml/__init__.py" ] || { echo "thiếu $SRC/riskreview/_vendor/yaml (PyYAML vendored)" >&2; exit 1; }

echo "== chép extension lên máy (thư mục tạm .riskreview.new)"
$SSH 'rm -rf /home/fde/quillo-1.0.0/extensions/.riskreview.new && mkdir -p /home/fde/quillo-1.0.0/extensions/.riskreview.new'
tar -C "$SRC/riskreview" --exclude=__pycache__ -cf - . \
    | $SSH 'tar -xf - --no-same-owner -C /home/fde/quillo-1.0.0/extensions/.riskreview.new'

echo "== bật extension và khởi động lại api"
$SSH 'sh -s' <<'REMOTE'
set -eu
cd /home/fde/quillo-1.0.0
ext=extensions
new=$ext/.riskreview.new
ok=0
swapped=0

restore() {
    [ "$ok" = 1 ] && return 0
    set +e
    echo "triển khai hỏng, quay lại trạng thái trước khi chạy" >&2
    docker compose logs --tail 20 api >&2
    [ -f .env.before-riskreview ] && mv .env.before-riskreview .env
    if [ "$swapped" = 1 ]; then
        rm -rf "$ext/riskreview.failed"
        mv "$ext/riskreview" "$ext/riskreview.failed"
        [ -d "$ext/.riskreview.old" ] && mv "$ext/.riskreview.old" "$ext/riskreview"
    fi
    rm -rf "$new"
    docker compose up -d --no-deps --force-recreate api >&2
}
trap restore EXIT
trap 'exit 1' HUP INT TERM

if [ -f "$ext/riskreview/rules.yaml" ]; then
    if ! cmp -s "$ext/riskreview/rules.yaml" "$new/rules.yaml"; then
        echo "cảnh báo: giữ rules.yaml đang dùng trên máy; rules.yaml trong SRC khác và KHÔNG được áp" >&2
    fi
    cp -p "$ext/riskreview/rules.yaml" "$new/rules.yaml"
fi
chmod -R u+rwX,go+rX,go-w "$new"
umask 077
cp -p .env .env.before-riskreview
rm -rf "$ext/.riskreview.old"
if [ -d "$ext/riskreview" ]; then mv "$ext/riskreview" "$ext/.riskreview.old"; fi
swapped=1
mv "$new" "$ext/riskreview"

value() { sed -n "s/^$1=//p" .env | tail -n 1; }
put() {
    if grep -q "^$1=" .env; then
        tmp=$(mktemp .env.XXXXXX)
        awk -v k="$1" -v v="$2" 'index($0, k "=") == 1 { print k "=" v; next } { print }' .env > "$tmp"
        chmod 600 "$tmp"
        mv "$tmp" .env
    else
        printf '%s=%s\n' "$1" "$2" >> .env
    fi
}
current=$(value QUILLO_EXTENSIONS)
case ",$current," in
    *,riskreview.board,*) ;;
    ,,) put QUILLO_EXTENSIONS riskreview.board ;;
    *) put QUILLO_EXTENSIONS "$current,riskreview.board" ;;
esac
files=$(value COMPOSE_FILE)
case ":$files:" in
    *:compose.extensions.yaml:*) ;;
    ::) put COMPOSE_FILE compose.yaml:compose.extensions.yaml ;;
    *) put COMPOSE_FILE "$files:compose.extensions.yaml" ;;
esac

docker compose up -d --no-deps --force-recreate api
i=0
until curl -fsS --noproxy '*' -o /dev/null -m 5 http://127.0.0.1:18080/healthz; do
    i=$((i + 1))
    [ "$i" -lt 45 ] || exit 1
    sleep 2
done
token=$(value QUILLO_ADMIN_TOKEN)
code=$(printf 'Authorization: Bearer %s\n' "$token" \
    | curl -s --noproxy '*' -o /dev/null -w '%{http_code}' -m 20 -H @- http://127.0.0.1:18080/ext/risk/rows)
[ "$code" = 200 ]
ok=1
rm -rf "$ext/.riskreview.old" .env.before-riskreview
echo "riskreview đã bật; luật ở $ext/riskreview/rules.yaml"
REMOTE
