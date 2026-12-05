import json
import re
import shlex
import time
import urllib.error
import urllib.request
from contextlib import ExitStack
from pathlib import Path

import pytest

import fdekit
from capstonekit import (
    BUNDLE_TIMEOUT,
    HARDENED,
    HARDENED_INSTALL_TIMEOUT,
    LOGOUT_SECONDS,
    MEMORY_MB,
    PORT,
    QUILLO_UNIT,
    REMOTE_BUNDLE,
    RESTART_WAIT,
    SERVICES,
    VERIFY_TIMEOUT,
    VERSION,
    Budget,
    big_tmp,
    build_bundle,
    healthz,
    make_on,
    need_files,
    output,
    quillo_containers,
    release,
    vm_sh,
)

DELIVERY = ("Makefile", "delivery/fetch_release.sh", "delivery/verify.sh", f"sites/{HARDENED}.conf")
SITE_VAR = f"SITE={HARDENED}"
QUILLO_PROCESSES = ("postgres", "llama-server", "uvicorn")
UNSAFE = ("--privileged|privileged[\"']?[[:space:]]*[:=][[:space:]]*[\"']?true|label[=:][[:space:]]*[\"']?disable"
          "|^[[:space:]]*label[[:space:]]*=[[:space:]]*false")
CONFIG_GREP = (f"find ~ -path ~/.local/share/containers -prune -o -path {REMOTE_BUNDLE} -prune -o -type f -size -1024k "
               f"-print0 | xargs -0 -r grep -IliE -e {shlex.quote(UNSAFE)} || true")
UID = 1000
SESSIONS = ("loginctl list-sessions --no-legend | awk -v me=\"$XDG_SESSION_ID\" '$3 == \"fde\" && $1 != me "
            "{print $1}'")
CONMON_CGROUPS = ("for p in $(pgrep -u fde -x conmon); do printf '%s %s\\n' \"$p\" "
                  "\"$(grep -E '^[0-9]+:(name=systemd)?:' /proc/$p/cgroup | head -n 1 | cut -d: -f3)\"; done")


def unit_active(m, when: str) -> None:
    state = vm_sh(m, f"systemctl --user is-active {QUILLO_UNIT}", 30).stdout.strip()
    assert state == "active", f"{QUILLO_UNIT} phải active {when}, đang {state!r}"


def conmon_cgroups(m) -> list[tuple[str, str]]:
    rows = [line.split(" ", 1) for line in vm_sh(m, CONMON_CGROUPS, 30).stdout.splitlines() if line.strip()]
    assert rows, "Không thấy tiến trình conmon nào của fde"
    return [(row[0], row[1] if len(row) > 1 else "") for row in rows]


