"""Hàm dùng chung cho bộ chấm capstone FDE (không phải test)."""

from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import re
import secrets
import shlex
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import ExitStack
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import pytest
import yaml

import fdekit
from testkit import ROOT, SAFE_GIT_CONFIG, run_sandboxed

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
INSURER = "insurer"
M16_SNAPSHOT = "capstone-m16"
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
PROD = "lawfirm-prod"
NAMESPACE = "quillo"
RELEASE = "quillo"
DEPLOY_TIMEOUT = 180
CONNECTOR_TIMEOUT = 120
INGEST_WAIT = 120
M06_SNAPSHOT = "capstone-m06"
IDP_REQUEST = "integration/idp-request.json"
LOCAL_REDIRECT = re.compile(r"^http://(localhost|127\.0\.0\.1)(:[0-9]+)?/")
IDP_CHANGES = {"add-protocol-mapper", "add-default-client-scope", "set-redirect-uris"}
IDP_MAPPERS = {"oidc-group-membership-mapper", "oidc-usermodel-attribute-mapper", "oidc-usermodel-property-mapper",
               "oidc-usermodel-realm-role-mapper", "oidc-usermodel-client-role-mapper", "oidc-audience-mapper"}
CUAD_JSON = ROOT / "data" / "raw" / "cuad" / "CUAD_v1" / "CUAD_v1.json"
CUAD_DOWNLOAD = "uv run python data/download_dataset.py cuad"
COMPONENT = "app.kubernetes.io/component"
INGRESS_M06 = {"db": {"api", "worker"}, "llm": {"api"}, "embed": {"api", "worker"}}
INGRESS_M07 = {"db": {"api", "worker", "connector"}, "llm": {"api"}, "embed": {"api", "worker"}}
NS_STATE = ("kubectl get networkpolicy default-deny -o jsonpath='{.spec}'; echo; "
            "kubectl get resourcequota -o jsonpath='{range .items[*]}{.metadata.name}={.spec}{\"\\n\"}{end}'; "
            "kubectl get limitrange -o jsonpath='{range .items[*]}{.metadata.name}={.spec}{\"\\n\"}{end}'; "
            "kubectl get namespace quillo -o jsonpath='{.metadata.labels}'")
WORKLOADS = (("deployment", "quillo-api"), ("deployment", "quillo-worker"), ("deployment", "quillo-llm"),
             ("deployment", "quillo-embed"), ("statefulset", "quillo-db"))


