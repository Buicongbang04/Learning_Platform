"""Hàm dùng chung cho bộ chấm capstone FDE (không phải test)."""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import pytest
import yaml

import fdekit
from testkit import ROOT, run_sandboxed

VERSION = "1.0.0"
RELEASE_NAME = f"quillo-{VERSION}.tar"
RELEASE_DIR = ROOT / "tracks" / "fde" / "product" / "dist"
RELEASE_TAR = RELEASE_DIR / RELEASE_NAME
COMPOSE_BIN = ROOT / "data" / "raw" / "fde-tools" / "docker-compose-v5.6.1" / "docker-compose-linux-x86_64"
COMPOSE_SHA256 = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
REQUIREMENTS = ROOT / "tracks" / "fde" / "product" / "REQUIREMENTS.yaml"
PORT = 18080
MEMORY_MB = 5120
REMOTE_BUNDLE = "/home/fde/bundle"
SERVICES = {"db", "llm", "embed", "api", "worker"}
BUNDLE_TIMEOUT = 120
INSTALL_TIMEOUT = 180
REINSTALL_TIMEOUT = 60
TAMPER_TIMEOUT = 60
VERIFY_TIMEOUT = 60
TEST_BUDGET = 270
FRONTMATTER = re.compile(r"^---\n([\s\S]*?)\n---\n")
HARDENED = "lawfirm-hardened"
HARDENED_INSTALL_TIMEOUT = 200
RESTART_WAIT = 60
LOGOUT_SECONDS = 10
QUILLO_UNIT = "quillo.service"
SIZING_REPORT = "reports/sizing.md"
SIZING_SITE = "lab-open"
SIZING_MODELS = ("llm-small", "llm-medium")
MEDIUM_MIN_MB = 6144
MIN_CTX = 2048
SIZE_TIMEOUT = 150
BUILD_RELEASE = (f"nice -n 15 uv run python tracks/fde/product/release.py build --version {VERSION} "
                 "--out tracks/fde/product/dist")


def need_files(repo: Path, *rels: str) -> None:
    missing = [rel for rel in rels if not (repo / rel).is_file()]
    if missing:
        pytest.fail(f"Repo {repo} còn thiếu: {', '.join(missing)} (xem đề milestone)")


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


@dataclass(frozen=True)
class Release:
    tar: Path
    sha256: str


@cache
def release() -> Release:
    """Bản phát hành quillo 1.0.0 và binary compose đã ghim; thiếu thì skip kèm lệnh."""
    if not RELEASE_TAR.is_file():
        pytest.skip(f"Chưa có bundle quillo. Dựng một lần (vài phút): {BUILD_RELEASE}")
    if not COMPOSE_BIN.is_file() or sha256(COMPOSE_BIN) != COMPOSE_SHA256:
        pytest.skip(f"Chưa có (hoặc sai sha256) binary compose đã ghim ở {COMPOSE_BIN.relative_to(ROOT)}; tải theo "
                    "phần '0. Cài đặt' của README module 03-airgapped-proxy")
    return Release(RELEASE_TAR, sha256(RELEASE_TAR))


def release_member(rel: str) -> bytes:
    with tarfile.open(release().tar) as tar:
        handle = tar.extractfile(f"quillo-{VERSION}/{rel}")
        assert handle is not None
        return handle.read()


def big_tmp() -> tempfile.TemporaryDirectory:
    """Thư mục tạm trên đĩa (không phải tmpfs /tmp): bundle ~1,1 GB. Sót lại khi pytest bị SIGKILL thì
    `python -m fdekit leftovers` báo và `python -m fdekit clean-tmp` dọn."""
    return fdekit.capstone_tmp()


class Budget:
    """Hạn chung của một test: mỗi bước dùng `min(giới hạn của bước, thời gian còn lại)`, nên installer treo làm test
    FAIL kèm thông báo rõ trước mốc 300 s app cắt test (SIGKILL không để lại thông báo nào)."""

    def __init__(self, seconds: float = TEST_BUDGET) -> None:
        self.seconds = seconds
        self.deadline = time.monotonic() + seconds

    def cap(self, limit: float, step: str) -> float:
        left = self.deadline - time.monotonic()
        if left < 5:
            pytest.fail(f"Test đã dùng hết ngân sách {self.seconds:.0f} s trước bước {step}")
        return min(limit, left)