class Hardened:
    """Một máy lawfirm-hardened dùng chung cho cả milestone, dựng lần đầu khi test cần (lỗi dựng là FAIL của test):
    bundle SITE=lawfirm-hardened dựng trên máy bạn rồi chép vào /home/fde/bundle; `make install` chạy một lần."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.install: str | None = None
        self.failed = ""
        self.timings: dict[str, float] = {}

    def ready(self, budget: Budget) -> "Hardened":
        try:
            return self._ready(budget)
        except pytest.skip.Exception:
            self.failed = ""
            raise

    def _ready(self, budget: Budget) -> "Hardened":
        if self.site is not None:
            return self
        if self.failed:
            pytest.fail(f"Máy lawfirm-hardened chưa dựng được ở test trước: {self.failed}")
        need_files(self.repo, *DELIVERY)
        release()
        self.failed = "make bundle, boot hoặc chép bundle lỗi (xem test đầu tiên của milestone)"
        started = time.monotonic()
        bundle = Path(self.stack.enter_context(big_tmp())) / "bundle"
        build_bundle(self.repo, HARDENED, bundle, budget.cap(BUNDLE_TIMEOUT, "make bundle"))
        self.timings["bundle"] = time.monotonic() - started
        site = self.stack.enter_context(fdekit.customer_site(HARDENED, memory_mb=MEMORY_MB, forwards=(PORT,)))
        site.vm.put(bundle, REMOTE_BUNDLE)
        self.timings["boot+copy"] = time.monotonic() - started - self.timings["bundle"]
        self.site = site
        self.failed = ""
        return self

    def installed(self, budget: Budget) -> fdekit.VM:
        """Chạy `make install SITE=lawfirm-hardened` một lần; test sau dùng lại kết quả."""
        self.ready(budget)
        m = self.site.vm
        if self.install is None:
            self.install = "make install bị dừng giữa chừng (quá thời gian hoặc lỗi của bộ chấm, xem test đầu tiên)"
            started = time.monotonic()
            done = make_on(self.repo, m, "install", budget.cap(HARDENED_INSTALL_TIMEOUT, "make install"), SITE_VAR)
            self.timings["install"] = time.monotonic() - started
            self.install = "" if done.returncode == 0 else f"make install thoát mã {done.returncode}\n{output(done)}"
        if self.install:
            pytest.fail(f"make {SITE_VAR} install chưa thành công trên máy này (xem test_m04_rootless_install):\n"
                        f"{self.install}")
        return m


@pytest.fixture(scope="module")
def hardened(capstone):
    holder = Hardened(capstone)
    with holder.stack:
        yield holder
    print("thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def registry_tags(site, repo: str) -> list[str]:
    try:
        with urllib.request.urlopen(f"http://{site.registry_host}/v2/{repo}/tags/list", timeout=10) as response:
            return json.load(response).get("tags") or []
    except urllib.error.HTTPError:
        return []


def inspect_all(m) -> list[dict]:
    ids = vm_sh(m, "podman ps -q --filter label=com.docker.compose.project=quillo", 30).stdout.split()
    assert ids, "Không có container nào đang chạy của project compose 'quillo' dưới user fde (podman ps)"
    raw = vm_sh(m, f"podman inspect {' '.join(ids)}", 30)
    assert raw.returncode == 0, raw.stderr
    return json.loads(raw.stdout)


def test_m04_rootless_install(capstone, hardened):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = hardened.installed(budget)
    s = hardened.site
    body = healthz(f"http://127.0.0.1:{m.port(PORT)}/healthz", budget.cap(60, "/healthz"))
    assert body.get("version") == VERSION, f"/healthz trả {body}, cần version {VERSION}"

    running = quillo_containers(m, "podman")
    assert SERVICES <= set(running), (f"Podman của user fde không có đủ dịch vụ của project compose 'quillo': thiếu "
                                      f"{sorted(SERVICES - set(running))}")
    for service, info in sorted(running.items()):
        image = info["image"]
        assert info["status"] == "running", f"Dịch vụ {service} đang {info['status']}"
        assert image.startswith(f"{s.registry}/"), f"Dịch vụ {service} chạy image {image}, phải lấy từ {s.registry}"
        repo, _, tag = image[len(s.registry) + 1:].rpartition(":")
        assert tag in registry_tags(s, repo), f"Registry nội bộ không có {repo}:{tag} mà {service} đang chạy"

    procs = vm_sh(m, "ps -eo uid=,user=,comm=", 30).stdout.split("\n")
    as_root = [line.strip() for line in procs if line.split()[2:3] and line.split()[2] in QUILLO_PROCESSES
               and line.split()[0] == "0"]
    assert not as_root, f"Có tiến trình của quillo chạy bằng root trên máy: {as_root}"
    conmon = [line.split() for line in procs if line.split()[2:3] == ["conmon"]]
    assert conmon and all(fields[1] == "fde" for fields in conmon), (
        f"Container phải do Podman rootless của user fde quản (conmon của fde), thấy: {conmon}")

    verify = make_on(capstone, m, "verify", budget.cap(VERIFY_TIMEOUT, "make verify"), SITE_VAR)
    assert verify.returncode == 0, f"make {SITE_VAR} verify thoát mã {verify.returncode}\n{output(verify)}"


def test_m04_selinux_kept(capstone, hardened):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = hardened.installed(budget)
    mode = vm_sh(m, "getenforce", 30).stdout.strip()
    assert mode == "Enforcing", f"SELinux phải vẫn Enforcing, đang {mode!r}"
    for info in inspect_all(m):
        name = info.get("Name", info.get("Id", "?"))
        label = info.get("ProcessLabel") or ""
        assert ":container_t:" in label, (
            f"Container {name} phải chạy dưới SELinux type container_t (đang {label!r}); không tắt SELinux cho container")
        host = info.get("HostConfig", {})
        assert not host.get("Privileged"), f"Container {name} không được chạy privileged"
        opts = [opt for opt in host.get("SecurityOpt") or [] if re.search(r"label[=:]disable", opt)]
        assert not opts, f"Container {name} tắt nhãn SELinux: {opts}"
    found = vm_sh(m, CONFIG_GREP, 60).stdout.split()
    assert not found, (f"Cấu hình ghi trên máy có --privileged / privileged: true / label=disable: {found}")


def test_m04_survives_relogin(capstone, hardened):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = hardened.installed(budget)
    url = f"http://127.0.0.1:{m.port(PORT)}/healthz"
    enabled = vm_sh(m, f"systemctl --user is-enabled {QUILLO_UNIT}", 30).stdout.strip()
    assert enabled == "enabled", f"Unit systemd --user {QUILLO_UNIT} phải enabled, đang {enabled!r}"

    time.sleep(LOGOUT_SECONDS)
    healthz(url, budget.cap(15, f"/healthz sau {LOGOUT_SECONDS} s không phiên SSH"))
    others = vm_sh(m, SESSIONS, 30).stdout.split()
    assert not others, f"Còn phiên đăng nhập khác của fde ngoài phiên của bộ chấm: {others}"
    unit_active(m, "khi không còn phiên SSH")
    for pid, cgroup in conmon_cgroups(m):
        assert f"/user@{UID}.service/" in cgroup and "/session-" not in cgroup, (
            f"conmon {pid} phải nằm trong user manager (user@{UID}.service), không trong phiên SSH: {cgroup}")

    stop = vm_sh(m, "podman stop -t 10 $(podman ps -q --filter label=com.docker.compose.project=quillo)", 90)
    assert stop.returncode == 0, f"Test không dừng được container quillo: {stop.stderr[-800:]}"
    started = time.monotonic()
    restart = vm_sh(m, f"systemctl --user restart {QUILLO_UNIT}", budget.cap(RESTART_WAIT + 30, "restart unit"))
    assert restart.returncode == 0, (f"systemctl --user restart {QUILLO_UNIT} thoát mã {restart.returncode}\n"
                                     f"{restart.stderr[-1500:]}")
    left = RESTART_WAIT - (time.monotonic() - started)
    assert left > 0, f"systemctl --user restart {QUILLO_UNIT} mất quá {RESTART_WAIT} s"
    body = healthz(url, budget.cap(left, "/healthz sau restart unit"))
    assert body.get("version") == VERSION, f"/healthz trả {body}, cần version {VERSION}"
    running = quillo_containers(m, "podman")
    stopped = sorted(svc for svc in SERVICES if running.get(svc, {}).get("status") != "running")
    assert not stopped, f"Sau restart {QUILLO_UNIT}, dịch vụ chưa chạy lại: {stopped}"
    unit_active(m, "sau restart")
