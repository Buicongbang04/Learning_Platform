#!/bin/sh
set -u

ns=${1:-quillo}
release=${2:-quillo}
version=quillo-support/1.1
step_timeout=30
keys='[Pp][Aa][Ss][Ss]([Ww][Oo][Rr][Dd]|[Ww][Dd]|[Pp][Hh][Rr][Aa][Ss][Ee])?|[Pp][Ww][Dd]|[Ss][Ee][Cc][Rr][Ee][Tt]|[Tt][Oo][Kk][Ee][Nn]|[Aa][Pp][Ii][_-]?[Kk][Ee][Yy]|[Cc][Rr][Ee][Dd][Ee][Nn][Tt][Ii][Aa][Ll]'

[ -t 1 ] && { echo "support_bundle: stdout là terminal; chuyển hướng vào tệp .tar.gz" >&2; exit 2; }
case $ns in *[!a-z0-9-]*|"") echo "support_bundle: namespace không hợp lệ: $ns" >&2; exit 2 ;; esac
case $release in *[!a-z0-9-]*|"") echo "support_bundle: release không hợp lệ: $release" >&2; exit 2 ;; esac

umask 077
work=$(mktemp -d "${TMPDIR:-/tmp}/quillo-support.XXXXXX") || exit 1
trap 'rm -rf "$work"' EXIT
trap 'exit 130' HUP INT TERM
root=$work/quillo-support
mkdir -p "$root/system" "$root/logs"

mask() {
    sed -E \
        -e '/-----BEGIN [A-Z ]*PRIVATE KEY-----/,/-----END [A-Z ]*PRIVATE KEY-----/c ***PRIVATE KEY***' \
        -e 's#(://[^/:@[:space:]]+):[^@[:space:]]*@#\1:***@#g' \
        -e "s/(($keys)([_.-][A-Za-z0-9_.-]*)?[\"']?[[:space:]]*[:=][[:space:]]*)\"[^\"]*\"/\1\"***\"/g" \
        -e "s/(($keys)([_.-][A-Za-z0-9_.-]*)?[\"']?[[:space:]]*[:=][[:space:]]*)'[^']*'/\1'***'/g" \
        -e 's/([Bb][Aa][Ss][Ii][Cc][[:space:]]+)[A-Za-z0-9+\/=]{8,}/\1***/g' \
        -e "s/(($keys)([_.-][A-Za-z0-9_.-]*)?[\"']?[[:space:]]*[:=][[:space:]]*[\"']?)[^\"'[:space:],}<][^\"'[:space:],}]*/\1***/g" \
        -e 's/([Bb][Ee][Aa][Rr][Ee][Rr][[:space:]]+)[A-Za-z0-9._~+\/=-]+/\1***/g' \
        -e 's/eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*/***JWT***/g'
}

run() {
    out=$1
    shift
    {
        echo "\$ $*"
        timeout "$step_timeout" "$@" 2>&1
        echo "(exit $?)"
    } | mask > "$root/$out"
}

k="kubectl -n $ns --request-timeout=20s"

{
    echo "collector: $version"
    echo "collected_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "host: $(hostname)"
    echo "user: $(id -un)"
} > "$root/meta.txt"

runtime=podman
if command -v kubectl >/dev/null 2>&1; then
    runtime=k3s
    {
        echo "runtime: k3s (có lệnh kubectl: $(command -v kubectl))"
        echo "namespace: $ns"
        echo "release: $release"
    } >> "$root/meta.txt"
else
    echo "runtime: podman (không có lệnh kubectl trong PATH)" >> "$root/meta.txt"
    project=$ns
    echo "project: $project" >> "$root/meta.txt"
fi

run system/os-release.txt cat /etc/os-release
run system/uname.txt uname -a
run system/uptime.txt uptime
run system/df.txt df -h
run system/df-inodes.txt df -i
run system/memory.txt free -m
run system/nproc.txt nproc