def output(result: subprocess.CompletedProcess, limit: int = 2500) -> str:
    return f"stdout:\n{result.stdout[-limit:]}\nstderr:\n{result.stderr[-limit:]}"


def make(repo: Path, *args: str, writable: list[Path] | tuple = (), timeout: float = 60) -> subprocess.CompletedProcess:
    """`make -C <repo> args...` trong sandbox: repo chỉ đọc, chỉ ghi được `writable`."""
    cmd = ["make", "--no-print-directory", "-C", str(repo), *args]
    try:
        return run_sandboxed(cmd, writable=list(writable), cwd=repo, env={}, timeout=timeout, input="")
    except subprocess.TimeoutExpired:
        targets = " ".join(a for a in args if "=" not in a)
        pytest.fail(f"`make {targets}` chạy quá {timeout:.0f} s (giới hạn của bước này hoặc phần còn lại của ngân sách "
                    f"{TEST_BUDGET} s mỗi test; xem tiêu chí đạt của milestone)")


def bundle_vars(site: str, dest: Path, sha: str | None = None) -> list[str]:
    return [f"SITE={site}", f"BUNDLE_DIR={dest}", f"QUILLO_RELEASE_DIR={RELEASE_DIR}",
            f"QUILLO_RELEASE_SHA256={sha or release().sha256}", f"COMPOSE_BIN={COMPOSE_BIN}"]


def build_bundle(repo: Path, site: str, dest: Path, timeout: float = BUNDLE_TIMEOUT) -> subprocess.CompletedProcess:
    result = make(repo, "bundle", *bundle_vars(site, dest), writable=[dest.parent], timeout=timeout)
    assert result.returncode == 0, f"make bundle SITE={site} thoát mã {result.returncode}\n{output(result)}"
    assert (dest / "SHA256SUMS").is_file(), f"make bundle không tạo {dest}/SHA256SUMS"
    return result


def ssh_vars(m) -> list[str]:
    return [f"SSH={shlex.join(m.ssh_command())}", f"REMOTE_BUNDLE={REMOTE_BUNDLE}"]


def make_on(repo: Path, m, target: str, timeout: float, *extra: str, writable: list[Path] | tuple = ()
            ) -> subprocess.CompletedProcess:
    return make(repo, target, *ssh_vars(m), *extra, writable=writable, timeout=timeout)


def vm_sh(m, cmd: str, timeout: float = 60) -> subprocess.CompletedProcess:
    try:
        return m.ssh(cmd, timeout=timeout)
    except subprocess.TimeoutExpired:
        pytest.fail(f"Lệnh trong VM chạy quá {timeout:.0f} s: {cmd[:150]}")


def healthz(url: str, timeout: float = 60) -> dict:
    deadline = time.monotonic() + timeout
    last = "chưa có phản hồi"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                if response.status == 200:
                    return json.load(response)
        except urllib.error.HTTPError as error:
            last = f"HTTP {error.code}"
        except OSError as error:
            last = str(error)
        time.sleep(2)
    pytest.fail(f"{url} không trả 200 sau {timeout:.0f} s ({last})")


def quillo_containers(m, runtime: str = "docker") -> dict[str, dict]:
    """Container của project compose `quillo` trong VM: dịch vụ → id, image, trạng thái, StartedAt. `runtime` là
    `docker` hoặc `podman` (Podman rootless: chỉ thấy container của user `fde`)."""
    ids = vm_sh(m, f"{runtime} ps -aq --filter label=com.docker.compose.project=quillo", 30).stdout.split()
    if not ids:
        return {}
    fmt = ('{{index .Config.Labels "com.docker.compose.service"}}|{{.Id}}|{{.Config.Image}}|{{.State.Status}}|'
           '{{.State.StartedAt}}')
    raw = vm_sh(m, f"{runtime} inspect -f {shlex.quote(fmt)} {' '.join(ids)}", 30).stdout
    found = {}
    for line in raw.strip().splitlines():
        service, cid, image, status, started = line.split("|")
        found[service] = {"id": cid, "image": image, "status": status, "started": started}
    return found


