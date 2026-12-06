"""Module 10 (prototype nhanh cho khách): `lawfirm-staging` (3072 MB) đã chạy quillo 1.0.0 bằng compose, chưa bật
extension nào.

Cài theo mục "Cài từ bundle" của README sản phẩm: binary compose v5.6.1 đã ghim ở `~/.docker/cli-plugins/` của `fde`
(máy không có plugin compose), bundle đã giải nén ở `/home/fde/quillo-1.0.0` (thư mục `images/` và tar đã xoá),
`QUILLO_BIND=0.0.0.0` để cổng forward của QEMU tới được api. Phòng Pháp chế đã nạp 6 hợp đồng (văn bản CUAD v1,
CC BY 4.0, The Atticus Project) vào thư mục `hop-dong/` qua inbox.

Dựng bằng `10-rapid-prototyping-lawfirm.sh`."""

import hashlib
import io
import json
import shlex
import tarfile
import time
from pathlib import Path

PROFILE = "lawfirm-staging"
VERSION = "1.0.0"
BUNDLE = Path("tracks/fde/product/dist/quillo-1.0.0.tar")
SCRIPT = Path("setup/fde/derived/10-rapid-prototyping-lawfirm.sh")
COMPOSE = Path("data/raw/fde-tools/docker-compose-v5.6.1/docker-compose-linux-x86_64")
COMPOSE_SHA256 = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
CUAD = Path("data/raw/cuad/CUAD_v1/CUAD_v1.json")
FOLDER = "hop-dong"
CONTRACTS = {
    "Distributor Agreement Lucid.txt": "LUCIDINC_04_15_2011-EX-10.9-DISTRIBUTOR AGREEMENT",
    "Cooperation Agreement Tuniu.txt": "TUNIUCORP_03_06_2014-EX-10-COOPERATION AGREEMENT",
    "Sponsorship Agreement Tickets.com.txt": "TICKETSCOMINC_06_22_1999-EX-10.22-SPONSORSHIP AGREEMENT",
    "Reseller Agreement Bravatek.txt":
        "BravatekSolutionsInc_20170418_8-K_EX-10.1_10205739_EX-10.1_Reseller Agreement",
    "Distributor Agreement Blackbox.txt": "BLACKBOXSTOCKSINC_08_05_2014-EX-10.1-DISTRIBUTOR AGREEMENT",
    "Affiliate Agreement Steel Vault.txt": "SteelVaultCorp_20081224_10-K_EX-10.16_3074935_EX-10.16_Affiliate Agreement",
}
INPUTS = [BUNDLE, SCRIPT, COMPOSE_SHA256, CUAD, json.dumps(CONTRACTS, sort_keys=True)]
SITE = False
MEMORY_MB = 3072


def contracts_tar() -> bytes:
    import fdekit

    data = json.loads((fdekit.ROOT / CUAD).read_text(encoding="utf-8"))["data"]
    texts = {entry["title"]: entry["paragraphs"][0]["context"] for entry in data}
    buffer = io.BytesIO()
    old = time.time() - 86400
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for name, title in sorted(CONTRACTS.items()):
            body = texts[title].encode("utf-8")
            info = tarfile.TarInfo(f"{FOLDER}/{name}")
            info.size, info.mtime, info.mode = len(body), old, 0o644
            tar.addfile(info, io.BytesIO(body))
    return buffer.getvalue()


def build(target):
    import tempfile

    import fdekit

    compose = fdekit.ROOT / COMPOSE
    if not compose.is_file() or hashlib.sha256(compose.read_bytes()).hexdigest() != COMPOSE_SHA256:
        raise RuntimeError(f"Thiếu {COMPOSE} đúng sha256 {COMPOSE_SHA256}; tải theo mục '0. Cài đặt' của module 03")
    target.ssh("mkdir -p ~/.docker/cli-plugins", timeout=60, check=True)
    target.put(compose, "/home/fde/.docker/cli-plugins/docker-compose")
    target.put(fdekit.ROOT / BUNDLE, f"/home/fde/quillo-{VERSION}.tar")
    target.put(fdekit.ROOT / SCRIPT, "/home/fde/quillo-compose.sh")
    with tempfile.TemporaryDirectory() as work:
        seed = Path(work) / "contracts.tar"
        seed.write_bytes(contracts_tar())
        target.put(seed, "/home/fde/contracts.tar")
    done = target.ssh(f"chmod 0755 ~/.docker/cli-plugins/docker-compose && sh /home/fde/quillo-compose.sh {VERSION} "
                      "&& rm /home/fde/quillo-compose.sh", timeout=900)
    if done.returncode != 0:
        raise RuntimeError(f"quillo-compose.sh lỗi ({done.returncode}):\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")
    quillo = f"/home/fde/quillo-{VERSION}"
    count = (f"t=$(sed -n 's/^QUILLO_ADMIN_TOKEN=//p' {quillo}/.env); "
             "curl -fsS --noproxy '*' -m 20 -H \"Authorization: Bearer $t\" http://127.0.0.1:18080/api/documents")
    deadline = time.monotonic() + 1200
    while True:
        listed = target.ssh(count, timeout=60)
        pending = target.ssh(f"sudo -n find {shlex.quote(quillo)}/inbox -maxdepth 2 -type f -not -path '*/done/*' "
                             "-not -path '*/failed/*' | wc -l", timeout=60).stdout.strip()
        try:
            docs = json.loads(listed.stdout) if listed.returncode == 0 else []
        except json.JSONDecodeError:
            docs = []
        if len(docs) >= len(CONTRACTS) and pending == "0":
            break
        if time.monotonic() > deadline:
            raise RuntimeError(f"Worker chưa nạp đủ {len(CONTRACTS)} hợp đồng sau 1200 s: {len(docs)} tài liệu, "
                               f"{pending} tệp còn trong inbox")
        time.sleep(5)
    failed = target.ssh(f"sudo -n find {shlex.quote(quillo)}/inbox/failed -type f | wc -l", timeout=60).stdout.strip()
    if failed not in ("", "0"):
        raise RuntimeError(f"{failed} hợp đồng vào inbox/failed")
    print(target.ssh("df -B1 / | tail -n 1", timeout=60).stdout.strip())
