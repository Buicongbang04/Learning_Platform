"""M16, chỉ cho lời giải tham chiếu (`SOLUTION=1`): hai đường chậm của bước 10 trong `delivery/podman/install.sh` mà đề
M16 không bắt người học làm. Cài lại bản cũ hơn khi bản mới đang chạy, và cài lại khi container worker đã bị xoá, đều phải
dựng lại container thay vì giữ nguyên. Mỗi test một máy từ snapshot `capstone-m16` (đã cài 1.0.0), ngân sách 270 s."""

import time
from pathlib import Path

import pytest

import fdekit
from capstonekit import (
    INSURER,
    M16_SNAPSHOT,
    PORT,
    REMOTE_BUNDLE,
    SERVICES,
    VERSION,
    Budget,
    big_tmp,
    bundle_version_vars,
    healthz,
    make,
    make_on,
    output,
    quillo_containers,
    vm_sh,
)
from testkit import use_solution

NEW_VERSION = "1.1.0"
SLOW = "10/10 compose up qua"
FAST = "giữ nguyên container"
ACTIVE_WAIT = 150
BUNDLE_TIMEOUT = 120
INSTALL_TIMEOUT = 150


@pytest.fixture
def reference(capstone):
    if not use_solution():
        pytest.skip("Kiểm bộ cài của lời giải tham chiếu, chỉ chạy với SOLUTION=1")
    return capstone


class Machine:
    def __init__(self, repo: Path, site: fdekit.Site, tmp: Path, budget: Budget) -> None:
        self.repo, self.m, self.tmp, self.budget = repo, site.vm, tmp, budget
        self.url = f"http://127.0.0.1:{self.m.port(PORT)}/healthz"
        self.bundles: dict[str, Path] = {}

    def wait_active(self) -> None:
        deadline = time.monotonic() + self.budget.cap(ACTIVE_WAIT, "chờ quillo của snapshot")
        while vm_sh(self.m, "systemctl --user is-active quillo.service", 30).stdout.strip() != "active":
            if time.monotonic() > deadline:
                pytest.fail(f"quillo của snapshot chưa active sau {ACTIVE_WAIT} s")
            time.sleep(2)

    def install(self, version: str) -> str:
        if version not in self.bundles:
            dest = self.tmp / f"bundle-{version}"
            done = make(self.repo, "bundle", *bundle_version_vars(INSURER, dest, version), writable=[self.tmp],
                        timeout=self.budget.cap(BUNDLE_TIMEOUT, f"make bundle {version}"))
            assert done.returncode == 0, f"make bundle VERSION={version} thoát {done.returncode}\n{output(done)}"
            self.bundles[version] = dest
        vm_sh(self.m, f"rm -rf {REMOTE_BUNDLE}", 60)
        self.m.put(self.bundles[version], REMOTE_BUNDLE)
        done = make_on(self.repo, self.m, "install", self.budget.cap(INSTALL_TIMEOUT, f"make install {version}"),
                       f"SITE={INSURER}")
        assert done.returncode == 0, f"make install {version} thoát {done.returncode}\n{output(done)}"
        return done.stdout

    def serving(self, version: str) -> dict:
        body = healthz(self.url, self.budget.cap(60, "/healthz"))
        assert body.get("version") == version, f"/healthz trả {body}, cần version {version}"
        running = quillo_containers(self.m, "podman")
        stopped = sorted(svc for svc in SERVICES if running.get(svc, {}).get("status") != "running")
        assert not stopped, f"Dịch vụ chưa chạy: {stopped}"
        stale = sorted(f"{svc}: {c['image']}" for svc, c in running.items()
                       if svc in ("api", "worker") and not c["image"].endswith(f":{version}"))
        assert not stale, f"Container chưa chạy image {version}: {stale}"
        return running


@pytest.fixture
def machine(reference):
    budget = Budget()
    base = fdekit.derived(M16_SNAPSHOT)
    with big_tmp() as tmp, fdekit.customer_site(INSURER, base=base, forwards=(PORT,)) as site:
        holder = Machine(reference, site, Path(tmp), budget)
        holder.wait_active()
        yield holder


def test_m16_reference_reinstall_older(machine):
    machine.install(NEW_VERSION)
    machine.serving(NEW_VERSION)
    again = machine.install(VERSION)
    assert SLOW in again and FAST not in again, f"Cài lại {VERSION} khi {NEW_VERSION} đang chạy phải đi đường chậm\n{again}"
    machine.serving(VERSION)


def test_m16_reference_worker_removed(machine):
    first = machine.install(VERSION)
    assert FAST in first, f"Cài lại cùng bản trên snapshot khoẻ phải giữ nguyên container\n{first}"
    gone = vm_sh(machine.m, "podman rm -f quillo-worker-1", 60)
    assert gone.returncode == 0, gone.stderr
    again = machine.install(VERSION)
    assert SLOW in again, f"Cài lại khi worker đã bị xoá phải đi đường chậm\n{again}"
    machine.serving(VERSION)
