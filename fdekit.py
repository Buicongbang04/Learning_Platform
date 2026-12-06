"""Công cụ dùng chung cho track Forward Deployed Engineer: VM "khách hàng" QEMU/KVM dựng từ cloud image chính thức,
seed cloud-init NoCloud, SSH bằng key riêng của từng lần chạy, snapshot nối tiếp và dọn theo run id."""
from __future__ import annotations

import argparse
import atexit
import importlib.util
import fcntl
import hashlib
import io
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator, Literal, Mapping, Sequence

import pytest
import yaml

import testkit

ROOT = testkit.ROOT
RAW = ROOT / "data" / "raw"
CACHE = RAW / "fde-images"
MODEL_CACHE = RAW / "fde-models"
LAB = ROOT / ".fde-lab"
PREFIX = "fde-ex-"
QEMU = "qemu-system-x86_64"
SSH_WAIT = 120
KVM_SKIP = "Cần /dev/kvm đọc/ghi được và qemu-system-x86_64 (cùng qemu-img). Xem setup/fde/README.md"
CAPSTONE_SKIP = "Đặt FDE_CAPSTONE_DIR=<đường dẫn repo capstone của bạn> trong setup/.env"
_RUN_ID = re.compile(r"^[0-9a-f]{8}$")
_GUARD = "--fdekit-guard"
_PORT_TAKEN = "Could not set up host forwarding rule"
CAPSTONE_TMP = Path("/var/tmp")
CAPSTONE_TMP_PREFIX = "fde-capstone-"
_CAPSTONE_TMP_NAME = re.compile(rf"^{CAPSTONE_TMP_PREFIX}(\d+)-")

testkit._load_env_file(ROOT / "setup" / ".env")


@dataclass(frozen=True)
class CloudImage:
    url: str
    sha256: str
    os_id: str
    os_version: str

    @property
    def filename(self) -> str:
        return self.url.rsplit("/", 1)[-1]


IMAGES: dict[str, CloudImage] = {
    "ubuntu-22.04": CloudImage(
        "https://cloud-images.ubuntu.com/releases/22.04/release-20261004/ubuntu-22.04-server-cloudimg-amd64.img",
        "012d81fade7e8ff4428fc35dfeee711d66d1f47d5ea9c5c8ced96a85b959835c",
        "ubuntu",
        "22.04",
    ),
    "ubuntu-20.04": CloudImage(
        "https://cloud-images.ubuntu.com/releases/focal/release-20250624/ubuntu-20.04-server-cloudimg-amd64.img",
        "18f2977d77dfea1b74aee14533bd21c34f789139e949c57023b7364894b7e5e9",
        "ubuntu",
        "20.04",
    ),
    "rocky-8": CloudImage(
        "https://dl.rockylinux.org/pub/rocky/8/images/x86_64/Rocky-8-GenericCloud-Base-8.10-20240528.0.x86_64.qcow2",
        "e56066c58606191e96184de9a9183a3af33c59bcbd8740d8b10ca054a7a89c14",
        "rocky",
        "8.10",
    ),
    "debian-12": CloudImage(
        "https://cloud.debian.org/images/cloud/bookworm/20261018-2635/debian-12-genericcloud-amd64-20261018-2635.qcow2",
        "c0a478483fb1a6c098b79edd27e6ec25db63dd359896e87dcf5c91e07b5fd503",
        "debian",
        "12",
    ),
}


SETUP = ROOT / "setup" / "fde"
PROFILE_DIR = SETUP / "profiles"
SCRIPT_DIR = SETUP / "cloud-init"
SITE_MEMORY_MB = 2048
SITE_CPUS = 2
PROXY_ADDR = "10.0.2.100:3128"
REGISTRY_ADDR = "10.0.2.101:5000"
MITMPROXY_IMAGE = "mitmproxy/mitmproxy:12.2.3@sha256:00b77b5d8804c8ad18cb6caefbf9d5849e895e8986c5ce011f4ae30f4385962f"
REGISTRY_IMAGE = "registry:2.8.3@sha256:a3d8aaa63ed8681a604f1dea0aa03f100d5895b6a58ace528858a7b332415373"
KEYCLOAK_ADDR = "10.0.2.102:8080"
FILESHARE_ADDR = "10.0.2.103:445"
KEYCLOAK_IMAGE = ("quay.io/keycloak/keycloak:26.8.1-1"
                  "@sha256:a78d6b79572168cb25886b80a8b5b8d4ed4390743e3eecb810538683e209dd6b")
SAMBA_IMAGE = ("ghcr.io/servercontainers/samba:smbd-only-a3.24.3-s4.23.8-r0"
               "@sha256:04fb3bd3da742ddb988f621e8c38b0dcbc26e7b4c438c9836abb43d937bc27e6")
SITE_IMAGES = {"proxy": MITMPROXY_IMAGE, "registry": REGISTRY_IMAGE, "keycloak": KEYCLOAK_IMAGE,
               "fileshare": SAMBA_IMAGE}
EXTRA_SERVICES = ("registry", "keycloak", "fileshare")
KEYCLOAK_REALM_FILE = SETUP / "keycloak" / "lawfirm-realm.json"
KEYCLOAK_REALM = "lawfirm"
KEYCLOAK_CLIENT_ID = "quillo"
KEYCLOAK_MEMORY = "1024m"
KEYCLOAK_WAIT = 150
FILESHARE_USER = "svc-quillo"
FILESHARE_SHARE = "contracts"
FILESHARE_MEMORY = "256m"

Egress = Literal["open", "proxy", "none"]
SELinux = Literal["enforcing", "permissive", "disabled", "n/a"]
Runtime = Literal["docker", "podman", "k3s", "none"]
Service = Literal["proxy", "registry", "keycloak", "fileshare"]
_CHOICES = {
    "egress": ("open", "proxy", "none"),
    "selinux": ("enforcing", "permissive", "disabled", "n/a"),
    "runtime": ("docker", "podman", "k3s", "none"),
}
_MEASURED_FACTS = ("kernel_major", "glibc", "disk_free_gb_max", "gpu")
_NETEM = re.compile(r"[a-z0-9 .%]+")
_K8S_NAME = re.compile(r"[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?")
_K8S_PATH = re.compile(r"/[A-Za-z0-9._/-]+")


@dataclass(frozen=True)
class Profile:
    """Hồ sơ khách (setup/fde/profiles/<name>.yaml). `facts` là sự thật để chấm báo cáo survey: kernel_major, glibc,
    disk_free_gb_max, gpu đo trên golden; cpus/mem_mb là cấu hình `customer_site` mặc định boot; còn lại suy từ hồ sơ.

    `memory_mb` là RAM `customer_site()`/`vm(profile)` boot mặc định. `tmp_noexec`, `nofile`, `netem` là "tật" được
    script dựng golden cài vào máy (tmpfs `/tmp` noexec, giới hạn nofile mềm/cứng, `tc netem` trên giao diện ra lúc
    boot). `k8s` (`namespace`, `kubeconfig` trong VM) chỉ có ở hồ sơ runtime `k3s`."""

    name: str
    image: str
    disk_gb: int
    sudo: bool
    egress: Egress
    tls_inspection: bool
    selinux: SELinux
    runtime: Runtime
    services: list[Service] = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    memory_mb: int = SITE_MEMORY_MB
    tmp_noexec: bool = False
    nofile: int | None = None
    netem: str | None = None
    k8s: dict | None = None


def _load_profile(path: Path) -> Profile:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for key, allowed in _CHOICES.items():
        if data[key] not in allowed:
            raise ValueError(f"{path}: {key}={data[key]!r} không thuộc {allowed}")
    if data["image"] not in IMAGES:
        raise ValueError(f"{path}: image {data['image']!r} không có trong IMAGES")
    services = list(data.get("services") or [])
    if (not set(services) <= set(SITE_IMAGES) or len(set(services)) != len(services)
            or ("proxy" in services) != (data["egress"] == "proxy")):
        raise ValueError(f"{path}: services {services} không khớp egress {data['egress']}")
    if data.get("tls_inspection", False) and data["egress"] != "proxy":
        raise ValueError(f"{path}: tls_inspection chỉ dùng với egress proxy")
    measured = data.get("facts") or {}
    missing = [key for key in _MEASURED_FACTS if key not in measured]
    if missing:
        raise ValueError(f"{path}: facts thiếu {missing}")
    for key in ("kernel_major", "glibc"):
        if not isinstance(measured[key], str):
            raise ValueError(f"{path}: facts.{key} phải là chuỗi có ngoặc kép (vd. \"5.10\"), nhận {measured[key]!r}")
    if not int(measured["disk_free_gb_max"]) < int(data["disk_gb"]):
        raise ValueError(f"{path}: facts.disk_free_gb_max phải nhỏ hơn disk_gb")
    memory_mb = data.get("memory_mb", SITE_MEMORY_MB)
    if not isinstance(memory_mb, int) or not 512 <= memory_mb <= 5120:
        raise ValueError(f"{path}: memory_mb phải là số nguyên 512–5120, nhận {memory_mb!r}")
    nofile = data.get("nofile")
    if nofile is not None and (not isinstance(nofile, int) or nofile < 64):
        raise ValueError(f"{path}: nofile phải là số nguyên ≥ 64, nhận {nofile!r}")
    netem = data.get("netem")
    if netem is not None and (not isinstance(netem, str) or not _NETEM.fullmatch(netem)):
        raise ValueError(f"{path}: netem chỉ gồm chữ thường, số, khoảng trắng, '.', '%' (tham số tc netem), nhận {netem!r}")
    k8s = data.get("k8s")
    if (k8s is not None) != (data["runtime"] == "k3s"):
        raise ValueError(f"{path}: k8s (namespace, kubeconfig) có khi và chỉ khi runtime k3s")
    if k8s is not None:
        if (not isinstance(k8s, dict) or set(k8s) != {"namespace", "kubeconfig"}
                or not _K8S_NAME.fullmatch(str(k8s["namespace"])) or not _K8S_PATH.fullmatch(str(k8s["kubeconfig"]))):
            raise ValueError(f"{path}: k8s phải có namespace (tên DNS-1123) và kubeconfig (đường dẫn tuyệt đối), nhận {k8s!r}")
        k8s = {"namespace": k8s["namespace"], "kubeconfig": k8s["kubeconfig"]}
    image = IMAGES[data["image"]]
    facts = {
        "os_id": image.os_id,
        "os_version": image.os_version,
        "kernel_major": measured["kernel_major"],
        "glibc": measured["glibc"],
        "cpus": SITE_CPUS,
        "mem_mb": memory_mb,
        "disk_free_gb_max": int(measured["disk_free_gb_max"]),
        "gpu": measured["gpu"],
        "proxy_url": f"http://{PROXY_ADDR}" if data["egress"] == "proxy" else None,
        "sudo": bool(data["sudo"]),
        "selinux": data["selinux"],
        "runtime": data["runtime"],
        "egress": data["egress"],
    }
    return Profile(name=path.stem, image=data["image"], disk_gb=int(data["disk_gb"]), sudo=bool(data["sudo"]),
                   egress=data["egress"], tls_inspection=bool(data.get("tls_inspection", False)),
                   selinux=data["selinux"], runtime=data["runtime"], services=services, facts=facts,
                   memory_mb=memory_mb, tmp_noexec=bool(data.get("tmp_noexec", False)), nofile=nofile, netem=netem,
                   k8s=k8s)


