"""Capstone M07 → M08, M09: `lawfirm-prod` (5120 MB) chạy quillo 1.0.0 bằng Helm trong namespace `quillo` theo lời giải
tham chiếu của M07: IT đã áp `integration/idp-request.json` (mapper nhóm), SSO + ACL bật, Secret `quillo-oidc` và
`quillo-connector-smb`, CronJob `quillo-connector` đã nạp đủ 6 hợp đồng CUAD của `SHARE` (đường dẫn trên share giữ
nguyên, nội dung tất định nên bài sau dựng lại đúng share đó và connector thấy "không đổi").

Snapshot chỉ chứa đĩa VM: Keycloak và file share của lần boot sau sinh client secret, mật khẩu mới, nên hai Secret trong
namespace mang giá trị của lần dựng. Vì vậy CronJob để `suspend: true` (không chạy bằng mật khẩu cũ ngay lúc boot); bài
sau cập nhật Secret (hoặc `make deploy SECRETS_DIR=...`), dựng lại share bằng `share_files()` rồi bỏ suspend. Job của
lần dựng đã xoá; bundle ở `/home/fde/bundle` đã xoá.

Dựng bằng `tracks/fde/capstone/solutions/project` (không phải repo của người học)."""

import hashlib
import json
import shlex
import subprocess
import time
from pathlib import Path

PROFILE = "lawfirm-prod"
VERSION = "1.0.0"
PROJECT = Path("tracks/fde/capstone/solutions/project")
BUNDLE = Path(f"tracks/fde/product/dist/quillo-{VERSION}.tar")
COMPOSE = Path("data/raw/fde-tools/docker-compose-v5.6.1/docker-compose-linux-x86_64")
COMPOSE_SHA256 = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
CUAD = Path("data/raw/cuad/CUAD_v1/CUAD_v1.json")
INPUTS = [PROJECT / "Makefile", PROJECT / "delivery", PROJECT / "deploy", PROJECT / "connector",
          PROJECT / "integration", PROJECT / "sites" / f"{PROFILE}.conf", BUNDLE, CUAD, COMPOSE_SHA256]
SITE = True
SERVICES = ("keycloak", "fileshare")
MEMORY_MB = 5120
REMOTE_BUNDLE = "/home/fde/bundle"
SHARE = {
    "legal/IP Agreement Verso.txt": "VERSOTECHNOLOGIESINC_12_28_2007-EX-99.3-INTELLECTUAL PROPERTY AGREEMENT",
    "legal/Franchise Agreement RGC.txt": "RgcResourcesInc_20151216_8-K_EX-10.3_9372751_EX-10.3_Franchise Agreement",
    "legal/Strategic Alliance XLI.txt": "XLITECHNOLOGIES,INC_12_02_2015-EX-10.02-STRATEGIC ALLIANCE AGREEMENT",
    "finance/Supply Agreement Gridiron.txt": "GRIDIRONBIONUTRIENTS,INC_02_05_2020-EX-10.3-SUPPLY AGREEMENT",
    "finance/Services Agreement TransMontaigne.txt": "TRANSMONTAIGNEPARTNERSLLC_03_13_2020-EX-10.9-SERVICES AGREEMENT",
    "board/Liquidity Agreement PrimeEnergy.txt":
        "PRIMEENERGYRESOURCESCORP_04_02_2007-EX-10.28-COMPLETION AND LIQUIDITY MAINTENANCE AGREEMENT",
}
INGEST_WAIT = 240
COUNT_DOCS = ("kubectl -n quillo exec deploy/quillo-api -c api -- python -c \"import json, os, urllib.request; "
              "r = urllib.request.Request('http://127.0.0.1:8080/api/documents', headers={'Authorization': 'Bearer ' + "
              "os.environ['QUILLO_ADMIN_TOKEN']}); print(len(json.load(urllib.request.urlopen(r, timeout=20))))\"")


def cuad_texts(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))["data"]
    return {entry["title"]: entry["paragraphs"][0]["context"] for entry in data}


def contract_bytes(text: str) -> bytes:
    return (text.strip() + "\n").encode("utf-8")


def share_files(cuad: dict[str, str]) -> dict[str, bytes]:
    """Nội dung share lúc dựng snapshot (đường dẫn → byte), để bài sau dựng lại đúng share đó."""
    return {rel: contract_bytes(cuad[title]) for rel, title in SHARE.items()}


def write_share(root: Path, files: dict[str, bytes]) -> None:
    for rel, data in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.parent.chmod(0o755)
        path.write_bytes(data)
        path.chmod(0o644)


