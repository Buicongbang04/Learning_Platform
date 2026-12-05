import json
import random
import shlex
import subprocess
import time
from pathlib import Path

import pytest
import yaml

import fdekit
from capstonekit import (
    BUNDLE_TIMEOUT,
    MEMORY_MB,
    REMOTE_BUNDLE,
    SIZE_TIMEOUT,
    SIZING_REPORT,
    SIZING_SITE,
    VERSION,
    Budget,
    big_tmp,
    build_bundle,
    frontmatter,
    make_on,
    need_files,
    output,
    release,
    sizing_model,
    sizing_problems,
    vm_sh,
)

FILES = ("Makefile", "sizing/benchmark.sh", SIZING_REPORT)
CPU_IMAGE = "ghcr.io/ggml-org/llama.cpp:server-b11718"
GGUF = {"llm-small": "qwen2.5-0.5b-instruct-q4_k_m.gguf", "llm-medium": "qwen2.5-1.5b-instruct-q4_k_m.gguf"}
MEASURE_TIMEOUT = 120
TPS_RANGE = (0.5, 2.0)
PEAK_RANGE = (0.75, 1.33)
PC_TIMEOUT = 240
SIZE_MEMORY = range(4608, MEMORY_MB + 1, 64)
MEM_DRIFT = 640
MEASURE = r"""set -eu
bundle=$1 gguf=$2 threads=$3 ctx=$4 image=$5
work=$(mktemp -d "$HOME/.grader-measure.XXXXXX")
name="grader-$(basename "$work" | tr -cd 'A-Za-z0-9')"
trap 'docker rm -f "$name" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
trap 'exit 130' INT TERM HUP
chmod 0755 "$work"
tar="$bundle/quillo-$VERSION.tar"
tar -xf "$tar" -C "$work" "quillo-$VERSION/models/$gguf"
chmod -R a+rX "$work"
if ! docker image inspect "$image" >/dev/null 2>&1; then
    tar -xOf "$tar" "quillo-$VERSION/images/llama-cpp-server.tar" | docker load -q >/dev/null
fi
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
docker run -d --name "$name" --user 65534:65534 -p "127.0.0.1:$port:8080" -v "$work/quillo-$VERSION/models:/models:ro" \
    "$image" -m "/models/$gguf" -c "$ctx" -np 1 -t "$threads" --host 0.0.0.0 --port 8080 >/dev/null
i=0
until [ "$(curl -s --noproxy '*' -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/health")" = 200 ]; do
    i=$((i + 1))
    [ "$i" -lt 240 ] || { docker logs --tail 20 "$name" >&2; echo "server không lên" >&2; exit 1; }
    sleep 0.5
done
body() { printf '{"prompt":"%s","n_predict":%s,"ignore_eos":true,"cache_prompt":false,"temperature":0}' "$1" "$2"; }
p='Liệt kê nghĩa vụ bảo mật thông tin của các bên trong hợp đồng.'
curl -sf --noproxy '*' -m 120 "http://127.0.0.1:$port/completion" -d "$(body "$p" 8)" >/dev/null
for r in 1 2 3; do
    curl -sf --noproxy '*' -m 120 "http://127.0.0.1:$port/completion" -d "$(body "$p" 64)" > "$work/run-$r.json"
done
pid=$(docker inspect -f '{{.State.Pid}}' "$name")
hwm=$(awk '/^VmHWM:/ {print $2}' "/proc/$pid/status")
python3 - "$work" "$hwm" <<'PY'
import json, sys
runs = [json.load(open(f"{sys.argv[1]}/run-{r}.json"))["timings"] for r in (1, 2, 3)]
tps = sum(t["predicted_n"] for t in runs) / (sum(t["predicted_ms"] for t in runs) / 1000)
print(json.dumps({"tokens_per_s": tps, "peak_mem_mb": int(sys.argv[2]) / 1024}))
PY
"""
FACTS = ("nproc; awk '/^MemTotal:/ {printf \"%d\\n\", $2 / 1024}' /proc/meminfo; "
         "for d in /sys/devices/system/cpu/cpu[0-9]*/topology; do echo \"$(cat $d/physical_package_id):$(cat $d/core_id)\"; "
         "done | sort -u | wc -l")


def committed(repo: Path) -> dict:
    data = frontmatter(repo / SIZING_REPORT)
    problems = sizing_problems(data)
    assert not problems, f"{SIZING_REPORT}: " + "; ".join(problems)
    return data