def _prepare_env(spec: Profile) -> dict[str, str]:
    """Biến môi trường truyền cho script dựng golden để cài "tật" theo đúng YAML của hồ sơ."""
    env = {}
    if spec.tmp_noexec:
        env["FDE_TMP_NOEXEC"] = "1"
    if spec.nofile is not None:
        env["FDE_NOFILE"] = str(spec.nofile)
    if spec.netem is not None:
        env["FDE_NETEM"] = spec.netem
    if spec.k8s is not None:
        env["FDE_K8S_NAMESPACE"] = spec.k8s["namespace"]
        env["FDE_KUBECONFIG"] = spec.k8s["kubeconfig"]
    return env


PROFILES: dict[str, Profile] = {path.stem: _load_profile(path) for path in sorted(PROFILE_DIR.glob("*.yaml"))}


def _realm_passwords() -> dict[str, str]:
    realm = json.loads(KEYCLOAK_REALM_FILE.read_text(encoding="utf-8"))
    return {user["username"]: user["credentials"][0]["value"] for user in realm["users"]}


KEYCLOAK_PASSWORDS: dict[str, str] = _realm_passwords()


def require_kvm() -> None:
    if not os.access("/dev/kvm", os.R_OK | os.W_OK) or not shutil.which(QEMU) or not shutil.which("qemu-img"):
        pytest.skip(KVM_SKIP)


def _require_ssh_tools() -> None:
    missing = [tool for tool in ("ssh", "scp", "ssh-keygen") if not shutil.which(tool)]
    if missing:
        pytest.skip(f"Thiếu {', '.join(missing)} (gói openssh-client)")


def _require_memory(memory_mb: int) -> None:
    try:
        meminfo = Path("/proc/meminfo").read_text()
    except OSError:
        return
    match = re.search(r"^MemAvailable:\s+(\d+) kB", meminfo, re.M)
    if match and int(match.group(1)) // 1024 < memory_mb + 512:
        pytest.skip(f"Không đủ RAM trống cho VM {memory_mb} MB (còn {int(match.group(1)) // 1024} MB). Đóng bớt ứng dụng rồi chạy lại")


def _download(url: str, dest: Path) -> None:
    import requests

    print(f"Đang tải {url} → {dest}", file=sys.stderr, flush=True)
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with dest.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1 << 20):
                handle.write(chunk)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _stamp(path: Path, sha256: str) -> str:
    info = path.stat()
    return f"{sha256} {info.st_size} {info.st_mtime_ns}"


def _verified(path: Path, sha256: str) -> bool:
    if not path.is_file():
        return False
    marker = path.with_name(path.name + ".sha256")
    if marker.is_file() and marker.read_text().strip() == _stamp(path, sha256):
        return True
    if _sha256(path) != sha256:
        return False
    marker.write_text(_stamp(path, sha256))
    return True


def fetch_image(name: str) -> Path:
    """Tải cloud image đã ghim vào CACHE (một lần), kiểm sha256; tệp sai hay hỏng thì tải lại."""
    image = IMAGES[name]
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / image.filename
    with (CACHE / f".{image.filename}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if _verified(path, image.sha256):
            return path
        part = path.with_name(path.name + ".part")
        try:
            _download(image.url, part)
            actual = _sha256(part)
            if actual != image.sha256:
                raise RuntimeError(f"sha256 của {image.url} không khớp: cần {image.sha256}, nhận {actual}")
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)
        path.with_name(path.name + ".sha256").write_text(_stamp(path, image.sha256))
    return path


@dataclass(frozen=True)
class Weights:
    repo: str
    filename: str
    revision: str
    sha256: str

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo}/resolve/{self.revision}/{self.filename}"


MODELS: dict[str, Weights] = {
    "llm-small": Weights(
        "Qwen/Qwen2.5-0.5B-Instruct-GGUF", "qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "9217f5db79a29953eb74d5343926648285ec7e67",
        "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    ),
    "llm-medium": Weights(
        "Qwen/Qwen2.5-1.5B-Instruct-GGUF", "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "91cad51170dc346986eccefdc2dd33a9da36ead9",
        "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
    ),
    "embed-small": Weights(
        "nomic-ai/nomic-embed-text-v1.5-GGUF", "nomic-embed-text-v1.5.Q8_0.gguf",
        "0188c9bf409793f810680a5a431e7b899c46104c",
        "3e24342164b3d94991ba9692fdc0dd08e3fd7362e0aacc396a9a5c54a544c3b7",
    ),
}


def fetch_model(name: str) -> Path:
    """Tải trọng số GGUF đã ghim vào MODEL_CACHE (một lần), kiểm sha256 trước khi đặt tên chính thức; tệp sai thì xoá."""
    weights = MODELS[name]
    MODEL_CACHE.mkdir(parents=True, exist_ok=True)
    path = MODEL_CACHE / weights.filename
    with (MODEL_CACHE / f".{weights.filename}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if _verified(path, weights.sha256):
            return path
        path.unlink(missing_ok=True)
        part = path.with_name(path.name + ".part")
        try:
            _download(weights.url, part)
            actual = _sha256(part)
            if actual != weights.sha256:
                raise RuntimeError(f"sha256 của {weights.url} không khớp: cần {weights.sha256}, nhận {actual}")
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)
        path.with_name(path.name + ".sha256").write_text(_stamp(path, weights.sha256))
    return path


def golden_path(profile: str) -> Path:
    return CACHE / "golden" / f"{profile}.qcow2"


def require_golden(profile: str) -> Path:
    require_kvm()
    path = golden_path(profile)
    if not path.is_file():
        pytest.skip(f"Chưa có golden image của hồ sơ khách '{profile}'. Chạy một lần: uv run python -m fdekit prepare {profile}")
    return path


def prepare_script(profile: str) -> Path:
    return SCRIPT_DIR / f"{profile}.sh"


class UnknownProfile(KeyError):
    pass


def _profile(name: str) -> Profile:
    if name not in PROFILES:
        raise UnknownProfile(f"Không có hồ sơ khách '{name}'. Có: {', '.join(sorted(PROFILES))}")
    return PROFILES[name]


def _pull_site_images(spec: Profile) -> None:
    for service in spec.services:
        image = SITE_IMAGES[service]
        if not shutil.which("docker"):
            print(f"Chưa có docker: cài Docker rồi chạy docker pull {image}", file=sys.stderr)
            continue
        if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode == 0:
            continue
        print(f"docker pull {image}", file=sys.stderr, flush=True)
        if subprocess.run(["docker", "pull", "-q", image], capture_output=True, text=True).returncode != 0:
            print(f"Không pull được {image}; chạy lại: docker pull {image}", file=sys.stderr)


def prepare(profile: str, *, force: bool = False) -> Path:
    """Dựng golden image của hồ sơ khách: boot cloud image có mạng (restrict tắt, user `fde` có sudo tạm), chạy
    setup/fde/cloud-init/<hồ sơ>.sh (cài runtime, cấu hình "tật", gỡ sudo tạm, xoá key), tắt sạch rồi ghi qcow2 độc lập.
    Golden đã có thì trả luôn, trừ khi `force`. Kèm theo pull image proxy/registry phía host mà hồ sơ cần."""
    spec = _profile(profile)
    golden = _build_golden(spec, force=force)
    _pull_site_images(spec)
    return golden


def _build_golden(spec: Profile, *, force: bool) -> Path:
    profile = spec.name
    golden = golden_path(profile)
    if golden.is_file() and not force:
        return golden
    script = prepare_script(profile)
    if not script.is_file():
        raise FileNotFoundError(f"Thiếu script dựng golden {script}")
    require_kvm()
    _require_ssh_tools()
    _require_memory(spec.memory_mb)
    golden.parent.mkdir(parents=True, exist_ok=True)
    with (golden.parent / f".{profile}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if golden.is_file() and not force:
            return golden
        base = fetch_image(spec.image)
        staging = golden.parent / f".{profile}.staging.qcow2"
        try:
            subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", _image_format(base), "-b", str(base),
                            str(staging), f"{spec.disk_gb}G"], check=True, capture_output=True, text=True)
            with vm(None, base=staging, memory_mb=spec.memory_mb, cpus=SITE_CPUS, restrict=False, sudo=True) as m:
                status = m.ssh("cloud-init status --wait --long", timeout=600)
                if status.returncode != 0 or "status: done" not in status.stdout:
                    raise RuntimeError(f"cloud-init của VM dựng golden '{profile}' không xong sạch "
                                       f"(mã {status.returncode}):\n{status.stdout}{status.stderr}")
                m.put(SCRIPT_DIR, "/tmp/fde-prepare")
                env = " ".join(f"{key}={shlex.quote(value)}" for key, value in _prepare_env(spec).items())
                result = m.ssh(f"sudo env {env} bash /tmp/fde-prepare/{shlex.quote(profile)}.sh", timeout=1800)
                (golden.parent / f"{profile}.prepare.log").write_text(result.stdout + result.stderr)
                if result.returncode != 0:
                    raise RuntimeError(f"Script dựng golden '{profile}' lỗi ({result.returncode}):\n"
                                       f"{(result.stdout + result.stderr)[-3000:]}")
                m.snapshot(golden)
        finally:
            staging.unlink(missing_ok=True)
    return golden