def _make(project: Path, *args: str, timeout: float) -> None:
    done = subprocess.run(["make", "--no-print-directory", "-C", str(project), *args], capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        raise RuntimeError(f"make {args[0]} lỗi ({done.returncode}):\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")


def _apply_idp_request(site, path: Path) -> None:
    """IT áp yêu cầu Keycloak của lời giải tham chiếu (cùng ba loại thay đổi mà bộ chấm M07 nhận). Bản sao của
    `capstonekit.apply_idp_request` (lỗi là exception thay vì `pytest.fail`): tệp đăng ký snapshot chạy từ CLI
    `fdekit derive`, không import bộ chấm capstone; sửa một bên thì sửa cả bên kia."""
    import requests

    import fdekit

    changes = json.loads(path.read_text(encoding="utf-8"))["changes"]
    login = requests.post(f"{site.keycloak_host}/realms/master/protocol/openid-connect/token",
                          data={"grant_type": "password", "client_id": "admin-cli", "username": site.keycloak_admin[0],
                                "password": site.keycloak_admin[1]}, timeout=30)
    login.raise_for_status()
    auth = {"Authorization": f"Bearer {login.json()['access_token']}"}
    base = f"{site.keycloak_host}/admin/realms/{fdekit.KEYCLOAK_REALM}"
    [client] = requests.get(f"{base}/clients", params={"clientId": "quillo"}, headers=auth, timeout=30).json()
    url = f"{base}/clients/{client['id']}"
    for change in changes:
        if change["type"] == "add-protocol-mapper":
            done = requests.post(f"{url}/protocol-mappers/models", headers=auth, json=change["mapper"], timeout=30)
        elif change["type"] == "add-default-client-scope":
            scopes = requests.get(f"{base}/client-scopes", headers=auth, timeout=30).json()
            [scope] = [s for s in scopes if s.get("name") == change["scope"]]
            done = requests.put(f"{url}/default-client-scopes/{scope['id']}", headers=auth, timeout=30)
        else:
            current = requests.get(url, headers=auth, timeout=30).json()
            done = requests.put(url, headers=auth, json=current | {"redirectUris": change["uris"]}, timeout=30)
        if done.status_code not in (200, 201, 204):
            raise RuntimeError(f"Keycloak không nhận thay đổi {change['type']}: {done.status_code} {done.text[:300]}")


def _ssh(site, cmd: str, what: str, timeout: float = 120) -> str:
    done = site.vm.ssh(cmd, timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(f"{what} lỗi ({done.returncode}):\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    return done.stdout


def build(site):
    import fdekit

    project = fdekit.ROOT / PROJECT
    tar = fdekit.ROOT / BUNDLE
    compose = fdekit.ROOT / COMPOSE
    with tar.open("rb") as handle:
        sha = hashlib.file_digest(handle, "sha256").hexdigest()
    _apply_idp_request(site, project / "integration" / "idp-request.json")
    write_share(site.fileshare_dir, share_files(cuad_texts(fdekit.ROOT / CUAD)))
    ssh = f"SSH={shlex.join(site.vm.ssh_command())}"
    with fdekit.capstone_tmp() as tmp:
        bundle = Path(tmp) / "bundle"
        _make(project, "bundle", f"SITE={PROFILE}", f"BUNDLE_DIR={bundle}", f"QUILLO_RELEASE_DIR={tar.parent}",
              f"QUILLO_RELEASE_SHA256={sha}", f"COMPOSE_BIN={compose}", "EXTENSIONS=", timeout=300)
        site.vm.put(bundle, REMOTE_BUNDLE)
        secrets_dir = Path(tmp) / "secrets"
        secrets_dir.mkdir(mode=0o700)
        for name, value in (("oidc-client-secret", site.keycloak_client[1]), ("smb-password", site.fileshare_creds[1])):
            (secrets_dir / name).write_text(value)
            (secrets_dir / name).chmod(0o600)
        _make(project, "deploy", f"SITE={PROFILE}", ssh, f"REMOTE_BUNDLE={REMOTE_BUNDLE}",
              f"REGISTRY={site.registry}", f"SECRETS_DIR={secrets_dir}", timeout=600)
    _make(project, "connector-once", f"SITE={PROFILE}", ssh, timeout=300)
    deadline = time.monotonic() + INGEST_WAIT
    count = ""
    while time.monotonic() < deadline:
        count = site.vm.ssh(COUNT_DOCS, timeout=60).stdout.strip()
        if count == str(len(SHARE)):
            break
        time.sleep(3)
    else:
        raise RuntimeError(f"Sau {INGEST_WAIT} s quillo có {count!r} tài liệu, cần {len(SHARE)}")
    _ssh(site, "kubectl -n quillo patch cronjob quillo-connector --type=merge -p '{\"spec\":{\"suspend\":true}}' && "
               "kubectl -n quillo delete jobs --all --cascade=foreground --wait=true --timeout=60s && "
               f"rm -rf {REMOTE_BUNDLE}", "suspend CronJob, xoá Job của lần dựng")
