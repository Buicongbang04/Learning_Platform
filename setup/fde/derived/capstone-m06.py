"""Capstone M06 → M07: `lawfirm-prod` (5120 MB) đã cài quillo 1.0.0 bằng Helm vào namespace `quillo` theo lời giải
tham chiếu (`make bundle` + `make deploy SITE=lawfirm-prod`, chưa SSO, chưa connector). Image nằm trong containerd của
k3s (`pullPolicy: IfNotPresent`) nên pod lên lại được dù registry nội bộ của lần boot sau rỗng; bản giải nén ở
`/home/fde/quillo/releases/1.0.0`, thư mục bundle đã xoá (bài sau chép bundle mới).

Dựng bằng `tracks/fde/capstone/solutions/project` (không phải repo của người học)."""

import hashlib
import shlex
import subprocess
from pathlib import Path

PROFILE = "lawfirm-prod"
VERSION = "1.0.0"
PROJECT = Path("tracks/fde/capstone/solutions/project")
BUNDLE = Path(f"tracks/fde/product/dist/quillo-{VERSION}.tar")
COMPOSE = Path("data/raw/fde-tools/docker-compose-v5.6.1/docker-compose-linux-x86_64")
COMPOSE_SHA256 = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
INPUTS = [PROJECT / "Makefile", PROJECT / "delivery", PROJECT / "deploy", PROJECT / "connector",
          PROJECT / "sites" / f"{PROFILE}.conf", BUNDLE, COMPOSE_SHA256]
SITE = True
MEMORY_MB = 5120
REMOTE_BUNDLE = "/home/fde/bundle"


def _make(project: Path, *args: str, timeout: float) -> None:
    done = subprocess.run(["make", "--no-print-directory", "-C", str(project), *args], capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        raise RuntimeError(f"make {args[0]} lỗi ({done.returncode}):\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")


def build(site):
    import fdekit

    project = fdekit.ROOT / PROJECT
    tar = fdekit.ROOT / BUNDLE
    compose = fdekit.ROOT / COMPOSE
    with tar.open("rb") as handle:
        sha = hashlib.file_digest(handle, "sha256").hexdigest()
    with fdekit.capstone_tmp() as tmp:
        bundle = Path(tmp) / "bundle"
        _make(project, "bundle", f"SITE={PROFILE}", f"BUNDLE_DIR={bundle}", f"QUILLO_RELEASE_DIR={tar.parent}",
              f"QUILLO_RELEASE_SHA256={sha}", f"COMPOSE_BIN={compose}", "EXTENSIONS=", timeout=300)
        site.vm.put(bundle, REMOTE_BUNDLE)
    _make(project, "deploy", f"SITE={PROFILE}", f"SSH={shlex.join(site.vm.ssh_command())}",
          f"REMOTE_BUNDLE={REMOTE_BUNDLE}", f"REGISTRY={site.registry}", timeout=600)
    done = site.vm.ssh(f"rm -rf {REMOTE_BUNDLE} && kubectl -n quillo exec deploy/quillo-api -- python -c "
                       "\"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=10)\"",
                       timeout=120)
    if done.returncode != 0:
        raise RuntimeError(f"quillo chưa khoẻ sau make deploy:\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