def capstone_dir() -> Path:
    if testkit.use_solution():
        return ROOT / "tracks" / "fde" / "capstone" / "solutions" / "project"
    value = os.environ.get("FDE_CAPSTONE_DIR", "").strip()
    if not value:
        pytest.skip(CAPSTONE_SKIP)
    path = Path(value).expanduser()
    if not path.is_dir():
        pytest.skip(f"FDE_CAPSTONE_DIR={value} không phải thư mục. {CAPSTONE_SKIP}")
    return path


def generate_key(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", path.parent.name or "fde-lab", "-f", str(path)],
        check=True, capture_output=True, stdin=subprocess.DEVNULL,
    )
    path.chmod(0o600)
    return path


_RESERVED_CLOUD_CONFIG = frozenset({"users", "user", "ssh_pwauth", "disable_root", "ssh_authorized_keys", "chpasswd", "password"})


def write_seed_iso(path: Path, *, instance_id: str, public_key: str, user: str = "fde", sudo: bool = False,
                   cloud_config: Mapping | None = None) -> Path:
    """Seed NoCloud (ISO nhãn `cidata`): tạo user với key công khai của lần chạy; không chứa khoá riêng hay mật khẩu."""
    account = {"name": user, "shell": "/bin/bash", "lock_passwd": True, "ssh_authorized_keys": [public_key]}
    if sudo:
        account["sudo"] = "ALL=(ALL) NOPASSWD:ALL"
    reserved = sorted(set(cloud_config or {}) & _RESERVED_CLOUD_CONFIG)
    if reserved:
        raise ValueError(f"cloud_config không được ghi đè {', '.join(reserved)} (user fde và key SSH của lần chạy do fdekit đặt)")
    config = {"users": [account], "ssh_pwauth": False, "disable_root": True, **(cloud_config or {})}
    files = {
        "user-data": "#cloud-config\n" + yaml.safe_dump(config, sort_keys=False, width=1 << 16),
        "meta-data": yaml.safe_dump({"instance-id": instance_id, "local-hostname": instance_id}),
    }
    import pycdlib

    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, joliet=3, rock_ridge="1.09", vol_ident="cidata")
    for name, text in files.items():
        data = text.encode()
        iso.add_fp(io.BytesIO(data), len(data), f"/{name.replace('-', '').upper()}.;1", rr_name=name, joliet_path=f"/{name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    iso.write(str(path))
    iso.close()
    return path


def _opt(path: Path | str) -> str:
    return str(path).replace(",", ",,")


_RELAY = r"""
import os, select, socket, sys
os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
upstream = socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=10)
upstream.settimeout(None)
sources = [0, upstream]
while True:
    ready, _, _ = select.select(sources, [], [])
    if 0 in ready:
        data = os.read(0, 65536)
        if data:
            upstream.sendall(data)
        else:
            upstream.shutdown(socket.SHUT_WR)
            sources.remove(0)
    if upstream in ready:
        data = upstream.recv(65536)
        if not data:
            break
        view = memoryview(data)
        while view:
            view = view[os.write(1, view):]
"""


def _write_relay(run_dir: Path) -> Path:
    """Mỗi kết nối guestfwd, QEMU chạy một relay: stdin/stdout là socket phía VM, đầu kia là cổng 127.0.0.1 của host."""
    path = run_dir / _RELAY_NAME
    path.write_text(_RELAY)
    return path


def _netdev(*, ssh_port: int, forwards: Mapping[int, int], guestfwds: Mapping[str, int], restrict: bool,
            relay: Path | None = None) -> str:
    parts = ["user", "id=n0", f"restrict={'on' if restrict else 'off'}", f"hostfwd=tcp:127.0.0.1:{ssh_port}-:22"]
    parts += [f"hostfwd=tcp:127.0.0.1:{host}-:{guest}" for guest, host in forwards.items()]
    if guestfwds and relay is None:
        raise ValueError("guestfwds cần relay")
    for target, host in guestfwds.items():
        command = f"{shlex.quote(sys.executable)} -I {shlex.quote(str(relay))} 127.0.0.1 {int(host)}"
        parts.append(f"guestfwd=tcp:{target}-cmd:{_opt(command)}")
    return ",".join(parts)


_RELAY_MATCH = r"""
def relay_pids(script, proc="/proc"):
    found = []
    for name in os.listdir(proc):
        if not name.isdigit() or int(name) == os.getpid():
            continue
        try:
            with open(os.path.join(proc, name, "cmdline"), "rb") as handle:
                argv = handle.read().split(b"\0")
        except OSError:
            continue
        if os.fsencode(script) in argv:
            found.append(int(name))
    return found
"""

_WRAPPER = r"""
import ctypes, json, os, select, shutil, signal, subprocess, sys, time
""" + _RELAY_MATCH + r"""
lifeline, run_dir = int(sys.argv[2]), sys.argv[3]
needle = os.path.basename(run_dir)
libc = ctypes.CDLL(None, use_errno=True)
state = {"proc": None, "halt": False}
def path(name):
    return os.path.join(run_dir, name)
def kill():
    proc = state["proc"]
    if proc is None:
        return
    try:
        os.kill(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()
    finished(proc)
def finished(proc):
    state["proc"] = None
    code = proc.returncode
    try:
        with open(path("qemu.exit.tmp"), "w") as handle:
            handle.write(str(code))
        os.replace(path("qemu.exit.tmp"), path("qemu.exit"))
    except OSError:
        pass
def docker(*args):
    try:
        result = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    return result.stdout.split() if result.returncode == 0 else []
def mine(name):
    return name == needle or name.startswith(needle + "-")
def purge_docker():
    started = time.monotonic()
    while True:
        names = [n for n in docker("ps", "-a", "--filter", "name=" + needle, "--format", "{{.Names}}") if mine(n)]
        if names:
            docker("rm", "-f", *names)
        networks = [n for n in docker("network", "ls", "--filter", "name=" + needle, "--format", "{{.Name}}") if mine(n)]
        if networks:
            docker("network", "rm", *networks)
        elapsed = time.monotonic() - started
        if elapsed > 10 or (not names and not networks and elapsed > 4):
            return
        time.sleep(2)
def kill_relays():
    for pid in relay_pids(path("guestfwd-relay.py")):
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
def purge():
    kill()
    kill_relays()
    if os.path.exists(path("containers")) and shutil.which("docker"):
        purge_docker()
    shutil.rmtree(run_dir, ignore_errors=True)
    os._exit(0)
def stop(signum, frame):
    kill()
    os._exit(143)
def halt(signum, frame):
    state["halt"] = True
signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGHUP, stop)
signal.signal(signal.SIGUSR1, halt)
me = os.getpid()
def child():
    libc.prctl(1, signal.SIGKILL)
    if os.getppid() != me:
        os._exit(1)
def launch():
    try:
        with open(path("qemu.start")) as handle:
            argv = json.load(handle)
        os.unlink(path("qemu.start"))
    except (OSError, ValueError):
        return
    with open(path("qemu.log"), "wb") as log:
        try:
            state["proc"] = subprocess.Popen(argv, preexec_fn=child, stdin=subprocess.DEVNULL, stdout=log,
                                             stderr=subprocess.STDOUT)
        except OSError as error:
            log.write(str(error).encode())
            state["proc"] = None
            with open(path("qemu.exit"), "w") as handle:
                handle.write("127")
while True:
    ready, _, _ = select.select([lifeline], [], [], 0.1)
    if ready and not os.read(lifeline, 1):
        purge()
    if state["halt"]:
        state["halt"] = False
        kill()
        try:
            os.unlink(path("qemu.start"))
            with open(path("qemu.exit.tmp"), "w") as handle:
                handle.write("143")
            os.replace(path("qemu.exit.tmp"), path("qemu.exit"))
        except OSError:
            pass
    proc = state["proc"]
    if proc is not None and proc.poll() is not None:
        finished(proc)
    if state["proc"] is None and os.path.exists(path("qemu.start")):
        launch()
"""


def _spawn_guard(run_dir: Path) -> subprocess.Popen:
    """Một tiến trình canh cho mỗi run id, giữ đầu đọc lifeline. Nó chạy QEMU (`VM._start` ghi `qemu.start`, QEMU thoát
    thì nó ghi `qemu.exit`), SIGUSR1 giết QEMU. Tiến trình gọi chết (kể cả SIGKILL) thì nó giết QEMU, xoá container/network
    `fde-ex-<run_id>*` (chỉ khi run có tệp đánh dấu `containers`, lặp tới ~10 s để bắt container đang tạo dở) và thư mục
    lab. SIGTERM (từ `clean`) chỉ giết QEMU rồi thoát; phần dọn do bên gọi làm."""
    lifeline = _lifeline()
    return subprocess.Popen(
        [sys.executable, "-I", "-c", _WRAPPER, _GUARD, str(lifeline), str(run_dir)],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
        pass_fds=(lifeline,),
    )


def _stop_guard(guard: subprocess.Popen) -> None:
    if guard.poll() is None:
        guard.terminate()
        try:
            guard.wait(timeout=15)
        except subprocess.TimeoutExpired:
            guard.kill()
            guard.wait()


_LIFELINE: dict[int, tuple[int, int]] = {}
_LIFELINE_LOCK = threading.Lock()


def _lifeline() -> int:
    """Đầu đọc của một pipe chung cho cả tiến trình; đầu ghi không kế thừa, chỉ đóng khi tiến trình này chết."""
    with _LIFELINE_LOCK:
        pid = os.getpid()
        if pid not in _LIFELINE:
            _LIFELINE[pid] = os.pipe()
        return _LIFELINE[pid][0]


def _drop_lifeline_after_fork() -> None:
    global _LIFELINE_LOCK
    _LIFELINE_LOCK = threading.Lock()
    for fds in _LIFELINE.values():
        for fd in fds:
            try:
                os.close(fd)
            except OSError:
                pass
    _LIFELINE.clear()


os.register_at_fork(after_in_child=_drop_lifeline_after_fork)


class _PortTaken(Exception):
    pass


def _tail(path: Path, lines: int = 30) -> str:
    try:
        return "\n".join(path.read_text(errors="replace").splitlines()[-lines:])
    except OSError:
        return ""


class VM:
    """VM đang chạy của một lần chạy. Chỉ lấy qua `with fdekit.vm(...) as m:`."""

    def __init__(self, run_id: str, run_dir: Path, ssh_port: int, ports: Mapping[int, int],
                 guard: subprocess.Popen) -> None:
        self.run_id = run_id
        self.name = PREFIX + run_id
        self.dir = run_dir
        self.key = run_dir / "id_ed25519"
        self.overlay = run_dir / "disk.qcow2"
        self.ssh_port = ssh_port
        self._ports = dict(ports)
        self._guard = guard
        self._started = False

    def _options(self) -> list[str]:
        return [
            "-F", "/dev/null", "-i", str(self.key),
            "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null", "-o", "GlobalKnownHostsFile=/dev/null",
            "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=10",
        ]

    def ssh_command(self, user: str = "fde") -> list[str]:
        return ["ssh", *self._options(), "-p", str(self.ssh_port), f"{user}@127.0.0.1"]

    def ssh(self, cmd: str, *, user: str = "fde", timeout: float = 60, check: bool = False) -> subprocess.CompletedProcess:
        """`cmd` là một chuỗi shell chạy phía VM; phần nào không tin cậy phải `shlex.quote` trước."""
        result = subprocess.run([*self.ssh_command(user), cmd], capture_output=True, text=True, timeout=timeout,
                                stdin=subprocess.DEVNULL)
        if check and result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, cmd, result.stdout, result.stderr)
        return result

    def _scp(self, source: str, target: str) -> None:
        result = subprocess.run(["scp", "-q", "-r", *self._options(), "-P", str(self.ssh_port), "--", source, target],
                                capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
        if result.returncode != 0:
            raise RuntimeError(f"scp {source} → {target} lỗi ({result.returncode}): {result.stderr.strip()}")

    def put(self, local: Path, remote: str) -> None:
        self._scp(str(Path(local).resolve()), f"fde@127.0.0.1:{remote}")

    def get(self, remote: str, local: Path) -> None:
        self._scp(f"fde@127.0.0.1:{remote}", str(Path(local).resolve()))

    def port(self, guest_port: int) -> int:
        if guest_port not in self._ports:
            raise KeyError(f"Cổng {guest_port} của VM chưa được forward; thêm vào vm(..., forwards=({guest_port},))")
        return self._ports[guest_port]

    def _start(self, args: list[str]) -> None:
        (self.dir / "qemu.exit").unlink(missing_ok=True)
        part = self.dir / "qemu.start.tmp"
        part.write_text(json.dumps(args))
        os.replace(part, self.dir / "qemu.start")
        self._started = True

    def _running(self) -> bool:
        return self._started and self._guard.poll() is None and not (self.dir / "qemu.exit").exists()

    def _wait_exit(self, timeout: float) -> bool:
        deadline = time.monotonic() + timeout
        while self._running() and time.monotonic() < deadline:
            time.sleep(0.2)
        return not self._running()

    def _wait_ssh(self, timeout: float = SSH_WAIT) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not self._running():
                log = _tail(self.dir / "qemu.log")
                if _PORT_TAKEN in log:
                    raise _PortTaken(log)
                raise RuntimeError(f"QEMU của {self.name} dừng khi đang boot:\n{log}")
            try:
                if self.ssh("true", timeout=15).returncode == 0:
                    return
            except subprocess.TimeoutExpired:
                pass
            time.sleep(1)
        raise RuntimeError(
            f"VM {self.name} không mở SSH sau {timeout:.0f} s.\nqemu.log:\n{_tail(self.dir / 'qemu.log')}\n"
            f"console.log:\n{_tail(self.dir / 'console.log')}"
        )

    def _qmp(self, command: str) -> None:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.settimeout(10)
            sock.connect(str(self.dir / "qmp.sock"))
            stream = sock.makefile("rwb")
            stream.readline()
            for execute in ("qmp_capabilities", command):
                stream.write(json.dumps({"execute": execute}).encode() + b"\n")
                stream.flush()
                while True:
                    reply = json.loads(stream.readline() or b"{}")
                    if not reply or "return" in reply or "error" in reply:
                        break

    def shutdown(self, timeout: float = 180) -> None:
        """Tắt sạch bằng nút nguồn ACPI (không cần sudo trong VM), chờ QEMU thoát."""
        deadline = time.monotonic() + timeout
        while self._running() and time.monotonic() < deadline:
            try:
                self._qmp("system_powerdown")
            except (OSError, ValueError):
                pass
            self._wait_exit(min(20, max(1, deadline - time.monotonic())))
        if self._running():
            raise RuntimeError(f"VM {self.name} không tắt sau {timeout:.0f} s")

    def snapshot(self, path: Path) -> None:
        """Tắt sạch VM rồi ghi đĩa hiện tại thành qcow2 độc lập (không còn backing file). VM không dùng tiếp được."""
        self.shutdown()
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")
        try:
            subprocess.run(["qemu-img", "convert", "-O", "qcow2", str(self.overlay), str(part)],
                           check=True, capture_output=True, text=True)
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)

    def _stop(self) -> None:
        if self._running():
            self._guard.send_signal(signal.SIGUSR1)
            if not self._wait_exit(15):
                for pid in _qemu_pids(self.run_id):
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                self._wait_exit(10)
        self._started = False


