#!/bin/sh
set -eu

die() { echo "benchmark: $*" >&2; exit 1; }
log() { echo "benchmark: $*" >&2; }

bundle=bundle
site=lab-open
gpu_mode=0
model_file=
prefix=quillo-size
for arg in "$@"; do
    case $arg in
        bundle=*) bundle=${arg#bundle=} ;;
        site=*) site=${arg#site=} ;;
        gpu=*) gpu_mode=${arg#gpu=} ;;
        model=*) model_file=${arg#model=} ;;
        prefix=*) prefix=${arg#prefix=} ;;
        *) die "tham số lạ: $arg (bundle= site= gpu= model= prefix=)" ;;
    esac
done
case $prefix in ""|*[!A-Za-z0-9_.-]*) die "prefix chỉ gồm A-Za-z0-9_.-" ;; esac
case $bundle in /*) ;; *) bundle=$HOME/$bundle ;; esac
case $model_file in ""|/*) ;; *) model_file=$HOME/$model_file ;; esac

ctx=4096
n_predict=64
runs=3
medium_min_mb=6144
cpu_image=ghcr.io/ggml-org/llama.cpp:server-b11718
gpu_image=ghcr.io/ggml-org/llama.cpp:server-cuda-b11718
prompt='Tóm tắt điều khoản luật điều chỉnh và cơ quan giải quyết tranh chấp của hợp đồng dịch vụ này.'

if command -v docker >/dev/null 2>&1; then rt=docker
elif command -v podman >/dev/null 2>&1; then rt=podman
else die "máy không có docker hay podman"; fi
"$rt" info >/dev/null 2>&1 || die "không gọi được $rt bằng user $(id -un)"

cpus=$(nproc)
mem_mb=$(awk '/^MemTotal:/ {printf "%d", $2 / 1024}' /proc/meminfo)
cores=$(for d in /sys/devices/system/cpu/cpu[0-9]*; do
    [ -r "$d/topology/core_id" ] || continue
    [ "$(cat "$d/online" 2>/dev/null || echo 1)" = 1 ] || continue
    echo "$(cat "$d/topology/physical_package_id"):$(cat "$d/topology/core_id")"
done | sort -u | wc -l)
[ "$cores" -ge 1 ] || cores=$cpus
gpu=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -n 1 || true)
if [ "$mem_mb" -ge "$medium_min_mb" ]; then model=llm-medium; gguf=qwen2.5-1.5b-instruct-q4_k_m.gguf
else model=llm-small; gguf=qwen2.5-0.5b-instruct-q4_k_m.gguf; fi
threads=$cores

name="$prefix-$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')"
work=$(mktemp -d "$HOME/.$name.XXXXXX")
chmod 0755 "$work"
cleanup() { "$rt" rm -f "$name" >/dev/null 2>&1 || true; rm -rf "$work"; }
trap cleanup EXIT
trap 'exit 130' INT TERM HUP PIPE

tar_path=
if [ -z "$model_file" ] || [ "$gpu_mode" != 1 ]; then
    tar_path=$(ls "$bundle"/quillo-*.tar 2>/dev/null | head -n 1)
fi
if [ -n "$model_file" ]; then
    [ -r "$model_file" ] || die "không đọc được model $model_file"
    models=$(cd "$(dirname "$model_file")" && pwd)
    gguf=$(basename "$model_file")
else
    [ -n "$tar_path" ] || die "không thấy quillo-*.tar trong $bundle (đặt REMOTE_BUNDLE, hoặc MODEL=<gguf> trên máy đích)"
    root=$(basename "$tar_path" .tar)
    tar -tf "$tar_path" "$root/models/$gguf" >/dev/null 2>&1 \
        || die "$model chọn theo RAM ($mem_mb MB) nhưng bundle không có $gguf; đặt MODEL=<đường dẫn GGUF trên máy đích>"
    tar -xf "$tar_path" -C "$work" "$root/models/$gguf"
    mv "$work/$root/models" "$work/models"
    models=$work/models
    chmod -R a+rX "$models"
fi

if [ "$gpu_mode" = 1 ]; then
    [ -n "$gpu" ] || die "gpu=1 nhưng nvidia-smi không chạy"
    image=$gpu_image
    "$rt" image inspect "$image" >/dev/null 2>&1 || die "chưa có $image trên máy (pull trước, máy GPU có mạng)"
    gpu_args="--gpus all"
    ngl="-ngl 99"
else
    image=$cpu_image
    if ! "$rt" image inspect "$image" >/dev/null 2>&1; then
        [ -n "$tar_path" ] || die "chưa có $image và không có bundle để nạp"
        log "nạp $image từ $(basename "$tar_path")"
        tar -xOf "$tar_path" "$(basename "$tar_path" .tar)/images/llama-cpp-server.tar" > "$work/llama.tar"
        "$rt" load -q -i "$work/llama.tar" >/dev/null
        rm -f "$work/llama.tar"
    fi
    gpu_args=
    ngl=
fi

port=$(awk 'BEGIN {srand(); print 20000 + int(rand() * 20000)}')
log "chạy $model ($gguf) bằng $image, -c $ctx -np 1 -t $threads${ngl:+ $ngl}"
"$rt" run -d --name "$name" --user 65534:65534 -p "127.0.0.1:$port:8080" -v "$models:/models:ro" $gpu_args \
    "$image" -m "/models/$gguf" -c "$ctx" -np 1 -t "$threads" $ngl --host 0.0.0.0 --port 8080 >/dev/null
i=0
until [ "$(curl -q -s --noproxy '*' -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/health")" = 200 ]; do
    i=$((i + 1))
    if [ "$i" -ge 360 ] || [ "$("$rt" inspect -f '{{.State.Status}}' "$name")" != running ]; then
        "$rt" logs --tail 20 "$name" >&2 || true
        die "llama.cpp server không lên"
    fi
    sleep 0.5
done
body() {
    printf '{"prompt":"%s","n_predict":%s,"ignore_eos":true,"cache_prompt":false,"temperature":0}' "$prompt" "$1"
}
ask() { curl -q -sf --noproxy '*' -m 120 "http://127.0.0.1:$port/completion" -d "$(body "$1")"; }
ask 8 >/dev/null || die "request khởi động lỗi"
total_n=0
total_ms=0
r=0
while [ "$r" -lt "$runs" ]; do
    r=$((r + 1))
    out=$(ask "$n_predict") || die "request $r lỗi"
    n=$(printf '%s' "$out" | sed -n 's/.*"predicted_n":\([0-9.]*\).*/\1/p')
    ms=$(printf '%s' "$out" | sed -n 's/.*"predicted_ms":\([0-9.eE+-]*\).*/\1/p')
    [ -n "$n" ] && [ -n "$ms" ] || die "phản hồi không có timings.predicted_n/predicted_ms"
    total_n=$(awk -v a="$total_n" -v b="$n" 'BEGIN {print a + b}')
    total_ms=$(awk -v a="$total_ms" -v b="$ms" 'BEGIN {print a + b}')
done
pid=$("$rt" inspect -f '{{.State.Pid}}' "$name")
hwm_kb=$(awk '/^VmHWM:/ {print $2}' "/proc/$pid/status")
[ -n "$hwm_kb" ] || die "không đọc được VmHWM của tiến trình server (pid $pid)"

printf 'site: %s\n' "$site"
printf 'cpus: %s\n' "$cpus"
printf 'mem_mb: %s\n' "$mem_mb"
if [ -n "$gpu" ]; then printf 'gpu: "%s"\n' "$gpu"; else printf 'gpu: null\n'; fi
printf 'model: %s\n' "$model"
printf 'threads: %s\n' "$threads"
printf 'ctx: %s\n' "$ctx"
awk -v n="$total_n" -v ms="$total_ms" 'BEGIN {printf "tokens_per_s: %.1f\n", n / ms * 1000}'
awk -v kb="$hwm_kb" 'BEGIN {printf "peak_mem_mb: %d\n", kb / 1024 + 0.5}'