def within(value: float, reference: float, bounds: tuple[float, float]) -> bool:
    return bounds[0] * reference <= value <= bounds[1] * reference


def test_m05_sizing_frontmatter(capstone):
    need_files(capstone, SIZING_REPORT)
    data = committed(capstone)
    assert data["site"] == SIZING_SITE, (f"{SIZING_REPORT}: site phải là {SIZING_SITE!r} (hồ sơ bộ chấm đo lại ở "
                                        f"test_m05_benchmark_reproduces), nhận {data['site']!r}")


def test_m05_benchmark_reproduces(capstone):
    need_files(capstone, *FILES)
    old = committed(capstone)
    release()
    budget = Budget()
    timings: dict[str, float] = {}
    with big_tmp() as tmp:
        work = Path(tmp)
        started = time.monotonic()
        build_bundle(capstone, "lab", work / "bundle", budget.cap(BUNDLE_TIMEOUT, "make bundle"))
        timings["bundle"] = time.monotonic() - started
        memory = random.choice(SIZE_MEMORY)
        with fdekit.vm(SIZING_SITE, memory_mb=memory) as m:
            m.put(work / "bundle", REMOTE_BUNDLE)
            timings["boot+copy"] = time.monotonic() - started - timings["bundle"]
            out = work / "sizing.md"
            fresh = vm_sh(m, f"docker image inspect {CPU_IMAGE} >/dev/null 2>&1 && echo có; date +%s", 30).stdout.split()
            assert fresh[0] != "có", f"VM mới không được có sẵn {CPU_IMAGE} (bộ chấm cần máy sạch)"
            since = fresh[-1]
            mark = time.monotonic()
            done = make_on(capstone, m, "size", budget.cap(SIZE_TIMEOUT, "make size"), f"SIZING={out}",
                           writable=[work])
            timings["make size"] = time.monotonic() - mark
            assert done.returncode == 0, f"make size thoát mã {done.returncode}\n{output(done)}"
            assert out.is_file(), f"make size SIZING={out} không ghi tệp đó"
            leftover = vm_sh(m, "docker ps -aq", 30).stdout.split()
            assert not leftover, f"make size để lại container trên máy: {leftover}"
            ran = vm_sh(m, f"docker image inspect {CPU_IMAGE} >/dev/null 2>&1 && echo có; "
                           f"docker events --since {since} --until $(date +%s) --filter event=start "
                           f"--filter image={CPU_IMAGE} --format '{{{{.Actor.Attributes.name}}}}'", 60).stdout.split()
            assert ran[:1] == ["có"], f"Sau make size máy vẫn chưa có {CPU_IMAGE}: benchmark không nạp image từ bundle"
            assert ran[1:], f"make size không khởi động container nào từ {CPU_IMAGE}: số đo không đến từ llama.cpp"
            new = frontmatter(out)
            problems = sizing_problems(new)
            assert not problems, "sizing.md do make size ghi: " + "; ".join(problems)

            cpus, mem_mb, cores = (int(x) for x in vm_sh(m, FACTS, 30).stdout.split())
            assert new["site"] == SIZING_SITE, f"site phải là {SIZING_SITE!r}, nhận {new['site']!r}"
            assert new["cpus"] == cpus, f"cpus {new['cpus']}, máy có {cpus} (nproc)"
            assert abs(new["mem_mb"] - mem_mb) <= 2, f"mem_mb {new['mem_mb']}, MemTotal của máy {mem_mb} MB"
            assert new["gpu"] is None, f"Máy {SIZING_SITE} không có GPU mà gpu = {new['gpu']!r}"
            assert new["model"] == sizing_model(mem_mb), f"model {new['model']} sai quy tắc với MemTotal {mem_mb} MB"
            assert new["threads"] <= cores, f"threads {new['threads']} > số core vật lý {cores}"

            mark = time.monotonic()
            args = shlex.join([REMOTE_BUNDLE, GGUF[new["model"]], str(new["threads"]), str(new["ctx"]), CPU_IMAGE])
            try:
                measured = m.ssh(f"VERSION={VERSION} sh -c {shlex.quote(MEASURE)} measure {args}",
                                 timeout=budget.cap(MEASURE_TIMEOUT, "bộ chấm đo lại"))
            except subprocess.TimeoutExpired:
                pytest.fail(f"Bộ chấm đo lại trong VM quá {MEASURE_TIMEOUT} s")
            timings["grader measure"] = time.monotonic() - mark
            assert measured.returncode == 0, f"Bộ chấm đo lại lỗi:\n{measured.stderr[-1500:]}"
            truth = json.loads(measured.stdout.strip().splitlines()[-1])
    print(f"RAM VM {memory} MB; thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in timings.items()))

    assert within(new["tokens_per_s"], truth["tokens_per_s"], TPS_RANGE), (
        f"make size đo {new['tokens_per_s']} tokens/s, bộ chấm đo lại {truth['tokens_per_s']:.1f} trên cùng máy "
        f"(cần trong {TPS_RANGE[0]}×–{TPS_RANGE[1]}×)")
    assert within(new["peak_mem_mb"], truth["peak_mem_mb"], PEAK_RANGE), (
        f"make size đo peak_mem_mb {new['peak_mem_mb']}, bộ chấm đo VmHWM {truth['peak_mem_mb']:.0f} MB "
        f"(cần trong {PEAK_RANGE[0]}×–{PEAK_RANGE[1]}×)")
    assert old["model"] == new["model"] and old["cpus"] == new["cpus"], (
        f"{SIZING_REPORT} (model {old['model']}, cpus {old['cpus']}) khác lần đo lại trên {SIZING_SITE} "
        f"{memory} MB (model {new['model']}, cpus {new['cpus']})")
    assert abs(old["mem_mb"] - new["mem_mb"]) <= MEM_DRIFT, (
        f"{SIZING_REPORT} ghi mem_mb {old['mem_mb']}, máy {SIZING_SITE} {memory} MB đo lại {new['mem_mb']}: "
        f"báo cáo phải đo trên {SIZING_SITE} {MEMORY_MB} MB")
    assert within(old["tokens_per_s"], new["tokens_per_s"], TPS_RANGE), (
        f"{SIZING_REPORT} ghi {old['tokens_per_s']} tokens/s, đo lại trên cùng hồ sơ được {new['tokens_per_s']} "
        f"(cần trong {TPS_RANGE[0]}×–{TPS_RANGE[1]}×): số trong báo cáo không tái lập được")


def test_m05_gpu_optional(capstone):
    with fdekit.require_pc() as pc:
        need_files(capstone, "sizing/benchmark.sh")
        script = (capstone / "sizing" / "benchmark.sh").read_text()
        info = pc.gpu()
        work = f"~/{pc.workdir}"
        put = pc.ssh(f"mkdir -p {work} && printf %s {shlex.quote(script)} > {work}/benchmark.sh")
        assert put.returncode == 0, f"Không chép được benchmark.sh lên PC:\n{put.stderr[-1000:]}"
        results = {}
        for mode in ("0", "1"):
            args = shlex.join([f"bundle={pc.workdir}", f"gpu={mode}", f"model=fde-models/{GGUF['llm-medium']}",
                               f"prefix={pc.workdir}"])
            try:
                done = pc.ssh(f"cd ~ && sh {work}/benchmark.sh {args}", timeout=PC_TIMEOUT)
            except subprocess.TimeoutExpired:
                pytest.fail(f"benchmark.sh gpu={mode} trên PC chạy quá {PC_TIMEOUT} s")
            left = pc.ssh(f"docker ps -aq --filter name={pc.workdir}").stdout.strip()
            assert done.returncode == 0, f"benchmark.sh gpu={mode} trên PC thoát mã {done.returncode}\n{output(done)}"
            assert not left, f"benchmark.sh gpu={mode} để lại container trên PC: {left}"
            try:
                results[mode] = yaml.safe_load(done.stdout)
            except yaml.YAMLError as error:
                pytest.fail(f"stdout của benchmark.sh gpu={mode} không phải YAML: {error}\n{done.stdout[-800:]}")
            assert isinstance(results[mode], dict) and "tokens_per_s" in results[mode], (
                f"stdout của benchmark.sh gpu={mode} phải là các trường frontmatter\n{done.stdout[-800:]}")
        assert results["1"].get("gpu") == info["name"], (
            f"gpu phải là {info['name']!r}, nhận {results['1'].get('gpu')!r}")
        cpu, gpu = results["0"]["tokens_per_s"], results["1"]["tokens_per_s"]
        numeric = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (cpu, gpu))
        assert numeric, f"tokens_per_s phải là số, nhận CPU {cpu!r}, GPU {gpu!r}"
        assert gpu > cpu, f"GPU {gpu} tokens/s không nhanh hơn CPU {cpu} tokens/s (llm-medium, -ngl 99)"