_ACTIVE: set[str] = set()
_GUARDS: dict[str, subprocess.Popen] = {}


def _cleanup_active() -> None:
    for run_id in list(_ACTIVE):
        clean(run_id)


atexit.register(_cleanup_active)


def _image_format(path: Path) -> str:
    result = subprocess.run(["qemu-img", "info", "--output=json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)["format"]


def _qemu_args(machine: VM, *, base_seed: Path, memory_mb: int, cpus: int, netdev: str) -> list[str]:
    return [
        QEMU, "-name", f"{machine.name},process={machine.name}",
        "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", str(cpus), "-m", str(memory_mb),
        "-nodefaults", "-no-user-config", "-display", "none",
        "-serial", f"file:{_opt(machine.dir / 'console.log')}",
        "-drive", f"file={_opt(machine.overlay)},if=virtio,format=qcow2,discard=unmap",
        "-drive", f"file={_opt(base_seed)},if=virtio,format=raw,readonly=on",
        "-netdev", netdev, "-device", "virtio-net-pci,netdev=n0",
        "-device", "virtio-rng-pci",
        "-qmp", f"unix:{_opt(machine.dir / 'qmp.sock')},server=on,wait=off",
        "-pidfile", str(machine.dir / "qemu.pid"),
    ]


def _vm_defaults(profile: str | None, *, restrict: bool | None, sudo: bool | None) -> tuple[bool, bool]:
    spec = _profile(profile) if profile is not None else None
    if restrict is None:
        restrict = spec is not None and spec.egress != "open"
    if sudo is None:
        sudo = spec is not None and spec.sudo
    return restrict, sudo


def _new_run_dir(run_id: str) -> Path:
    run_dir = LAB / f"{PREFIX}{run_id}"
    if len(str(run_dir / "qmp.sock")) > 100:
        raise RuntimeError(f"Đường dẫn repo quá dài cho unix socket của QEMU ({run_dir}); clone repo vào thư mục ngắn hơn")
    run_dir.mkdir(parents=True, mode=0o700)
    return run_dir


@contextmanager
def vm(profile: str | None, *, memory_mb: int | None = None, cpus: int = 2, forwards: Sequence[int] = (),
       guestfwds: Mapping[str, int] | None = None, base: Path | None = None, restrict: bool | None = None,
       sudo: bool | None = None, cloud_config: Mapping | None = None, run_id: str | None = None) -> Iterator[VM]:
    """Boot một VM từ overlay qcow2 trên golden của `profile` (hoặc trên `base`, vd. snapshot dẫn xuất của `derived`),
    chờ SSH rồi trả `VM`; luôn dọn khi ra. `memory_mb` mặc định theo hồ sơ (`Profile.memory_mb`), không hồ sơ thì 2048.

    `guestfwds` ánh xạ "ip:port" phía VM → cổng 127.0.0.1 phía host. `restrict`/`sudo` mặc định theo hồ sơ khách:
    egress `none`/`proxy` ⇒ `restrict=True` (không ra internet, không tới loopback host, trừ forward đã khai báo).
    `run_id` chỉ dùng khi thư mục lab của run id đó đã được tạo (customer_site dùng chung run id với container).
    """
    if run_id is not None and run_id not in _GUARDS:
        raise ValueError(f"run id {run_id!r} không có tiến trình canh; chỉ customer_site truyền run_id")
    restrict, sudo = _vm_defaults(profile, restrict=restrict, sudo=sudo)
    if memory_mb is None:
        memory_mb = _profile(profile).memory_mb if profile is not None else SITE_MEMORY_MB
    require_kvm()
    _require_ssh_tools()
    _require_memory(memory_mb)
    if base is None:
        if profile is None:
            raise ValueError("vm() cần profile hoặc base")
        base = require_golden(profile)
    base = Path(base).resolve()
    if not base.is_file():
        raise FileNotFoundError(base)
    owned = run_id is None
    run_id = run_id or uuid.uuid4().hex[:8]
    if owned:
        _ACTIVE.add(run_id)
    machine: VM | None = None
    guard: subprocess.Popen | None = None
    try:
        if owned:
            run_dir = _new_run_dir(run_id)
            guard = _spawn_guard(run_dir)
        else:
            run_dir, guard = LAB / f"{PREFIX}{run_id}", _GUARDS[run_id]
        key = generate_key(run_dir / "id_ed25519")
        seed = write_seed_iso(run_dir / "seed.iso", instance_id=f"{PREFIX}{run_id}",
                              public_key=key.with_name(key.name + ".pub").read_text().strip(), sudo=sudo,
                              cloud_config=cloud_config)
        subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", _image_format(base), "-b", str(base),
                        str(run_dir / "disk.qcow2")], check=True, capture_output=True, text=True)
        relay = _write_relay(run_dir) if guestfwds else None
        for attempt in range(3):
            ports = {int(guest): testkit.free_port() for guest in forwards}
            machine = VM(run_id, run_dir, testkit.free_port(), ports, guard)
            netdev = _netdev(ssh_port=machine.ssh_port, forwards=ports, guestfwds=guestfwds or {}, restrict=restrict,
                             relay=relay)
            machine._start(_qemu_args(machine, base_seed=seed, memory_mb=memory_mb, cpus=cpus, netdev=netdev))
            try:
                machine._wait_ssh()
                break
            except _PortTaken:
                machine._stop()
                if attempt == 2:
                    raise RuntimeError(f"Không tìm được cổng trống cho {machine.name} sau 3 lần thử")
        yield machine
    finally:
        if machine is not None:
            machine._stop()
        if owned:
            try:
                if guard is not None:
                    _stop_guard(guard)
                clean(run_id)
            finally:
                _ACTIVE.discard(run_id)


