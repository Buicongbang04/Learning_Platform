#!/usr/bin/env bash
set -euo pipefail

usage() {
    echo "Dùng: RUN_ID=<run_id> $0 <thư-mục-site> <thư-mục-budget> [--with-budget]" >&2
    exit 2
}

[ $# -ge 2 ] || usage
site=$1
budget=$2
with_budget=0
if [ $# -ge 3 ]; then
    [ "$3" = "--with-budget" ] || usage
    with_budget=1
fi
run_id=${RUN_ID:-}
[ -n "$run_id" ] || { echo "teardown: thiếu RUN_ID (fde-run của lần chạy cần dọn)" >&2; exit 2; }

sweep_hint() {
    echo "teardown: còn tài nguyên mang label fde-run=$run_id (danh sách ở trên). Xoá tay, ví dụ:" >&2
    echo "  gcloud compute instances delete <tên> --zone <zone>" >&2
    echo "  gcloud storage rm -r gs://<bucket>" >&2
    echo "teardown: budget được giữ lại cho tới khi sạch." >&2
}

destroyed=0
for attempt in 1 2; do
    if tofu -chdir="$site" destroy -auto-approve -input=false -no-color; then
        destroyed=1
        break
    fi
    echo "teardown: destroy lần $attempt lỗi" >&2
done

if ! uv run python -m fdecloud leftovers gcp --run-id "$run_id"; then
    sweep_hint
    exit 1
fi
if [ "$destroyed" -ne 1 ]; then
    echo "teardown: destroy lỗi dù leftovers rỗng; kiểm state trong $site trước khi gỡ budget" >&2
    exit 1
fi

if [ "$with_budget" -eq 1 ]; then
    tofu -chdir="$budget" destroy -auto-approve -input=false -no-color
    echo "teardown: đã gỡ budget"
else
    echo "teardown: sạch; budget vẫn còn (gỡ bằng --with-budget khi xong cả lab)"
fi