def frontmatter(path: Path) -> dict:
    match = FRONTMATTER.match(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    if not match:
        pytest.fail(f"{path.name} phải mở đầu bằng frontmatter YAML giữa hai dòng '---'")
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        pytest.fail(f"Frontmatter của {path.name} không phải YAML hợp lệ: {error}")
    if not isinstance(data, dict):
        pytest.fail(f"Frontmatter của {path.name} phải là một mapping YAML")
    return data


def read_sums(path: Path) -> dict[str, str]:
    sums = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        assert match, f"SHA256SUMS dòng {n} không đúng định dạng sha256sum: {line!r}"
        sums[match.group(2).removeprefix("./")] = match.group(1)
    return sums


def sizing_model(mem_mb: int) -> str:
    """Quy tắc chọn model của M05 theo RAM máy (`MemTotal`, MB)."""
    return "llm-medium" if mem_mb >= MEDIUM_MIN_MB else "llm-small"


def sizing_problems(data: dict) -> list[str]:
    """Các lỗi của frontmatter `reports/sizing.md` theo đề M05 (rỗng là đạt)."""
    def integer(value) -> bool:
        return isinstance(value, int) and not isinstance(value, bool)

    def number(value) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    problems = []
    missing = [key for key in ("site", "cpus", "mem_mb", "gpu", "model", "threads", "ctx", "tokens_per_s",
                               "peak_mem_mb") if key not in data]
    if missing:
        return [f"thiếu trường {', '.join(missing)}"]
    if not isinstance(data["site"], str) or not data["site"].strip():
        problems.append(f"site phải là tên hồ sơ (chuỗi), nhận {data['site']!r}")
    if not integer(data["cpus"]) or data["cpus"] < 1:
        problems.append(f"cpus phải là số nguyên ≥ 1, nhận {data['cpus']!r}")
    if not integer(data["mem_mb"]) or data["mem_mb"] < 512:
        problems.append(f"mem_mb phải là số nguyên MB (MemTotal), nhận {data['mem_mb']!r}")
    if data["gpu"] is not None and (not isinstance(data["gpu"], str) or not data["gpu"].strip()):
        problems.append(f"gpu phải là null hoặc tên GPU, nhận {data['gpu']!r}")
    if data["model"] not in SIZING_MODELS:
        problems.append(f"model phải là một trong {SIZING_MODELS}, nhận {data['model']!r}")
    elif integer(data["mem_mb"]) and data["model"] != sizing_model(data["mem_mb"]):
        problems.append(f"mem_mb {data['mem_mb']} thì theo quy tắc của đề model phải là {sizing_model(data['mem_mb'])}, "
                        f"nhận {data['model']}")
    if not integer(data["threads"]) or data["threads"] < 1 or (integer(data["cpus"]) and data["threads"] > data["cpus"]):
        problems.append(f"threads phải là số nguyên trong 1..cpus, nhận {data['threads']!r}")
    if not integer(data["ctx"]) or data["ctx"] < MIN_CTX:
        problems.append(f"ctx phải là số nguyên ≥ {MIN_CTX}, nhận {data['ctx']!r}")
    if not number(data["tokens_per_s"]) or data["tokens_per_s"] <= 0:
        problems.append(f"tokens_per_s phải là số đo > 0, nhận {data['tokens_per_s']!r}")
    if not number(data["peak_mem_mb"]) or data["peak_mem_mb"] <= 0:
        problems.append(f"peak_mem_mb phải là số đo > 0, nhận {data['peak_mem_mb']!r}")
    elif integer(data["mem_mb"]) and data["peak_mem_mb"] >= data["mem_mb"]:
        problems.append(f"peak_mem_mb {data['peak_mem_mb']} không thể ≥ mem_mb {data['mem_mb']}")
    return problems