@dataclass
class Site:
    """Một "khách hàng" đang chạy: VM theo hồ sơ cùng dịch vụ phía host (proxy, registry, keycloak, fileshare) của đúng
    run id này. Địa chỉ không có hậu tố `_host` là địa chỉ nhìn từ VM; `_host` là cổng 127.0.0.1 phía host.
    `keycloak_client` là (client id, client secret) của client `quillo`, secret sinh mới mỗi lần chạy."""

    vm: VM
    profile: Profile
    proxy_ca: Path | None = None
    registry: str | None = None
    registry_host: str | None = None
    keycloak: str | None = None
    keycloak_host: str | None = None
    keycloak_admin: tuple[str, str] | None = None
    keycloak_client: tuple[str, str] | None = None
    fileshare: str | None = None
    fileshare_host: tuple[str, int] | None = None
    fileshare_creds: tuple[str, str] | None = None
    fileshare_dir: Path | None = None


class _SiteLab(testkit.DockerLab):
    def __init__(self, run_id: str) -> None:
        super().__init__()
        self.id = run_id
        self.network = f"{PREFIX}{run_id}"


def _require_site_images(services: Sequence[str]) -> None:
    if not testkit.docker_ready():
        pytest.skip(f"Cần Docker phía host (daemon đang chạy) cho {', '.join(services)} (testkit.DockerLab)")
    for service in services:
        testkit.Exercise.require_image(SITE_IMAGES[service])


def _site_services(spec: Profile, extra_services: Sequence[str]) -> list[str]:
    if isinstance(extra_services, str):
        raise ValueError(f"extra_services là dãy tên dịch vụ, vd. (\"keycloak\",), nhận chuỗi {extra_services!r}")
    unknown = [name for name in extra_services if name not in EXTRA_SERVICES]
    if unknown:
        raise ValueError(f"extra_services {unknown} không hợp lệ; chọn trong {EXTRA_SERVICES} "
                         "(proxy đi theo egress của hồ sơ)")
    services = list(spec.services)
    services += [name for name in dict.fromkeys(extra_services) if name not in services]
    return services


def _mount_dir(path: Path) -> Path:
    path.mkdir(mode=0o755)
    path.chmod(0o755)
    return path


def _start_keycloak(lab: _SiteLab, run_dir: Path) -> tuple[int, tuple[str, str], tuple[str, str]]:
    """Chạy Keycloak `start-dev --import-realm` với realm `lawfirm`; chưa chờ sẵn sàng (xem `_wait_keycloak`). Mật khẩu
    admin và client secret của `quillo` sinh mới, nằm trong tệp env ở thư mục lab (0700) được mount chỉ đọc, không qua
    dòng lệnh `docker run` hay `docker inspect`."""
    admin = ("admin", secrets.token_urlsafe(18))
    client = (KEYCLOAK_CLIENT_ID, secrets.token_urlsafe(24))
    root = _mount_dir(run_dir / "keycloak")
    imports = _mount_dir(root / "import")
    shutil.copyfile(KEYCLOAK_REALM_FILE, imports / KEYCLOAK_REALM_FILE.name)
    (root / "env").write_text(
        f"export KC_BOOTSTRAP_ADMIN_USERNAME={admin[0]}\n"
        f"export KC_BOOTSTRAP_ADMIN_PASSWORD={admin[1]}\n"
        f"export FDE_QUILLO_CLIENT_SECRET={client[1]}\n")
    command = ". /etc/fde-keycloak/env && exec /opt/keycloak/bin/kc.sh start-dev --import-realm"
    lab.start("keycloak", KEYCLOAK_IMAGE, "-c", command, entrypoint="/bin/sh", ports=(8080,),
              mounts=((root / "env", "/etc/fde-keycloak/env"), (imports, "/opt/keycloak/data/import")),
              env={"KC_HOSTNAME": f"http://{KEYCLOAK_ADDR}"}, memory=KEYCLOAK_MEMORY, pids_limit=1024)
    return lab.port("keycloak", 8080), admin, client


def _wait_keycloak(lab: _SiteLab, url: str, timeout: float = KEYCLOAK_WAIT) -> None:
    import requests

    discovery = f"{url}/realms/{KEYCLOAK_REALM}/.well-known/openid-configuration"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            response = requests.get(discovery, timeout=3)
            if response.status_code == 200:
                return
        except requests.RequestException:
            pass
        if not lab.running("keycloak"):
            pytest.fail(f"Container keycloak đã dừng. Log:\n{lab.logs('keycloak')[-3000:]}")
        time.sleep(0.5)
    pytest.fail(f"Keycloak chưa trả {discovery} sau {timeout:.0f} s. Log:\n{lab.logs('keycloak')[-3000:]}")


_SMB_CONF = f"""[global]
   server role = standalone server
   security = user
   passdb backend = smbpasswd
   map to guest = never
   restrict anonymous = 2
   server min protocol = SMB2_10
   disable netbios = yes
   smb ports = 445
   load printers = no
   printcap name = /dev/null
   log level = 1

[{FILESHARE_SHARE}]
   path = /shares/{FILESHARE_SHARE}
   valid users = {FILESHARE_USER}
   read only = yes
   browseable = yes
   guest ok = no
"""

_SMB_START = f"""set -eu
pw=$(sed -n 's/^password = //p' /etc/fde-samba/auth)
adduser -D -H -s /bin/false {FILESHARE_USER}
mkdir -p /var/lib/samba/private /run/samba
printf '%s\\n%s\\n' "$pw" "$pw" | smbpasswd -c /etc/fde-samba/smb.conf -s -a {FILESHARE_USER} >/dev/null
exec smbd -s /etc/fde-samba/smb.conf -F --no-process-group --debug-stdout
"""


def _start_fileshare(lab: _SiteLab, run_dir: Path) -> tuple[int, tuple[str, str], Path]:
    """Samba chỉ SMB2/3 trên 445, share `contracts` chỉ đọc cho `svc-quillo` (mật khẩu sinh mới mỗi lần chạy), nội dung
    là thư mục `fileshare` trong thư mục lab, mount chỉ đọc vào container."""
    creds = (FILESHARE_USER, secrets.token_urlsafe(18))
    share = _mount_dir(run_dir / "fileshare")
    conf = _mount_dir(run_dir / "samba")
    (conf / "smb.conf").write_text(_SMB_CONF)
    (conf / "start.sh").write_text(_SMB_START)
    (conf / "auth").write_text(f"username = {creds[0]}\npassword = {creds[1]}\n")
    lab.start("fileshare", SAMBA_IMAGE, "/etc/fde-samba/start.sh", entrypoint="/bin/sh", ports=(445,),
              mounts=((conf, "/etc/fde-samba"), (share, f"/shares/{FILESHARE_SHARE}")), memory=FILESHARE_MEMORY)
    deadline = time.monotonic() + 60
    while True:
        probe = lab.exec("fileshare", "smbclient", f"//127.0.0.1/{FILESHARE_SHARE}", "-s", "/etc/fde-samba/smb.conf",
                         "-A", "/etc/fde-samba/auth", "-c", "ls")
        if probe.returncode == 0:
            break
        if not lab.running("fileshare") or time.monotonic() > deadline:
            pytest.fail(f"Samba chưa phục vụ share {FILESHARE_SHARE}: {probe.stdout}{probe.stderr}\n"
                        f"{lab.logs('fileshare')[-2000:]}")
        time.sleep(0.3)
    return lab.port("fileshare", 445), creds, share


