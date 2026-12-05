#!/bin/sh
set -u

ns=${1:-quillo}
timeout=${2:-100}
cronjob=quillo-connector
job=$cronjob-once-$(date +%Y%m%d%H%M%S)

die() { echo "connector-once: $*" >&2; exit 1; }

kubectl -n "$ns" get cronjob "$cronjob" >/dev/null 2>&1 \
    || die "namespace $ns chưa có CronJob $cronjob (chạy make deploy với SECRETS_DIR trước)"
kubectl -n "$ns" create job "$job" --from="cronjob/$cronjob" >/dev/null || die "không tạo được Job $job"
echo "connector-once: chạy Job $job"

state=""
waited=0
while [ "$waited" -lt "$timeout" ]; do
    state=$(kubectl -n "$ns" get job "$job" \
        -o jsonpath='{range .status.conditions[?(@.status=="True")]}{.type}{" "}{end}' 2>/dev/null)
    case " $state " in
        *" Complete "*|*" Failed "*) break ;;
    esac
    sleep 2
    waited=$((waited + 2))
done

kubectl -n "$ns" logs "job/$job" --tail=200 2>&1
case " $state " in
    *" Complete "*) exit 0 ;;
    *" Failed "*)
        kubectl -n "$ns" get pods -l "job-name=$job" -o wide >&2
        die "Job $job thất bại (xem log ở trên)" ;;
esac
kubectl -n "$ns" get pods -l "job-name=$job" -o wide >&2
kubectl -n "$ns" get events --field-selector "involvedObject.name=$job" 2>/dev/null | tail -n 5 >&2
die "Job $job chưa xong sau $timeout s"