run system/ulimit.txt sh -c 'ulimit -n; ulimit -Hn'
run system/tmp-mount.txt findmnt /tmp
run system/home-usage.txt du -xh -d 3 "$HOME"

if [ "$runtime" = k3s ]; then
    mkdir -p "$root/k8s" "$root/helm"
    run k8s/version.txt kubectl --request-timeout=20s version
    run k8s/can-i.txt $k auth can-i --list
    run k8s/get-all.txt $k get pods,deployments,statefulsets,replicasets,daemonsets,jobs,cronjobs,services,endpoints,persistentvolumeclaims,networkpolicies,poddisruptionbudgets -o wide
    run k8s/events.txt $k get events --sort-by=.lastTimestamp
    run k8s/events-warning.txt $k get events --field-selector type=Warning --sort-by=.lastTimestamp
    run k8s/describe-pods.txt $k describe pods
    run k8s/describe-deployments.txt $k describe deployments
    run k8s/describe-statefulsets.txt $k describe statefulsets
    run k8s/describe-jobs.txt $k describe jobs
    run k8s/describe-cronjobs.txt $k describe cronjobs
    run k8s/describe-pvc.txt $k describe persistentvolumeclaims
    run k8s/quota.txt $k describe resourcequota
    run k8s/limitrange.txt $k describe limitrange
    run k8s/networkpolicies.txt $k describe networkpolicies
    run k8s/secrets-names.txt $k get secrets
    run k8s/configmaps-names.txt $k get configmaps

    $k get pods -o jsonpath='{range .items[*]}{.metadata.name}{" "}{range .spec.initContainers[*]}{.name}{","}{end}{range .spec.containers[*]}{.name}{","}{end}{"\n"}{end}' \
        2>/dev/null > "$work/containers"
    while read -r pod containers; do
        case $pod in *[!a-z0-9.-]*|"") continue ;; esac
        for c in $(echo "$containers" | tr ',' ' '); do
            case $c in *[!a-z0-9-]*) continue ;; esac
            run "logs/$pod.$c.log" $k logs "$pod" -c "$c" --tail=1000 --timestamps
            if $k logs "$pod" -c "$c" --previous --tail=1 >/dev/null 2>&1; then
                run "logs/$pod.$c.previous.log" $k logs "$pod" -c "$c" --previous --tail=1000 --timestamps
            fi
        done
    done < "$work/containers"

    run helm/list.txt helm list -n "$ns" -a
    run helm/history.txt helm history "$release" -n "$ns" --max 10
    run helm/values.txt helm get values "$release" -n "$ns"
else
    export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
    mkdir -p "$root/podman" "$root/quillo"
    run podman/version.txt podman version
    run podman/info.txt podman info
    run podman/ps.txt podman ps -a --format '{{.Names}} {{.Image}} {{.Status}}'
    run podman/system-df.txt podman system df
    run podman/units.txt systemctl --user --no-pager status quillo.service podman.socket
    run podman/journal-quillo.txt journalctl --user --no-pager -u quillo.service -n 300
    run podman/journal-user.txt journalctl --user --no-pager -n 2000 --since -2h
    run quillo/tree.txt ls -lR "$HOME/quillo/releases" "$HOME/quillo/site"
    run quillo/install-log.txt tail -n 100 "$HOME/quillo/install.log"
    podman ps -a --filter "label=com.docker.compose.project=$project" --format '{{.Names}}' 2>/dev/null > "$work/containers"
    while read -r c; do
        case $c in *[!A-Za-z0-9_.-]*|"") continue ;; esac
        run "podman/state-$c.txt" podman inspect --format \
            '{{.Name}} image={{.ImageName}} status={{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} restarts={{.RestartCount}} started={{.State.StartedAt}} finished={{.State.FinishedAt}} error={{.State.Error}}{{range .Mounts}} mount={{.Source}}:{{.Destination}}:{{.RW}}{{end}}' "$c"
        run "logs/$c.log" podman logs --tail 1000 --timestamps "$c"
    done < "$work/containers"
fi

tar -C "$work" -czf - quillo-support