def _start_proxy(lab: _SiteLab, run_dir: Path, *, tls_inspection: bool) -> Path:
    command = ["mitmdump", "--listen-host", "0.0.0.0", "--listen-port", "8080"]
    if not tls_inspection:
        command += ["--ignore-hosts", ".*"]
    lab.start("proxy", MITMPROXY_IMAGE, *command, ports=(8080,), env={"PYTHONUNBUFFERED": "1"}, memory="512m")
    lab.wait_http("proxy", f"http://127.0.0.1:{lab.port('proxy', 8080)}/", timeout=60)
    deadline = time.monotonic() + 30
    while True:
        cert = lab.exec("proxy", "cat", "/home/mitmproxy/.mitmproxy/mitmproxy-ca-cert.pem")
        if cert.returncode == 0 and "END CERTIFICATE" in cert.stdout:
            break
        if time.monotonic() > deadline:
            pytest.fail(f"Không lấy được CA của mitmproxy: {cert.stderr.strip()}")
        time.sleep(0.3)
    path = run_dir / "proxy-ca.pem"
    path.write_text(cert.stdout)
    return path


def _start_registry(lab: _SiteLab) -> int:
    lab.start("registry", REGISTRY_IMAGE, ports=(5000,))
    port = lab.port("registry", 5000)
    lab.wait_http("registry", f"http://127.0.0.1:{port}/v2/", timeout=60)
    return port


K8S_WAIT = 180


def _wait_k8s(machine: VM, spec: Profile, timeout: float = K8S_WAIT) -> None:
    kubeconfig = shlex.quote(spec.k8s["kubeconfig"])
    deadline = time.monotonic() + timeout
    result = None
    while time.monotonic() < deadline:
        try:
            result = machine.ssh(f"kubectl --kubeconfig {kubeconfig} --request-timeout=5s get --raw=/readyz", timeout=30)
            if result.returncode == 0 and result.stdout.strip() == "ok":
                return
        except subprocess.TimeoutExpired:
            pass
        time.sleep(2)
    detail = f"{result.stdout}{result.stderr}" if result is not None else ""
    raise RuntimeError(f"API server k3s của {machine.name} chưa sẵn sàng sau {timeout:.0f} s: {detail.strip()}")


@contextmanager
def customer_site(profile: str, *, memory_mb: int | None = None, forwards: Sequence[int] = (),
                  base: Path | None = None, extra_services: Sequence[str] = ()) -> Iterator[Site]:
    """Dựng "khách hàng" theo hồ sơ: container proxy (mitmproxy, CA riêng mỗi lần chạy; TLS inspection theo hồ sơ)
    và/hoặc registry nội bộ phía host (chỉ 127.0.0.1, tên `fde-ex-<run_id>-*`), rồi VM với egress theo hồ sơ. Trong VM:
    proxy ở `10.0.2.100:3128`, registry ở `10.0.2.101:5000`. Một tiến trình canh cho cả run id: mọi thứ bị dọn khi ra,
    kể cả khi pytest bị SIGKILL. `memory_mb` mặc định `Profile.memory_mb`; `base` (vd. snapshot từ `derived`) thay cho
    golden, dịch vụ phía host vẫn dựng mới (registry rỗng). Hồ sơ k3s: chờ API server trả `/readyz` qua kubeconfig
    của `fde` trước khi trả `Site`.

    `extra_services` bật thêm dịch vụ phía host cho một bài mà không cần hồ sơ mới: `registry`, `keycloak` (IdP OIDC,
    realm `lawfirm`, `10.0.2.102:8080` trong VM, issuer `http://10.0.2.102:8080/realms/lawfirm` dù gọi từ host hay VM),
    `fileshare` (Samba, `//10.0.2.103/contracts` trong VM, nội dung là `Site.fileshare_dir` phía host). Keycloak được
    chờ tới khi trả discovery của realm."""
    spec = _profile(profile)
    services = _site_services(spec, extra_services)
    if memory_mb is None:
        memory_mb = spec.memory_mb
    require_golden(profile)
    _require_ssh_tools()
    _require_memory(memory_mb + (1024 if "keycloak" in services else 0))
    if services:
        _require_site_images(services)
    run_id = uuid.uuid4().hex[:8]
    _ACTIVE.add(run_id)
    try:
        run_dir = _new_run_dir(run_id)
        _GUARDS[run_id] = _spawn_guard(run_dir)
        if services:
            (run_dir / "containers").touch()
        with _SiteLab(run_id) as lab:
            guestfwds: dict[str, int] = {}
            site: dict = {}
            if "proxy" in services:
                site["proxy_ca"] = _start_proxy(lab, run_dir, tls_inspection=spec.tls_inspection)
                guestfwds[PROXY_ADDR] = lab.port("proxy", 8080)
            if "registry" in services:
                host_port = _start_registry(lab)
                guestfwds[REGISTRY_ADDR] = host_port
                site.update(registry=REGISTRY_ADDR, registry_host=f"127.0.0.1:{host_port}")
            if "keycloak" in services:
                host_port, admin, client = _start_keycloak(lab, run_dir)
                guestfwds[KEYCLOAK_ADDR] = host_port
                site.update(keycloak=f"http://{KEYCLOAK_ADDR}", keycloak_host=f"http://127.0.0.1:{host_port}",
                            keycloak_admin=admin, keycloak_client=client)
            if "fileshare" in services:
                host_port, creds, share = _start_fileshare(lab, run_dir)
                guestfwds[FILESHARE_ADDR] = host_port
                site.update(fileshare=f"//{FILESHARE_ADDR.split(':')[0]}/{FILESHARE_SHARE}",
                            fileshare_host=("127.0.0.1", host_port), fileshare_creds=creds, fileshare_dir=share)
            with vm(profile, memory_mb=memory_mb, cpus=SITE_CPUS, forwards=forwards, guestfwds=guestfwds, base=base,
                    run_id=run_id) as machine:
                if spec.k8s is not None:
                    _wait_k8s(machine, spec)
                if "keycloak" in services:
                    _wait_keycloak(lab, site["keycloak_host"])
                yield Site(machine, spec, **site)
    finally:
        try:
            guard = _GUARDS.pop(run_id, None)
            if guard is not None:
                _stop_guard(guard)
            clean(run_id)
        finally:
            _ACTIVE.discard(run_id)


