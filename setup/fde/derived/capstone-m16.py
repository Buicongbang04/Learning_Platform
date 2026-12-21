"""Capstone M16: `insurer` (5120 MB) đã cài quillo 1.0.0 bằng Podman rootless theo lời giải tham chiếu (`make bundle` +
`make install SITE=insurer`, không registry nên image nạp tại chỗ), unit `quillo.service` của user `fde` đã enable nên
quillo tự lên lại khi boot (linger). Đã nạp 4 hợp đồng CUAD ngắn của `DOCS` qua `POST /api/documents` (nội dung tất
định); bundle ở `/home/fde/bundle` đã xoá.

Dựng bằng `tracks/fde/capstone/solutions/project` (không phải repo của người học)."""

import hashlib
import json
import shlex
import subprocess
from pathlib import Path

PROFILE = "insurer"
VERSION = "1.0.0"
PROJECT = Path("tracks/fde/capstone/solutions/project")
BUNDLE = Path(f"tracks/fde/product/dist/quillo-{VERSION}.tar")
COMPOSE = Path("data/raw/fde-tools/docker-compose-v5.6.1/docker-compose-linux-x86_64")
COMPOSE_SHA256 = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
CUAD = Path("data/raw/cuad/CUAD_v1/CUAD_v1.json")
INPUTS = [PROJECT / "Makefile", PROJECT / "delivery", PROJECT / "sites" / f"{PROFILE}.conf", BUNDLE, CUAD,
          COMPOSE_SHA256]
SITE = False
MEMORY_MB = 5120
REMOTE_BUNDLE = "/home/fde/bundle"
REMOTE_DOCS = "/home/fde/m16-docs"
DOCS = {
    "reinsurance/Hosting Agreement Galacticomm.txt": "GALACTICOMMTECHNOLOGIESINC_11_07_1997-EX-10.46-WEB HOSTING AGREEMENT",
    "reinsurance/Outsourcing Agreement United National.txt":
        "UNITEDNATIONALBANCORP_03_03_1999-EX-99-Outsourcing Agreement with the BISYS Group, Inc.",
    "claims/Maintenance Agreement Netzee.txt": "NETZEEINC_11_14_2002-EX-10.3-MAINTENANCE AGREEMENT",
    "claims/Reseller Agreement Salesforce.txt":
        "SalesforcecomInc_20171122_10-Q_EX-10.1_10961535_EX-10.1_Reseller Agreement",
}
COUNT_DOCS = "podman exec quillo-db-1 psql -X -q -At -U quillo -d quillo -c 'SELECT count(*) FROM documents'"


def cuad_texts(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))["data"]
    return {entry["title"]: entry["paragraphs"][0]["context"] for entry in data}


def contract_bytes(text: str) -> bytes:
    return (text.strip() + "\n").encode("utf-8")


def _make(project: Path, *args: str, timeout: float) -> None:
    done = subprocess.run(["make", "--no-print-directory", "-C", str(project), *args], capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        raise RuntimeError(f"make {args[0]} lỗi ({done.returncode}):\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")


def _ssh(vm, cmd: str, what: str, timeout: float = 120) -> str:
    done = vm.ssh(cmd, timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(f"{what} lỗi ({done.returncode}):\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    return done.stdout


def build(vm):
    import fdekit

    project = fdekit.ROOT / PROJECT
    tar = fdekit.ROOT / BUNDLE
    with tar.open("rb") as handle:
        sha = hashlib.file_digest(handle, "sha256").hexdigest()
    cuad = cuad_texts(fdekit.ROOT / CUAD)
    with fdekit.capstone_tmp() as tmp:
        bundle = Path(tmp) / "bundle"
        _make(project, "bundle", f"SITE={PROFILE}", f"BUNDLE_DIR={bundle}", f"QUILLO_RELEASE_DIR={tar.parent}",
              f"QUILLO_RELEASE_SHA256={sha}", f"COMPOSE_BIN={fdekit.ROOT / COMPOSE}", timeout=300)
        vm.put(bundle, REMOTE_BUNDLE)
        _make(project, "install", f"SITE={PROFILE}", f"SSH={shlex.join(vm.ssh_command())}",
              f"REMOTE_BUNDLE={REMOTE_BUNDLE}", timeout=600)
        docs = Path(tmp) / "docs"
        for n, (rel, title) in enumerate(DOCS.items()):
            path = docs / str(n) / Path(rel).name
            path.parent.mkdir(parents=True)
            path.write_bytes(contract_bytes(cuad[title]))
        vm.put(docs, REMOTE_DOCS)
    for n, rel in enumerate(DOCS):
        folder, name = rel.split("/", 1)
        _ssh(vm, "token=$(sed -n 's/^QUILLO_ADMIN_TOKEN=//p' ~/quillo/quillo.env) && curl -q -fsS --noproxy '*' -m 280 "
                 "-o /dev/null -H \"Authorization: Bearer $token\" "
                 f"-F {shlex.quote(f'file=@{REMOTE_DOCS}/{n}/{name}')} -F {shlex.quote(f'folder={folder}')} "
                 "http://127.0.0.1:18080/api/documents", f"nạp {rel}", timeout=300)
    count = _ssh(vm, COUNT_DOCS, "đếm tài liệu").strip()
    if count != str(len(DOCS)):
        raise RuntimeError(f"quillo có {count!r} tài liệu sau khi nạp, cần {len(DOCS)}")
    _ssh(vm, f"rm -rf {REMOTE_BUNDLE} {REMOTE_DOCS} && systemctl --user stop quillo.service", "dọn bundle, dừng quillo")