def secret_forms(secret: str) -> list[str]:
    """Secret thô và base64 của nó ở cả ba cách căn lề (phần giữa không phụ thuộc byte đứng trước hay sau)."""
    raw = secret.encode()
    forms = [secret]
    for shift in range(3):
        encoded = base64.b64encode(b"\0" * shift + raw).decode()
        forms.append(encoded[-(-4 * shift // 3):4 * (shift + len(raw)) // 3])
    return forms


def need_files(repo: Path, *rels: str) -> None:
    missing = [rel for rel in rels if not (repo / rel).is_file()]
    if missing:
        pytest.fail(f"Repo {repo} còn thiếu: {', '.join(missing)} (xem đề milestone)")


def number(value) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def show(value) -> str:
    text = repr(value)
    return text if len(text) <= 40 else text[:37] + "..."


def repo_file(capstone: Path, rel, where: str) -> Path:
    assert isinstance(rel, str) and rel.strip() and "\0" not in rel, f"{where}: cần đường dẫn tệp tương đối trong repo"
    assert not Path(rel).is_absolute(), f"{where}: {rel!r} phải là đường dẫn tương đối tính từ gốc repo"
    problem = None
    try:
        root = capstone.resolve()
        path = (root / rel).resolve()
        inside = path == root or root in path.parents
        exists = inside and path.is_file()
    except (OSError, RuntimeError) as error:
        problem = str(error)
    if problem:
        pytest.fail(f"{where}: không đọc được đường dẫn {rel!r}: {problem}", pytrace=False)
    assert inside, f"{where}: {rel!r} trỏ ra ngoài repo"
    assert exists, f"{where}: repo không có tệp {rel}"
    return path


def lookup(data, dotted: str):
    for part in dotted.split("."):
        if not isinstance(data, dict) or part not in data:
            return None, False
        data = data[part]
    return data, True


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


@dataclass(frozen=True)
class Release:
    tar: Path
    sha256: str


@cache
def learner_git(repo: Path, *args: str, timeout: float = 60) -> subprocess.CompletedProcess:
    """git trên repo của người học, chạy ngoài sandbox nên phải chặn mọi đường repo chạy mã: không hook, không fsmonitor
    (`SAFE_GIT_CONFIG`), không đọc cấu hình global/system của máy, env dựng từ đầu (không biến `GIT_*` nào lọt vào)."""
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
           "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    return subprocess.run(["git", *SAFE_GIT_CONFIG, "-C", str(repo), *args], capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL, env=env)


def repo_files(repo: Path) -> list[str]:
    """Tệp của repo (đã commit hoặc chưa bị .gitignore chặn)."""
    listed = learner_git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed.returncode != 0:
        pytest.fail(f"{repo} chưa phải repo git (M00): {listed.stderr.strip()}")
    return sorted(name for name in listed.stdout.split("\0") if name)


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

    def remaining(self) -> float:
        return self.deadline - time.monotonic()

    def cap(self, limit: float, step: str) -> float:
        left = self.deadline - time.monotonic()
        if left < 5:
            pytest.fail(f"Test đã dùng hết ngân sách {self.seconds:.0f} s trước bước {step}")
        return min(limit, left)


def output(result: subprocess.CompletedProcess, limit: int = 2500) -> str:
    return f"stdout:\n{result.stdout[-limit:]}\nstderr:\n{result.stderr[-limit:]}"


def make(repo: Path, *args: str, writable: list[Path] | tuple = (), timeout: float = 60,
         readonly: list[Path] | tuple = ()) -> subprocess.CompletedProcess:
    """`make -C <repo> args...` trong sandbox: repo chỉ đọc, chỉ ghi được `writable`; `readonly` là thư mục cần nhìn
    thấy mà sandbox che (dưới /tmp)."""
    cmd = ["make", "--no-print-directory", "-C", str(repo), *args]
    try:
        return run_sandboxed(cmd, writable=list(writable), cwd=repo, env={}, timeout=timeout, input="",
                             readonly=list(readonly))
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


def make_on(repo: Path, m, target: str, timeout: float, *extra: str, writable: list[Path] | tuple = (),
            readonly: list[Path] | tuple = ()) -> subprocess.CompletedProcess:
    return make(repo, target, *ssh_vars(m), *extra, writable=writable, timeout=timeout, readonly=readonly)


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


def kubectl(m, args: str, timeout: float = 60) -> subprocess.CompletedProcess:
    """`kubectl -n quillo <args>` bằng kubeconfig của `fde` trong VM (`args` đã quote)."""
    return vm_sh(m, f"kubectl -n {NAMESPACE} {args}", timeout)


def kjson(m, args: str, timeout: float = 60) -> dict:
    result = kubectl(m, f"{args} -o json", timeout)
    if result.returncode != 0:
        pytest.fail(f"kubectl {args} lỗi: {result.stderr[-800:]}")
    return json.loads(result.stdout)


def k8s_diagnostics(m) -> str:
    out = kubectl(m, "get pods -o wide; kubectl -n quillo get events --sort-by=.lastTimestamp | tail -n 15", 60)
    return f"--- namespace {NAMESPACE} ---\n{out.stdout[-3000:]}{out.stderr[-500:]}"


def registry_tags(site, repo: str) -> list[str]:
    try:
        with urllib.request.urlopen(f"http://{site.registry_host}/v2/{repo}/tags/list", timeout=10) as response:
            return json.load(response).get("tags") or []
    except (urllib.error.HTTPError, urllib.error.URLError):
        return []


def wait_workloads(m, timeout: float) -> None:
    deadline = time.monotonic() + timeout
    pending = list(WORKLOADS)
    while pending and time.monotonic() < deadline:
        still = []
        for kind, name in pending:
            raw = kubectl(m, f"get {kind} {name} -o json 2>/dev/null", 30).stdout
            state = json.loads(raw).get("status", {}) if raw.strip() else {}
            if not state.get("availableReplicas" if kind == "deployment" else "readyReplicas"):
                still.append((kind, name))
        pending = still
        if pending:
            time.sleep(3)
    if pending:
        pytest.fail(f"Sau {timeout:.0f} s vẫn chưa sẵn sàng: {pending}\n{k8s_diagnostics(m)}")


def port_forward(m, port: int = PORT) -> None:
    """`kubectl port-forward svc/quillo-api <port>:8080` chạy nền trong VM, nghe 0.0.0.0 để cổng forward của QEMU tới
    được; gọi lại thì dừng bản cũ (pod api có thể đã đổi sau khi deploy)."""
    stop = vm_sh(m, "pkill -u fde -f '^kubectl .*port-forward .*svc/quillo-api' && sleep 1; true", 30)
    assert stop.returncode == 0, stop.stderr
    started = vm_sh(m, f"setsid nohup kubectl -n {NAMESPACE} port-forward --address 0.0.0.0 svc/quillo-api {port}:8080 "
                       ">/tmp/grader-pf.log 2>&1 </dev/null & sleep 3; cat /tmp/grader-pf.log", 30)
    if "Forwarding" not in started.stdout:
        pytest.fail(f"kubectl port-forward svc/quillo-api không chạy: {started.stdout}{started.stderr}\n"
                    f"{k8s_diagnostics(m)}")


def admin_token(m) -> str:
    """Token quản trị lấy từ Secret mà Deployment quillo-api tham chiếu cho QUILLO_ADMIN_TOKEN."""
    api = kjson(m, "get deployment quillo-api")
    pod = api["spec"]["template"]["spec"]
    container = next((c for c in pod["containers"] if c.get("name") == "api"), pod["containers"][0])
    env = container.get("env", [])
    ref = next((e["valueFrom"]["secretKeyRef"] for e in env if e.get("name") == "QUILLO_ADMIN_TOKEN"
                and "secretKeyRef" in e.get("valueFrom", {})), None)
    assert ref, "Deployment quillo-api phải lấy QUILLO_ADMIN_TOKEN từ một Secret"
    data = kjson(m, f"get secret {shlex.quote(ref['name'])}").get("data", {}).get(ref["key"], "")
    token = base64.b64decode(data).decode() if data else ""
    assert len(token) >= 16, f"Secret {ref['name']} không có {ref['key']} hợp lệ"
    return token


def parse_idp_request(path: Path) -> list[dict]:
    """Đọc và kiểm `integration/idp-request.json` theo đúng quy định của IT khách (đề M07)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        pytest.fail(f"{path.name} không phải JSON hợp lệ: {error}")
    if not isinstance(data, dict) or data.get("client") != "quillo" or not isinstance(data.get("changes"), list):
        pytest.fail(f"{path.name}: cần object có \"client\": \"quillo\" và mảng \"changes\"")
    changes = data["changes"]
    if len(changes) > 5:
        pytest.fail(f"{path.name}: tối đa 5 thay đổi, có {len(changes)}")
    for i, change in enumerate(changes):
        where = f"{path.name}: changes[{i}]"
        if not isinstance(change, dict) or change.get("type") not in IDP_CHANGES:
            pytest.fail(f"{where}: \"type\" phải thuộc {sorted(IDP_CHANGES)}")
        if not str(change.get("why", "")).strip():
            pytest.fail(f"{where}: thiếu \"why\" (IT không áp thay đổi không có lý do)")
        if change["type"] == "add-protocol-mapper":
            mapper = change.get("mapper")
            if not isinstance(mapper, dict) or mapper.get("protocol") != "openid-connect" \
                    or not isinstance(mapper.get("protocolMapper"), str) or not isinstance(mapper.get("name"), str) \
                    or not all(isinstance(v, str) for v in (mapper.get("config") or {}).values()):
                pytest.fail(f"{where}: \"mapper\" phải là ProtocolMapperRepresentation openid-connect "
                            "(name, protocol, protocolMapper, config chỉ gồm chuỗi)")
            if mapper["protocolMapper"] not in IDP_MAPPERS:
                pytest.fail(f"{where}: IT chỉ nhận protocolMapper thuộc {sorted(IDP_MAPPERS)} (không mapper chạy script, "
                            f"không claim gán cứng), nhận {mapper['protocolMapper']!r}")
        elif change["type"] == "add-default-client-scope" and not isinstance(change.get("scope"), str):
            pytest.fail(f"{where}: cần \"scope\" là tên client scope")
        elif change["type"] == "set-redirect-uris":
            uris = change.get("uris")
            if not isinstance(uris, list) or not uris or not all(isinstance(u, str) for u in uris):
                pytest.fail(f"{where}: cần \"uris\" là mảng chuỗi không rỗng")
            if any("*" in u or not re.match(r"^https?://[^/?#]+/", u) for u in uris):
                pytest.fail(f"{where}: IT không nhận redirect URI có ký tự đại diện '*' hay URI không đầy đủ "
                            f"(scheme://host/đường dẫn): {uris}")
            plain = [u for u in uris if u.startswith("http://") and not LOCAL_REDIRECT.match(u)]
            if plain:
                pytest.fail(f"{where}: IT chỉ nhận redirect URI https (http chỉ cho localhost/127.0.0.1): {plain}")
    return changes


def keycloak_client_admin(site) -> tuple[str, str, dict]:
    """(URL admin của realm, URL admin của client `quillo`, header Authorization) bằng tài khoản admin của Keycloak."""
    import requests

    login = requests.post(f"{site.keycloak_host}/realms/master/protocol/openid-connect/token",
                          data={"grant_type": "password", "client_id": "admin-cli", "username": site.keycloak_admin[0],
                                "password": site.keycloak_admin[1]}, timeout=30)
    login.raise_for_status()
    auth = {"Authorization": f"Bearer {login.json()['access_token']}"}
    base = f"{site.keycloak_host}/admin/realms/{fdekit.KEYCLOAK_REALM}"
    [client] = requests.get(f"{base}/clients", params={"clientId": "quillo"}, headers=auth, timeout=30).json()
    return base, f"{base}/clients/{client['id']}", auth


def set_client_secret(site, secret: str) -> None:
    """Đóng vai IT khách: đặt client secret mới cho client `quillo` trong Keycloak (secret cũ hết hiệu lực ngay)."""
    import requests

    _, url, auth = keycloak_client_admin(site)
    current = requests.get(url, headers=auth, timeout=30).json()
    done = requests.put(url, headers=auth, json=current | {"secret": secret}, timeout=30)
    if done.status_code not in (200, 204):
        pytest.fail(f"IT không đặt được client secret mới trong Keycloak: {done.status_code} {done.text[:300]}")


def apply_idp_request(site, changes: list[dict]) -> None:
    """Đóng vai IT khách: áp từng thay đổi lên client `quillo` qua admin REST API của Keycloak."""
    import requests

    base, url, auth = keycloak_client_admin(site)
    for i, change in enumerate(changes):
        if change["type"] == "add-protocol-mapper":
            done = requests.post(f"{url}/protocol-mappers/models", headers=auth, json=change["mapper"], timeout=30)
        elif change["type"] == "add-default-client-scope":
            scopes = requests.get(f"{base}/client-scopes", headers=auth, timeout=30).json()
            found = [s for s in scopes if s.get("name") == change["scope"]]
            if not found:
                pytest.fail(f"IT không áp được changes[{i}]: realm không có client scope {change['scope']!r}")
            done = requests.put(f"{url}/default-client-scopes/{found[0]['id']}", headers=auth, timeout=30)
        else:
            current = requests.get(url, headers=auth, timeout=30).json()
            done = requests.put(url, headers=auth, json=current | {"redirectUris": change["uris"]}, timeout=30)
        if done.status_code not in (200, 201, 204):
            pytest.fail(f"IT không áp được changes[{i}] ({change['type']}): Keycloak trả {done.status_code} "
                        f"{done.text[:300]}")


@cache
def cuad_texts() -> dict[str, str]:
    """Văn bản hợp đồng CUAD v1 theo `title`; chưa tải CUAD thì skip kèm lệnh."""
    if not CUAD_JSON.is_file():
        pytest.skip(f"Chưa có CUAD ({CUAD_JSON.relative_to(ROOT)}). Tải: {CUAD_DOWNLOAD}")
    data = json.loads(CUAD_JSON.read_text(encoding="utf-8"))["data"]
    return {entry["title"]: entry["paragraphs"][0]["context"] for entry in data}


def release_pods(m) -> list[dict]:
    pods = kjson(m, f"get pods -l app.kubernetes.io/instance={RELEASE}")["items"]
    return [p for p in pods if p["metadata"]["labels"].get(COMPONENT) != "probe"]


def selects(selector: dict, labels: dict) -> bool:
    if any(labels.get(k) != v for k, v in (selector.get("matchLabels") or {}).items()):
        return False
    for expr in selector.get("matchExpressions") or []:
        key, op, values = expr["key"], expr["operator"], expr.get("values") or []
        if (op == "In" and labels.get(key) not in values) or (op == "NotIn" and labels.get(key) in values) \
                or (op == "Exists" and key not in labels) or (op == "DoesNotExist" and key in labels):
            return False
    return True


def pinned_components(selector: dict) -> set[str] | None:
    """Tập thành phần mà podSelector chọn, khi nó ghim nhãn component (matchLabels hoặc `In`); không ghim thì None."""
    sets = []
    if COMPONENT in (selector.get("matchLabels") or {}):
        sets.append({selector["matchLabels"][COMPONENT]})
    for expr in selector.get("matchExpressions") or []:
        if expr.get("key") == COMPONENT and expr.get("operator") == "In":
            sets.append(set(expr.get("values") or []))
    if not sets:
        return None
    return set.intersection(*sets)


def ingress_problems(m, allowed: dict[str, set[str]]) -> list[str]:
    """Luật ingress của mọi NetworkPolicy chọn pod db/llm/embed: mỗi luật phải có `from`, mỗi nguồn chỉ là podSelector
    ghim nhãn component (matchLabels hoặc `In`), và tập nguồn cộng lại nằm trong `allowed` của đích."""
    pods = {c: p for p in release_pods(m) if (c := p["metadata"]["labels"].get(COMPONENT)) in allowed}
    found = []
    sources: dict[str, set[str]] = {target: set() for target in allowed}
    for policy in kjson(m, "get networkpolicy")["items"]:
        name, spec = policy["metadata"]["name"], policy["spec"]
        targets = [c for c, p in pods.items() if selects(spec.get("podSelector") or {}, p["metadata"]["labels"])]
        if not targets:
            continue
        for rule in spec.get("ingress") or []:
            peers = rule.get("from")
            if not peers:
                found.append(f"{name}: luật ingress không có 'from' mở {targets} cho mọi nguồn")
            for peer in peers or []:
                if set(peer) != {"podSelector"}:
                    found.append(f"{name}: ingress của {targets} có nguồn {sorted(peer)} (chỉ được podSelector)")
                    continue
                components = pinned_components(peer["podSelector"] or {})
                if components is None:
                    found.append(f"{name}: nguồn {peer['podSelector']} của {targets} không ghim nhãn {COMPONENT} "
                                 "(matchLabels hoặc In)")
                    continue
                for target in targets:
                    sources[target] |= components
    for target, got in sources.items():
        extra = got - allowed[target]
        if extra:
            found.append(f"{target} nhận kết nối từ thành phần {sorted(extra)}; chỉ được {sorted(allowed[target])}")
    return found


M07_SNAPSHOT = "capstone-m07"
SCENE_FILE = ROOT / "tracks" / "fde" / "capstone" / "solutions" / "m09_scene.py"
NEW_VERSION = "1.1.0"
QA_GROUPS = {"legal": "legal/", "finance": "finance/"}
AGENT = "it-backup-agent"
AGENT_IMAGE = "rancher/mirrored-library-busybox:1.37.0"
READY_WAIT = 150
CHUNK_SIZE, CHUNK_OVERLAP = 1000, 150
UNITS = {"Ki": 2 ** 10, "Mi": 2 ** 20, "Gi": 2 ** 30, "Ti": 2 ** 40, "k": 1e3, "M": 1e6, "G": 1e9, "m": 1e-3}


@cache
def release_for(version: str) -> Release:
    """Bản phát hành quillo `version` đã dựng trong `tracks/fde/product/dist`; thiếu thì skip kèm lệnh."""
    if version == VERSION:
        return release()
    tar = RELEASE_DIR / f"quillo-{version}.tar"
    if not tar.is_file():
        pytest.skip(f"Chưa có bundle quillo {version}. Dựng một lần (vài phút): nice -n 15 uv run python "
                    f"tracks/fde/product/release.py build --version {version} --out tracks/fde/product/dist")
    return Release(tar, sha256(tar))


def bundle_version_vars(site: str, dest: Path, version: str) -> list[str]:
    return [*bundle_vars(site, dest, release_for(version).sha256), f"VERSION={version}"]


def quantity(text) -> float:
    text = str(text)
    for suffix in sorted(UNITS, key=len, reverse=True):
        if text.endswith(suffix):
            return float(text[: -len(suffix)]) * UNITS[suffix]
    return float(text)


def chunk_offsets(text: str) -> list[tuple[int, int]]:
    """Vị trí `[start, end)` của từng đoạn khi quillo cắt `text` (cùng thuật toán với `quillo.ingest.chunk`)."""
    spans = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    words = [text[a:b] for a, b in spans]
    out: list[tuple[int, int]] = []
    start = 0
    while start < len(words):
        end, length = start, 0
        while end < len(words) and length + len(words[end]) + (end > start) <= CHUNK_SIZE:
            length += len(words[end]) + (end > start)
            end += 1
        end = max(end, start + 1)
        out.append((spans[start][0], spans[end - 1][1]))
        if end >= len(words):
            break
        back, kept = end, 0
        while back > start + 1 and kept + len(words[back - 1]) + 1 <= CHUNK_OVERLAP:
            back -= 1
            kept += len(words[back]) + 1
        start = back
    return out


def vm_stdin(m, cmd: str, data: str, timeout: float = 60) -> subprocess.CompletedProcess:
    try:
        return subprocess.run([*m.ssh_command(), cmd], input=data, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        pytest.fail(f"Lệnh trong VM chạy quá {timeout:.0f} s: {cmd[:150]}")


def wait_fresh(m, timeout: float) -> None:
    """Chờ mọi pod đang chạy của release `Ready` với container khởi động sau lần boot này (status trong snapshot là của
    lần tắt máy, `availableReplicas` cũ vẫn còn); một hạn chung cho cả việc chờ."""
    deadline = time.monotonic() + timeout
    wait_workloads(m, timeout)
    boot = vm_sh(m, "date -u -d \"$(uptime -s)\" +%Y-%m-%dT%H:%M:%SZ", 30).stdout.strip()
    stale = ["chưa kiểm"]
    while time.monotonic() < deadline:
        stale = []
        for pod in kjson(m, f"get pods -l app.kubernetes.io/instance={RELEASE}")["items"]:
            status = pod.get("status", {})
            if status.get("phase") in ("Succeeded", "Failed"):
                continue
            ready = any(c["type"] == "Ready" and c["status"] == "True" for c in status.get("conditions", []))
            fresh = all((c.get("state", {}).get("running") or {}).get("startedAt", "") >= boot
                        for c in status.get("containerStatuses", []))
            if not (ready and fresh):
                stale.append(pod["metadata"]["name"])
        if not stale:
            return
        time.sleep(3)
    pytest.fail(f"Sau {timeout:.0f} s quillo của snapshot chưa sẵn sàng lại: {stale}\n{k8s_diagnostics(m)}")


def load_snapshot(name: str):
    import importlib.util

    source = fdekit.DERIVED[name].source
    spec = importlib.util.spec_from_file_location(f"fde_snapshot_{name.replace('-', '_')}", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def agent_manifest(request: str, limit: str) -> str:
    labels = {"app.kubernetes.io/name": AGENT, "app.kubernetes.io/managed-by": "it-ops"}
    return json.dumps({
        "apiVersion": "apps/v1", "kind": "Deployment", "metadata": {"name": AGENT, "labels": labels},
        "spec": {"replicas": 1, "selector": {"matchLabels": {"app.kubernetes.io/name": AGENT}},
                 "template": {"metadata": {"labels": labels}, "spec": {
                     "automountServiceAccountToken": False, "terminationGracePeriodSeconds": 0,
                     "securityContext": {"runAsNonRoot": True, "runAsUser": 65534, "runAsGroup": 65534,
                                         "seccompProfile": {"type": "RuntimeDefault"}},
                     "containers": [{
                         "name": "agent", "image": AGENT_IMAGE, "imagePullPolicy": "IfNotPresent",
                         "command": ["sh", "-c", "echo 'backup-agent 4.2.1 idle, next window 02:00'; "
                                                 "exec sleep 2147483647"],
                         "securityContext": {"allowPrivilegeEscalation": False, "capabilities": {"drop": ["ALL"]}},
                         "resources": {"requests": {"cpu": "10m", "memory": request},
                                       "limits": {"cpu": "100m", "memory": limit}}}]}}}})


class Production:
    """Máy `lawfirm-prod` (snapshot `capstone-m07`, quillo 1.0.0 có SSO + ACL + 6 hợp đồng của share) cùng Keycloak và
    file share của khách, dựng **một lần** cho cả milestone ở test đầu cần nó, đúng như production hôm nay:

    - Secret `quillo-oidc`, `quillo-connector-smb` mang giá trị của lần chạy này (IT đã xoay); CronJob vẫn suspend;
    - IT đã áp lại `integration/idp-request.json` của bạn và cấp hai tài khoản nghiệm thu (nhóm `legal`, `finance`) với
      mật khẩu sinh ngẫu nhiên mỗi lần chạy;
    - workload `it-backup-agent` của IT chạy trong namespace (IT quản, bạn không được sửa/xoá);
    - `SECRETS_DIR` (ngoài repo, 0700) có `oidc-client-secret`, `smb-password`, `acceptance-users.json` (0600)."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.failed = ""
        self.timings: dict[str, float] = {}
        self.secrets_dir: Path | None = None
        self.tmp: Path | None = None
        self.api = ""
        self.admin = ""
        self.users: list[dict] = []
        self.planted: list[str] = []
        self.outputs: list[str] = []
        self.ns_state = ""
        self.agent = ""
        self.snapshot = None
        self.share: dict[str, bytes] = {}
        self.stage: dict = {}

    def ready(self, budget: Budget, need: tuple[str, ...]) -> "Production":
        try:
            return self._ready(budget, need)
        except pytest.skip.Exception:
            self.failed = ""
            raise

    def _ready(self, budget: Budget, need: tuple[str, ...]) -> "Production":
        if self.failed:
            pytest.fail(f"Môi trường production chưa dựng được ở test trước: {self.failed}")
        if self.site is not None:
            return self
        need_files(self.repo, *need)
        changes = parse_idp_request(self.repo / IDP_REQUEST)
        release()
        cuad = cuad_texts()
        base = fdekit.derived(M07_SNAPSHOT)
        self.snapshot = load_snapshot(M07_SNAPSHOT)
        self.failed = "dựng môi trường lỗi (xem test đầu tiên của milestone)"
        started = time.monotonic()
        self.tmp = Path(self.stack.enter_context(big_tmp()))
        site = self.stack.enter_context(fdekit.customer_site(PROD, memory_mb=MEMORY_MB, forwards=(PORT,), base=base,
                                                             extra_services=("keycloak", "fileshare")))
        self.site = site
        m = site.vm
        self.timings["boot"] = time.monotonic() - started
        budget.cap(READY_WAIT, "boot máy khách")
        self.share = self.snapshot.share_files(cuad)
        self.snapshot.write_share(site.fileshare_dir, self.share)
        mark = time.monotonic()
        wait_fresh(m, budget.cap(READY_WAIT, "chờ quillo của snapshot sẵn sàng"))
        self.timings["ready"] = time.monotonic() - mark
        mark = time.monotonic()
        client_secret, smb_password = site.keycloak_client[1], site.fileshare_creds[1]
        secrets_list = {"apiVersion": "v1", "kind": "List", "items": [
            {"apiVersion": "v1", "kind": "Secret", "type": "Opaque", "metadata": {"name": name},
             "data": {key: base64.b64encode(value.encode()).decode()}}
            for name, key, value in (("quillo-oidc", "client-secret", client_secret),
                                     ("quillo-connector-smb", "password", smb_password))]}
        done = vm_stdin(m, f"kubectl -n {NAMESPACE} apply --server-side --field-manager=fde-deploy --force-conflicts "
                           "-f -", json.dumps(secrets_list), budget.cap(60, "cập nhật Secret"))
        assert done.returncode == 0, f"Không cập nhật được Secret của lần chạy: {done.stderr[-300:]}"
        budget.cap(60, "IT áp integration/idp-request.json")
        apply_idp_request(site, changes)
        self.users = self.make_users(budget)
        self.agent = self.start_agent(budget)
        self.ns_state = vm_sh(m, NS_STATE, 60).stdout
        self.secrets_dir = self.tmp / "secrets"
        self.secrets_dir.mkdir(mode=0o700)
        for name, value in (("oidc-client-secret", client_secret), ("smb-password", smb_password),
                            ("acceptance-users.json", json.dumps(self.users))):
            (self.secrets_dir / name).write_text(value)
            (self.secrets_dir / name).chmod(0o600)
        self.planted = [client_secret, smb_password, *(u["password"] for u in self.users)]
        self.timings["scene"] = time.monotonic() - mark
        self.forward()
        self.check_groups()
        self.failed = ""
        return self

    def check_groups(self) -> None:
        """Quillo của snapshot chạy values tham chiếu M07 (claim `groups`, ACL `legal:legal/,finance:finance/`) cho tới
        lần upgrade của người học, nên `integration/idp-request.json` IT vừa áp phải cho token có nhóm mà quillo đọc
        được; không thì mọi kiểm tra ACL sau đó sai vì môi trường, không phải vì bài."""
        import requests

        for user in self.users:
            try:
                token = fdekit.keycloak_token(self.site, user["user"], user["password"])
                me = requests.get(f"{self.api}/api/me", headers={"Authorization": f"Bearer {token}"}, timeout=30)
                groups = me.json().get("groups") if me.status_code == 200 else None
                problem = "" if groups else f"/api/me trả {me.status_code}, nhóm {groups!r}"
            except (requests.RequestException, ValueError) as error:
                problem = f"không lấy được token hay /api/me: {error}"
            if problem:
                self.failed = (f"Tài khoản nghiệm thu {user['user']} (nhóm Keycloak {user['folders'][0].rstrip('/')}): "
                               f"{problem}. Quillo của production chạy values tham chiếu M07 (oidc.groupsClaim "
                               "'groups', acl 'legal:legal/,finance:finance/') cho tới khi bạn upgrade bằng values của "
                               f"mình, nên mapper trong {IDP_REQUEST} (IT vừa áp) phải đưa tên nhóm Keycloak vào "
                               "claim 'groups' của access token (đề M09, mục Cài đặt)")
                pytest.fail(self.failed)

    def forward(self) -> None:
        port_forward(self.site.vm)
        self.api = f"http://127.0.0.1:{self.site.vm.port(PORT)}"
        self.admin = admin_token(self.site.vm)

    def make_users(self, budget: Budget) -> list[dict]:
        import requests

        site = self.site
        login = requests.post(f"{site.keycloak_host}/realms/master/protocol/openid-connect/token",
                              data={"grant_type": "password", "client_id": "admin-cli",
                                    "username": site.keycloak_admin[0], "password": site.keycloak_admin[1]},
                              timeout=budget.cap(30, "tài khoản nghiệm thu"))
        login.raise_for_status()
        auth = {"Authorization": f"Bearer {login.json()['access_token']}"}
        users = []
        for group, folder in QA_GROUPS.items():
            name = f"qa-{group}-{secrets.token_hex(3)}"
            password = secrets.token_urlsafe(18)
            done = requests.post(f"{site.keycloak_host}/admin/realms/{fdekit.KEYCLOAK_REALM}/users", headers=auth,
                                 json={"username": name, "enabled": True, "email": f"{name}@lawfirm.example",
                                       "emailVerified": True, "firstName": "QA", "lastName": group.title(),
                                       "groups": [f"/{group}"], "credentials": [
                                           {"type": "password", "value": password, "temporary": False}]},
                                 timeout=budget.cap(30, "tài khoản nghiệm thu"))
            if done.status_code != 201:
                pytest.fail(f"Không tạo được tài khoản nghiệm thu {name}: {done.status_code} {done.text[:200]}")
            users.append({"user": name, "password": password, "folders": [folder]})
        return users

    def start_agent(self, budget: Budget) -> str:
        """Workload của IT trong namespace, dựng theo `capstone/solutions/m09_scene.py`."""
        import importlib.util
        import sys

        spec = importlib.util.spec_from_file_location("fde_capstone_m09_scene", SCENE_FILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.start(self, budget, sys.modules[__name__])

    def agent_state(self) -> str:
        dep = kjson(self.site.vm, f"get deployment {AGENT}")
        container = dep["spec"]["template"]["spec"]["containers"][0]
        return json.dumps({"generation": dep["metadata"]["generation"], "replicas": dep["spec"]["replicas"],
                           "image": container["image"], "resources": container["resources"],
                           "available": dep.get("status", {}).get("availableReplicas")}, sort_keys=True)

    def run(self, budget: Budget, target: str, limit: float, *extra: str, writable=()) -> subprocess.CompletedProcess:
        started = time.monotonic()
        done = make_on(self.repo, self.site.vm, target, budget.cap(limit, f"make {target}"), f"SITE={PROD}", *extra,
                       readonly=[self.secrets_dir], writable=writable)
        self.timings[target] = self.timings.get(target, 0) + time.monotonic() - started
        self.outputs.append(done.stdout + done.stderr)
        return done

    def leaked(self, files: list[Path] | tuple = ()) -> list[str]:
        """Secret của lần chạy (dạng thô và base64) nằm trong output của `make` hay trong `files` (tệp `make` đã ghi)."""
        texts = [*self.outputs, *(p.read_text(encoding="utf-8", errors="replace") for p in files if p.is_file())]
        return [f"secret #{i + 1}" for i, value in enumerate(self.planted)
                if any(form in text for text in texts for form in (value, base64.b64encode(value.encode()).decode()))]

    def leaked_on_host(self, budget: Budget) -> list[str]:
        """Tệp dưới /home/fde, /tmp, /var/tmp của jump host (trừ *.tar, *.gguf) chứa secret của lần chạy."""
        patterns = " ".join(f"-e {shlex.quote(value)}" for value in self.planted)
        found = vm_sh(self.site.vm, f"grep -rlsF {patterns} /home/fde /tmp /var/tmp --exclude='*.tar' --exclude='*.gguf' "
                                    "--exclude='*.dump' 2>/dev/null | head -n 20", budget.cap(120, "tìm secret trên jump host"))
        return found.stdout.split()

    def documents(self, token: str | None = None) -> list[dict]:
        import requests

        try:
            response = requests.get(f"{self.api}/api/documents",
                                    headers={"Authorization": f"Bearer {token or self.admin}"}, timeout=30)
        except requests.RequestException as error:
            pytest.fail(f"GET /api/documents không trả lời: {error}")
        if response.status_code != 200:
            pytest.fail(f"GET /api/documents trả {response.status_code}: {response.text[:300]}")
        return response.json()


H2 = re.compile(r"^## +(.+?)\s*$", re.M)
MERMAID_BLOCK = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
FLOWCHART_HEADER = re.compile(r"^(flowchart|graph)\s+(TD|TB|LR|RL|BT)\s*$")
FLOWCHART_SKIP = re.compile(r"^(%%|classDef\s|class\s|style\s|linkStyle\s|click\s|direction\s|subgraph\b|end$)")
FLOWCHART_EDGE = re.compile(r"\s*(?:-->|---|-\.->|==>|--\s[^-]+?\s-->)\s*(?:\|[^|]*\|)?\s*")
FLOWCHART_NODE = re.compile(r"^\s*([A-Za-z]\w*)")


def section(text: str, heading: str) -> str | None:
    """Nội dung của phần `## <heading>` (không gồm dòng tiêu đề), tới `## ` kế tiếp; không có thì None. Bỏ qua dòng `## `
    nằm trong khối mã rào."""
    fenced, start, lines = False, None, text.splitlines()
    for n, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = H2.match(line)
        if match and start is not None:
            return "\n".join(lines[start:n]).strip()
        if match and match.group(1).strip() == heading:
            start = n + 1
    return "\n".join(lines[start:]).strip() if start is not None else None


def flowchart_nodes(text: str) -> list[set[str]]:
    """Tập id node của mỗi khối ```mermaid dạng `flowchart`/`graph` trong `text` (khối khác bỏ qua). Mỗi dòng được tách
    theo cạnh (`-->`, `---`, `-.->`, `==>`, `-- nhãn -->`, nhãn `|...|`) và `&`; id là tên đứng đầu mỗi mảnh."""
    charts = []
    for code in MERMAID_BLOCK.findall(text):
        lines = [line.strip().rstrip(";") for line in code.splitlines() if line.strip()]
        if not lines or not FLOWCHART_HEADER.match(lines[0]):
            continue
        nodes = set()
        for line in lines[1:]:
            if FLOWCHART_SKIP.match(line):
                continue
            for piece in FLOWCHART_EDGE.split(line):
                for part in piece.split("&"):
                    match = FLOWCHART_NODE.match(part)
                    if match:
                        nodes.add(match.group(1))
        charts.append(nodes)
    return charts