def keycloak_token(site: Site, user: str, password: str) -> str:
    """Access token của `user` trong realm `lawfirm` lấy bằng password grant của client `quillo` qua cổng phía host. Chỉ
    dùng cho test (luồng thật của quillo là authorization code + PKCE); sai mật khẩu thì `requests.HTTPError`."""
    import requests

    if site.keycloak_host is None or site.keycloak_client is None:
        raise ValueError("Site này không bật keycloak; dùng customer_site(..., extra_services=(\"keycloak\",))")
    response = requests.post(
        f"{site.keycloak_host}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token",
        data={"grant_type": "password", "client_id": site.keycloak_client[0], "client_secret": site.keycloak_client[1],
              "username": user, "password": password, "scope": "openid"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["access_token"]


_RELAY_NAME = "guestfwd-relay.py"


def _processes(needle: str) -> list[tuple[int, str, str]]:
    """(pid, loại, dòng lệnh) của tiến trình thuộc `needle`; loại là "qemu", "guard" hoặc "relay"."""
    found = []
    uid = os.getuid()
    me = os.getpid()
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) == me:
            continue
        try:
            if entry.stat().st_uid != uid:
                continue
            argv = (entry / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        args = [a.decode(errors="replace") for a in argv if a]
        if not args or not any(needle in a for a in args):
            continue
        if Path(args[0]).name.startswith("qemu-system"):
            found.append((int(entry.name), "qemu", " ".join(args)[:160]))
        elif _GUARD in args:
            found.append((int(entry.name), "guard", " ".join(args[args.index(_GUARD):])[:160]))
        elif any(a.endswith(_RELAY_NAME) and needle in a for a in args):
            found.append((int(entry.name), "relay", " ".join(args)[:160]))
    return found


def _qemu_pids(run_id: str) -> list[int]:
    return [pid for pid, kind, _ in _processes(f"{PREFIX}{run_id}") if kind == "qemu"]


def _docker_names(kind: list[str], fmt: str, needle: str) -> list[str]:
    if not shutil.which("docker"):
        return []
    try:
        result = subprocess.run(["docker", *kind, "--filter", f"name={needle}", "--format", fmt],
                                capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return []
    return [name for name in result.stdout.split() if name.startswith(needle)] if result.returncode == 0 else []


def _containers(needle: str) -> list[str]:
    return _docker_names(["ps", "-a"], "{{.Names}}", needle)


def _networks(needle: str) -> list[str]:
    return _docker_names(["network", "ls"], "{{.Name}}", needle)


def capstone_tmp() -> tempfile.TemporaryDirectory:
    """Thư mục tạm lớn của bộ chấm capstone (bundle ~1,1 GB) ở `/var/tmp`, không phải tmpfs `/tmp`. Tên
    `fde-capstone-<pid>-<ngẫu nhiên>`: pytest bị SIGKILL thì thư mục còn lại, `clean_capstone_tmp` nhận ra qua pid đã chết."""
    return tempfile.TemporaryDirectory(dir=CAPSTONE_TMP, prefix=f"{CAPSTONE_TMP_PREFIX}{os.getpid()}-",
                                       ignore_cleanup_errors=True)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _capstone_tmps() -> list[tuple[Path, int | None]]:
    """Thư mục `fde-capstone-*` là thư mục thật (không phải symlink) của user hiện tại, kèm pid chủ nếu đọc được từ tên."""
    found = []
    uid = os.getuid()
    try:
        entries = sorted(CAPSTONE_TMP.glob(f"{CAPSTONE_TMP_PREFIX}*"))
    except OSError:
        return []
    for path in entries:
        try:
            info = path.lstat()
        except OSError:
            continue
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid:
            continue
        match = _CAPSTONE_TMP_NAME.match(path.name)
        found.append((path, int(match.group(1)) if match else None))
    return found


def stale_capstone_tmps() -> list[Path]:
    """Thư mục tạm capstone mà tiến trình tạo ra nó đã chết (vd. pytest bị app SIGKILL sau 300 s)."""
    return [path for path, pid in _capstone_tmps() if pid is not None and not _alive(pid)]


def clean_capstone_tmp() -> list[Path]:
    """Xoá thư mục tạm capstone sót lại của user hiện tại; không đụng thư mục của tiến trình còn sống."""
    removed = []
    for path in stale_capstone_tmps():
        shutil.rmtree(path, ignore_errors=True)
        if not path.exists():
            removed.append(path)
    return removed


def leftovers(run_id: str | None = None) -> list[str]:
    """Tiến trình QEMU, thư mục lab (overlay, seed, key) và container còn sót. `run_id=None` chỉ để báo cáo, và báo thêm
    thư mục tạm capstone `/var/tmp/fde-capstone-*` sót lại (pid chủ đã chết hoặc không đọc được từ tên)."""
    needle = f"{PREFIX}{run_id}" if run_id else PREFIX
    found = [f"process {pid}: {line}" for pid, _, line in _processes(needle)]
    if LAB.is_dir():
        found += sorted(str(path) for path in LAB.iterdir() if path.name.startswith(needle))
    found += [f"container {name}" for name in _containers(needle)]
    found += [f"network {name}" for name in _networks(needle)]
    if run_id is None:
        for path, pid in _capstone_tmps():
            if pid is None:
                found.append(f"capstone tmp {path} (tên không có pid; xoá tay khi chắc không phiên nào đang dùng)")
            elif not _alive(pid):
                found.append(f"capstone tmp {path} (tiến trình {pid} đã chết; dọn: python -m fdekit clean-tmp)")
    return found


def clean(run_id: str) -> None:
    """Dọn mọi thứ của đúng một run id: tiến trình QEMU, thư mục lab, container `fde-ex-<run_id>*`."""
    if not _RUN_ID.match(run_id or ""):
        raise ValueError(f"run id phải là 8 ký tự hex, nhận {run_id!r}")
    needle = f"{PREFIX}{run_id}"
    for sig, wait in ((signal.SIGTERM, 5.0), (signal.SIGKILL, 5.0)):
        pids = [pid for pid, _, _ in _processes(needle)]
        for pid in pids:
            try:
                os.kill(pid, sig)
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + wait
        while pids and _processes(needle) and time.monotonic() < deadline:
            time.sleep(0.1)
    shutil.rmtree(LAB / needle, ignore_errors=True)
    for command, names in ((["rm", "-f"], _containers(needle)), (["network", "rm"], _networks(needle))):
        if names:
            try:
                subprocess.run(["docker", *command, *names], capture_output=True, timeout=60)
            except (OSError, subprocess.SubprocessError) as error:
                print(f"Không xoá được {names}: {error}", file=sys.stderr)


DERIVED_DIR = SETUP / "derived"
_DERIVED_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,47}")
_TREE_SKIP = frozenset({"__pycache__", ".pytest_cache", ".git", ".venv", "node_modules", ".mypy_cache", ".ruff_cache"})


def _derived_root() -> Path:
    return CACHE / "derived"


def _golden_sha(path: Path) -> str:
    """sha256 của golden, nhớ trong tệp `<golden>.sha256` theo inode, kích thước, mtime, ctime (golden vài GB, chỉ được
    thay bằng `os.replace` nên đổi golden là đổi inode)."""
    marker = path.with_name(path.name + ".sha256")
    info = path.stat()
    stamp = f"{info.st_ino} {info.st_size} {info.st_mtime_ns} {info.st_ctime_ns}"
    try:
        sha, seen = marker.read_text().split(" ", 1)
        if seen.strip() == stamp:
            return sha
    except (OSError, ValueError):
        pass
    sha = _sha256(path)
    try:
        marker.write_text(f"{sha} {stamp}")
    except OSError:
        pass
    return sha


def _tree_sha(root: Path) -> str:
    digest = hashlib.sha256()
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in _TREE_SKIP)
        for name in sorted(files):
            if name.endswith((".pyc", ".pyo")):
                continue
            path = Path(current) / name
            digest.update(f"{path.relative_to(root).as_posix()}\0{_sha256(path)}\n".encode())
    return digest.hexdigest()


def _input_line(item: Path | str) -> str:
    if isinstance(item, str):
        return "str " + json.dumps(item, ensure_ascii=False)
    path = Path(item)
    if path.is_file():
        return f"file {_sha256(path)}"
    if path.is_dir():
        return f"dir {_tree_sha(path)}"
    raise FileNotFoundError(f"không có tệp/thư mục đầu vào {path}")


def _resolve_input(item: Path | str) -> Path | str:
    if isinstance(item, Path) and not item.is_absolute():
        return ROOT / item
    return item


@dataclass(frozen=True)
class DerivedSpec:
    """Snapshot dẫn xuất: golden của `profile` sau khi `build(target)` chạy lời giải tham chiếu trên nó. `target` là
    `VM` (hoặc `Site` khi `site`, có thêm dịch vụ phía host `services` lúc dựng). Khoá cache gồm sha golden, tệp đăng ký `source` và từng phần tử `inputs` theo thứ tự
    (`Path`: sha nội dung tệp/cây thư mục, `str`: chính chuỗi)."""

    name: str
    profile: str
    build: Callable[[VM | Site], None] | None
    inputs: tuple[Path | str, ...] = ()
    memory_mb: int | None = None
    site: bool = False
    source: Path | None = None
    services: tuple[str, ...] = ()

    @property
    def key_inputs(self) -> tuple[Path | str, ...]:
        return ((self.source,) if self.source is not None else ()) + self.inputs

    def key(self) -> str:
        golden = golden_path(self.profile)
        if not golden.is_file():
            raise FileNotFoundError(f"chưa có golden {golden}")
        lines = [f"golden {_golden_sha(golden)}"] + [_input_line(item) for item in self.key_inputs]
        return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:12]

    def path(self) -> Path:
        return _derived_root() / f"{self.name}-{self.key()}.qcow2"

    def cached(self) -> list[Path]:
        pattern = re.compile(rf"{re.escape(self.name)}-[0-9a-f]{{12}}\.qcow2")
        root = _derived_root()
        return sorted(p for p in root.iterdir() if pattern.fullmatch(p.name)) if root.is_dir() else []


def _load_derived(path: Path) -> DerivedSpec:
    """Nạp `setup/fde/derived/<tên>.py`: hằng `PROFILE`, `INPUTS` (`Path` tương đối gốc repo hoặc tuyệt đối: băm nội
    dung; `str`: băm chính chuỗi, vd. version hay digest image), `SITE`, `MEMORY_MB`, tuỳ chọn `SERVICES` (dịch vụ phía
    host thêm cho `customer_site` lúc dựng, chỉ khi `SITE`) và hàm `build(target)`."""
    name = path.stem
    if not _DERIVED_NAME.fullmatch(name):
        raise ValueError(f"{path}: tên snapshot dẫn xuất chỉ gồm a-z, 0-9, '-'")
    loader = importlib.util.spec_from_file_location(f"fdekit_derived_{name.replace('-', '_')}", path)
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    profile = getattr(module, "PROFILE", None)
    if profile not in PROFILES:
        raise ValueError(f"{path}: PROFILE={profile!r} không phải hồ sơ khách ({', '.join(sorted(PROFILES))})")
    build = getattr(module, "build", None)
    if not callable(build):
        raise ValueError(f"{path}: thiếu hàm build(target)")
    raw = getattr(module, "INPUTS", [])
    if isinstance(raw, (str, Path)) or not all(isinstance(item, (str, Path)) for item in raw):
        raise ValueError(f"{path}: INPUTS phải là list đường dẫn/chuỗi, nhận {raw!r}")
    inputs = tuple(_resolve_input(item) for item in raw)
    site = getattr(module, "SITE", False)
    memory_mb = getattr(module, "MEMORY_MB", None)
    if not isinstance(site, bool) or not (memory_mb is None or isinstance(memory_mb, int) and 512 <= memory_mb <= 5120):
        raise ValueError(f"{path}: SITE phải là bool, MEMORY_MB là None hoặc số nguyên 512–5120")
    services = getattr(module, "SERVICES", ())
    if isinstance(services, str) or not isinstance(services, (tuple, list)) \
            or any(item not in EXTRA_SERVICES for item in services) or (services and not site):
        raise ValueError(f"{path}: SERVICES là dãy tên trong {EXTRA_SERVICES} và chỉ dùng khi SITE = True, "
                         f"nhận {services!r}")
    return DerivedSpec(name, profile, build, inputs, memory_mb, site, path, tuple(services))


DERIVED: dict[str, DerivedSpec] = {path.stem: _load_derived(path) for path in sorted(DERIVED_DIR.glob("*.py"))}


def _derive_command(name: str) -> str:
    return f"uv run python -m fdekit derive {name}"


def _derived_spec(name: str, profile: str | None, build: Callable[[VM | Site], None] | None,
                  inputs: Sequence[Path | str] | None, memory_mb: int | None, site: bool) -> DerivedSpec:
    if name in DERIVED:
        spec = DERIVED[name]
        given = {"profile": profile, "inputs": None if inputs is None else tuple(map(_resolve_input, inputs)),
                 "memory_mb": memory_mb}
        registered = {"profile": spec.profile, "inputs": spec.inputs, "memory_mb": spec.memory_mb}
        clash = [key for key, value in given.items() if value is not None and value != registered[key]]
        if clash or (site and not spec.site):
            raise ValueError(f"derived('{name}') khác đăng ký trong {spec.source} ở {', '.join(clash or ['site'])}; "
                             f"gọi fdekit.derived('{name}') không kèm tham số")
        return spec
    raise ValueError(f"Snapshot dẫn xuất '{name}' chưa đăng ký: tạo {DERIVED_DIR / (name + '.py')} (PROFILE, INPUTS, "
                     f"SITE, MEMORY_MB, build) để `python -m fdekit derive {name}` dựng được")


