#!/bin/sh
set -eu

[ $# -eq 3 ] || { echo "cách dùng: sh sizing/render.sh <frontmatter mới> <tệp đích> <mẫu khi đích chưa có>" >&2; exit 1; }
front=$1
out=$2
template=$3
[ -s "$front" ] || { echo "render: $front rỗng (benchmark lỗi?)" >&2; exit 1; }
for key in site cpus mem_mb gpu model threads ctx tokens_per_s peak_mem_mb; do
    grep -q "^$key: " "$front" || { echo "render: benchmark không ra trường $key" >&2; exit 1; }
done
src=$out
[ -f "$src" ] || src=$template
{
    echo ---
    cat "$front"
    echo ---
    awk 'NR == 1 && $0 == "---" {skip = 1; next} skip && $0 == "---" {skip = 0; next} !skip' "$src"
} > "$out.partial"
mv "$out.partial" "$out"
echo "render: $out"