def derived(name: str, profile: str | None = None, build: Callable[[VM | Site], None] | None = None, *,
            inputs: Sequence[Path | str] | None = None, memory_mb: int | None = None, site: bool = False) -> Path:
    """Đường dẫn qcow2 của snapshot dẫn xuất `name` (`CACHE/derived/<name>-<key>.qcow2`) để boot bằng
    `vm(profile, base=...)`/`customer_site(profile, base=...)`. Không bao giờ dựng: thiếu golden, thiếu đầu vào, chưa
    dựng hay đã cũ (đầu vào đổi nên khoá đổi) thì skip kèm đúng lệnh cần chạy. Tên đã đăng ký trong
    `setup/fde/derived/` thì chỉ cần `derived(name)`; truyền tham số khác đăng ký là lỗi. Tên chưa đăng ký là
    `ValueError` (CLI chỉ dựng được tên đã đăng ký)."""
    spec = _derived_spec(name, profile, build, inputs, memory_mb, site)
    require_golden(spec.profile)
    command = _derive_command(name)
    try:
        path = spec.path()
    except FileNotFoundError as error:
        pytest.skip(f"Thiếu đầu vào của snapshot dẫn xuất '{name}': {error}. Có đủ đầu vào rồi chạy: {command}")
    if path.is_file():
        return path
    if spec.cached():
        pytest.skip(f"Snapshot dẫn xuất '{name}' đã cũ (golden, lời giải tham chiếu hoặc đầu vào đã đổi). "
                    f"Chạy lại: {command}")
    pytest.skip(f"Chưa có snapshot dẫn xuất '{name}'. Chạy một lần: {command}")


def _seal_derived(machine: VM, golden: Path, dest: Path) -> None:
    machine.ssh(": > ~/.ssh/authorized_keys; rm -f ~/.bash_history", timeout=60)
    machine.shutdown()
    subprocess.run(["qemu-img", "convert", "-O", "qcow2", "-F", _image_format(golden), "-B", str(golden.resolve()),
                    str(machine.overlay), str(dest)], check=True, capture_output=True, text=True)


def _build_derived(spec: DerivedSpec, *, force: bool = False) -> Path:
    """Dựng snapshot dẫn xuất (chỉ CLI `derive` và test tự kiểm gọi): dựng golden nếu thiếu, boot `vm`/`customer_site`
    theo hồ sơ, chạy `spec.build`, xoá key SSH của lần dựng, tắt sạch rồi ghi qcow2 chỉ chứa phần khác golden
    (backing file là golden). Bản cũ của cùng tên bị xoá. Dịch vụ phía host (registry…) không nằm trong snapshot."""
    if spec.build is None:
        raise ValueError(f"Snapshot dẫn xuất '{spec.name}' không có hàm build")
    golden = prepare(spec.profile)
    root = _derived_root()
    root.mkdir(parents=True, exist_ok=True)
    with (root / f".{spec.name}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = spec.path()
        if path.is_file() and not force:
            return path
        memory_mb = spec.memory_mb or _profile(spec.profile).memory_mb
        part = path.with_name(path.name + ".part")
        try:
            if spec.site:
                with customer_site(spec.profile, memory_mb=memory_mb, extra_services=spec.services) as site:
                    spec.build(site)
                    _seal_derived(site.vm, golden, part)
            else:
                with vm(spec.profile, memory_mb=memory_mb) as machine:
                    spec.build(machine)
                    _seal_derived(machine, golden, part)
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)
        for old in spec.cached():
            if old != path:
                old.unlink(missing_ok=True)
    return path


PC_SKIP = "Bài GPU tuỳ chọn: đặt FDE_PC_SSH=user@host trong setup/.env (xem setup/fde/README.md mục PC GPU)"
_PC_TARGET = re.compile(r"[A-Za-z0-9._][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9.-]*")
_CUDA = re.compile(r"CUDA Version:\s*([0-9.]+)")


@dataclass(frozen=True)
class PC:
    """PC có GPU của người học (`FDE_PC_SSH=user@host`), SSH bằng khoá người học tự cấu hình. fdekit chỉ ghi và dọn
    trong `~/fde-ex-<run_id>` trên PC (`workdir`), không đụng gì khác."""

    target: str
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    def __post_init__(self) -> None:
        if not _RUN_ID.fullmatch(self.run_id):
            raise ValueError(f"run id phải là 8 ký tự hex, nhận {self.run_id!r}")
        if not _PC_TARGET.fullmatch(self.target):
            raise ValueError(f"PC target phải có dạng user@host, nhận {self.target!r}")

    @property
    def workdir(self) -> str:
        return f"{PREFIX}{self.run_id}"

    def ssh(self, cmd: str, *, timeout: float = 60, check: bool = False) -> subprocess.CompletedProcess:
        """`cmd` là một chuỗi shell chạy trên PC; phần nào không tin cậy phải `shlex.quote` trước."""
        result = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", self.target, cmd],
                                capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        if check and result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, cmd, result.stdout, result.stderr)
        return result

    def gpu(self) -> dict:
        """GPU đầu tiên theo `nvidia-smi --query-gpu`: name, memory_mb, driver, cuda (bản CUDA driver hỗ trợ)."""
        result = self.ssh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader,nounits"
                          " && nvidia-smi", timeout=60)
        if result.returncode != 0:
            raise RuntimeError(f"nvidia-smi trên {self.target} lỗi ({result.returncode}): "
                               f"{(result.stdout + result.stderr).strip()}")
        return _parse_gpu(result.stdout)

    def cleanup(self) -> None:
        self.ssh(f"rm -rf -- ~/{self.workdir}", timeout=60)

    def __enter__(self) -> PC:
        return self

    def __exit__(self, *exc: object) -> None:
        self.cleanup()


def _parse_gpu(text: str) -> dict:
    name, memory, driver = (part.strip() for part in text.splitlines()[0].split(","))
    cuda = _CUDA.search(text)
    return {"name": name, "memory_mb": int(float(memory)), "driver": driver, "cuda": cuda.group(1) if cuda else None}


def require_pc() -> PC:
    """PC GPU tuỳ chọn; `FDE_PC_SSH` chưa đặt (hoặc không có dạng user@host) thì skip. Không kết nối thử."""
    value = os.environ.get("FDE_PC_SSH", "").strip()
    if not value:
        pytest.skip(PC_SKIP)
    if not _PC_TARGET.fullmatch(value):
        pytest.skip(f"FDE_PC_SSH={value!r} không có dạng user@host. {PC_SKIP}")
    return PC(value)


def _derived_status(spec: DerivedSpec) -> str:
    if not golden_path(spec.profile).is_file():
        return f"chưa có golden {spec.profile}"
    try:
        path = spec.path()
    except FileNotFoundError as error:
        return f"thiếu đầu vào: {error}"
    if path.is_file():
        return f"có {path}"
    return "đã cũ" if spec.cached() else "chưa dựng"


def _derive_cli(name: str | None, *, force: bool, listing: bool) -> int:
    if listing:
        for spec in DERIVED.values():
            print(f"{spec.name}\t{spec.profile}\t{_derived_status(spec)}")
        return 0
    if name not in DERIVED:
        print(f"Không có snapshot dẫn xuất '{name}'. Có: {', '.join(sorted(DERIVED)) or '(chưa có)'} "
              f"(đăng ký ở {DERIVED_DIR}/<tên>.py)", file=sys.stderr)
        return 2
    started = time.monotonic()
    try:
        path = _build_derived(DERIVED[name], force=force)
    except pytest.skip.Exception as error:
        print(error.msg, file=sys.stderr)
        return 2
    except (RuntimeError, ValueError, subprocess.SubprocessError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    size = path.stat().st_size / 1024 ** 3
    print(f"{path} ({size:.2f} GiB, {time.monotonic() - started:.0f} s)")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fdekit", description="VM khách hàng cho track FDE")
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare", help="dựng golden image của một hồ sơ khách")
    prep.add_argument("profile")
    prep.add_argument("--force", action="store_true")
    commands.add_parser("leftovers", help="liệt kê tiến trình QEMU, overlay, container/network fde-ex-* còn sót")
    cleaner = commands.add_parser("clean", help="dọn mọi thứ của một run id")
    cleaner.add_argument("run_id")
    commands.add_parser("clean-tmp", help="xoá /var/tmp/fde-capstone-* của bạn mà tiến trình tạo ra nó đã chết")
    derive = commands.add_parser("derive", help="dựng snapshot dẫn xuất đã đăng ký trong setup/fde/derived/")
    derive.add_argument("name", nargs="?")
    derive.add_argument("--force", action="store_true")
    derive.add_argument("--list", action="store_true", help="liệt kê snapshot đã đăng ký và trạng thái cache")
    args = parser.parse_args(argv)
    if args.command == "derive":
        return _derive_cli(args.name, force=args.force, listing=args.list)
    if args.command == "prepare":
        started = time.monotonic()
        try:
            golden = prepare(args.profile, force=args.force)
        except UnknownProfile as error:
            print(error.args[0], file=sys.stderr)
            return 2
        except pytest.skip.Exception as error:
            print(error.msg, file=sys.stderr)
            return 2
        except (RuntimeError, subprocess.SubprocessError, OSError) as error:
            print(error, file=sys.stderr)
            return 1
        size = golden.stat().st_size / 1024 ** 3
        print(f"{golden} ({size:.2f} GiB, {time.monotonic() - started:.0f} s)")
        return 0
    if args.command == "clean-tmp":
        for path in clean_capstone_tmp():
            print(f"đã xoá {path}")
    if args.command == "clean":
        try:
            clean(args.run_id)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
    remaining = leftovers(getattr(args, "run_id", None))
    print("\n".join(remaining) if remaining else "Không còn gì sót lại")
    return 0


if __name__ == "__main__":
    sys.exit(main())
