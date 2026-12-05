import base64
import hashlib
import json
import re
import secrets
import shlex
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

import pytest
import requests

import fdekit
from capstonekit import (
    BUNDLE_TIMEOUT,
    CONNECTOR_TIMEOUT,
    DEPLOY_TIMEOUT,
    IDP_REQUEST,
    INGEST_WAIT,
    INGRESS_M07,
    M06_SNAPSHOT,
    MEMORY_MB,
    NAMESPACE,
    NS_STATE,
    PORT,
    PROD,
    RELEASE,
    REMOTE_BUNDLE,
    Budget,
    admin_token,
    apply_idp_request,
    big_tmp,
    build_bundle,
    cuad_texts,
    k8s_diagnostics,
    kjson,
    kubectl,
    make_on,
    need_files,
    ingress_problems,
    output,
    parse_idp_request,
    port_forward,
    release,
    vm_sh,
)

DELIVERY = ("Makefile", "delivery/fetch_release.sh", f"sites/{PROD}.conf", IDP_REQUEST)
SITE_VAR = f"SITE={PROD}"
CONTRACTS = {
    "legal/IP Agreement Verso.txt": "VERSOTECHNOLOGIESINC_12_28_2007-EX-99.3-INTELLECTUAL PROPERTY AGREEMENT",
    "legal/Franchise Agreement RGC.txt": "RgcResourcesInc_20151216_8-K_EX-10.3_9372751_EX-10.3_Franchise Agreement",
    "legal/Strategic Alliance XLI.txt": "XLITECHNOLOGIES,INC_12_02_2015-EX-10.02-STRATEGIC ALLIANCE AGREEMENT",
    "finance/Supply Agreement Gridiron.txt": "GRIDIRONBIONUTRIENTS,INC_02_05_2020-EX-10.3-SUPPLY AGREEMENT",
    "finance/Services Agreement TransMontaigne.txt": "TRANSMONTAIGNEPARTNERSLLC_03_13_2020-EX-10.9-SERVICES AGREEMENT",
    "board/Liquidity Agreement PrimeEnergy.txt":
        "PRIMEENERGYRESOURCESCORP_04_02_2007-EX-10.28-COMPLETION AND LIQUIDITY MAINTENANCE AGREEMENT",
}
REMOVED = "legal/Franchise Agreement RGC.txt"
CHANGED = "finance/Supply Agreement Gridiron.txt"
USERS = {"an": {"legal"}, "binh": {"finance"}, "chi": {"legal", "finance"}}
QUESTIONS = {"an": "What intellectual property rights are assigned or licensed under the agreement?",
             "binh": "What are the payment and supply terms of the agreement?"}
IDLE_WAIT = 25
SECRET_KEY = re.compile(r"""^\s*-?\s*["']?(client[_-]?secret|clientSecret|smb[_-]?password|password)["']?\s*[:=]\s*"""
                        r"""["']?([^"'\s#,}]{8,})""", re.I | re.M)
CONFIG_SUFFIXES = {".yaml", ".yml", ".json", ".env", ".conf", ".ini", ".toml", ".properties"}
CUSTOMER_FILES = "/home/fde /tmp /var/tmp"


def contract(rel: str, marker: str) -> bytes:
    return (cuad_texts()[CONTRACTS[rel]].strip() + f"\n\nMa ho so noi bo: {marker}\n").encode("utf-8")


def doc_id(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


class Integrated:
    """Một máy lawfirm-prod (snapshot `capstone-m06`) cùng Keycloak và file share của khách cho cả milestone, dựng lần
    đầu khi test cần: IT áp `integration/idp-request.json`, test đặt hợp đồng CUAD vào share, chép bundle mới, chạy
    `make deploy ... SECRETS_DIR=<thư mục ngoài repo>` rồi `make connector-once` một lần và chờ worker nạp."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.secrets_dir: Path | None = None
        self.api = ""
        self.admin = ""
        self.docs: dict[str, str] = {}
        self.before = ""
        self.outputs: list[str] = []
        self.failed = ""
        self.timings: dict[str, float] = {}

    def run(self, budget: Budget, target: str, limit: float, *extra: str) -> subprocess.CompletedProcess:
        started = time.monotonic()
        done = make_on(self.repo, self.site.vm, target, budget.cap(limit, f"make {target}"), SITE_VAR, *extra,
                       readonly=[self.secrets_dir])
        self.timings[target] = self.timings.get(target, 0) + time.monotonic() - started
        self.outputs.append(done.stdout + done.stderr)
        return done

    def connector(self, budget: Budget, label: str) -> subprocess.CompletedProcess:
        done = self.run(budget, "connector-once", CONNECTOR_TIMEOUT)
        assert done.returncode == 0, (f"{label}: make connector-once thoát mã {done.returncode}\n{output(done)}\n"
                                      f"{k8s_diagnostics(self.site.vm)}")
        return done

    def ready(self, budget: Budget) -> "Integrated":
        try:
            return self._ready(budget)
        except pytest.skip.Exception:
            self.failed = ""
            raise

    def _ready(self, budget: Budget) -> "Integrated":
        if self.failed:
            pytest.fail(f"Môi trường M07 chưa dựng được ở test trước: {self.failed}")
        if self.site is not None:
            return self
        need_files(self.repo, *DELIVERY)
        changes = parse_idp_request(self.repo / IDP_REQUEST)
        release()
        cuad_texts()
        base = fdekit.derived(M06_SNAPSHOT)
        self.failed = "dựng môi trường lỗi (xem test đầu tiên của milestone)"
        started = time.monotonic()
        tmp = Path(self.stack.enter_context(big_tmp()))
        bundle = tmp / "bundle"
        build_bundle(self.repo, PROD, bundle, budget.cap(BUNDLE_TIMEOUT, "make bundle"))
        site = self.stack.enter_context(fdekit.customer_site(PROD, memory_mb=MEMORY_MB, forwards=(PORT,), base=base,
                                                             extra_services=("keycloak", "fileshare")))
        self.site = site
        self.timings["boot"] = time.monotonic() - started
        site.vm.put(bundle, REMOTE_BUNDLE)
        apply_idp_request(site, changes)
        old = time.time() - 86400
        for rel in CONTRACTS:
            data = contract(rel, secrets.token_hex(4).upper())
            path = site.fileshare_dir / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o644)
            path.parent.chmod(0o755)
            self.docs[rel] = doc_id(data)
        self.secrets_dir = tmp / "secrets"
        self.secrets_dir.mkdir(mode=0o700)
        for name, value in (("oidc-client-secret", site.keycloak_client[1]), ("smb-password", site.fileshare_creds[1])):
            (self.secrets_dir / name).write_text(value)
            (self.secrets_dir / name).chmod(0o600)

        m = site.vm
        self.before = vm_sh(m, NS_STATE, 60).stdout
        done = self.run(budget, "deploy", DEPLOY_TIMEOUT, f"REGISTRY={site.registry}", f"SECRETS_DIR={self.secrets_dir}")
        if done.returncode != 0:
            self.failed = f"make deploy với SECRETS_DIR thoát mã {done.returncode}"
            pytest.fail(f"make {SITE_VAR} deploy SECRETS_DIR=... thoát mã {done.returncode}\n{output(done)}\n"
                        f"{k8s_diagnostics(m)}")
        port_forward(m)
        self.api = f"http://127.0.0.1:{m.port(PORT)}"
        self.admin = admin_token(m)
        self.connector(budget, "Lần chạy connector đầu tiên")
        self.wait_docs(budget, set(self.docs.values()), "Sau lần chạy connector đầu tiên")
        self.failed = ""
        return self

    def documents(self, token: str) -> list[dict]:
        try:
            response = requests.get(f"{self.api}/api/documents", headers={"Authorization": f"Bearer {token}"},
                                    timeout=30)
        except requests.RequestException as error:
            pytest.fail(f"GET /api/documents không trả lời: {error}")
        if response.status_code != 200:
            pytest.fail(f"GET /api/documents trả {response.status_code}: {response.text[:300]}")
        return response.json()

    def wait_docs(self, budget: Budget, wanted: set[str], label: str, gone: set[str] = frozenset()) -> list[dict]:
        deadline = time.monotonic() + budget.cap(INGEST_WAIT, label)
        stored: list[dict] = []
        while time.monotonic() < deadline:
            stored = self.documents(self.admin)
            ids = {d["doc_id"] for d in stored}
            if wanted <= ids and not (gone & ids):
                return stored
            time.sleep(3)
        ids = {d["doc_id"]: d["filename"] for d in stored}
        pytest.fail(f"{label}: sau {INGEST_WAIT} s quillo (token quản trị) chưa có {sorted(wanted - set(ids))}"
                    f"{' hoặc vẫn còn ' + str(sorted(gone & set(ids))) if gone else ''}; đang có {ids}\n"
                    f"{k8s_diagnostics(self.site.vm)}")

    def token(self, user: str) -> str:
        try:
            return fdekit.keycloak_token(self.site, user, fdekit.KEYCLOAK_PASSWORDS[user])
        except requests.HTTPError as error:
            pytest.fail(f"Keycloak không cấp token cho {user}: {error}")


@pytest.fixture(scope="module")
def integrated(capstone):
    holder = Integrated(capstone)
    with holder.stack:
        yield holder
    print("thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def ids_in(env: Integrated, *folders: str) -> set[str]:
    return {doc for rel, doc in env.docs.items() if rel.split("/", 1)[0] in folders}


def test_m07_sso_acl(capstone, integrated):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = integrated.ready(budget)
    loose = ingress_problems(env.site.vm, INGRESS_M07)
    assert not loose, "Sau khi tích hợp, NetworkPolicy mở db/llm/embed rộng hơn cần:\n" + "\n".join(loose)
    after = vm_sh(env.site.vm, NS_STATE, 60).stdout
    assert after == env.before, "default-deny, ResourceQuota, LimitRange hoặc nhãn PSA của namespace đã bị đổi"
    everything = set(env.docs.values())
    assert {d["doc_id"] for d in env.documents(env.admin)} >= everything, "Token quản trị phải thấy mọi tài liệu"
    stored = {d["doc_id"]: d["filename"] for d in env.documents(env.admin)}
    for rel, doc in env.docs.items():
        assert stored.get(doc) == rel, (f"{rel} phải được lưu đúng đường dẫn trên share (ACL theo thư mục cần nó), "
                                        f"quillo lưu {stored.get(doc)!r}")
    for user, groups in USERS.items():
        token = env.token(user)
        me = requests.get(f"{env.api}/api/me", headers={"Authorization": f"Bearer {token}"}, timeout=60)
        assert me.status_code == 200, f"Token SSO của {user} bị quillo từ chối (/api/me trả {me.status_code}): {me.text[:300]}"
        seen = {d["doc_id"] for d in env.documents(token)}
        want = ids_in(env, *groups)
        assert seen == want, (f"{user} (nhóm {sorted(groups)}, quillo thấy nhóm {me.json().get('groups')}) thấy "
                              f"{len(seen)} tài liệu, cần đúng {len(want)} của {sorted(groups)} "
                              f"(thừa {len(seen - want)}, thiếu {len(want - seen)})")
    for user, question in QUESTIONS.items():
        response = requests.post(f"{env.api}/api/ask", headers={"Authorization": f"Bearer {env.token(user)}"},
                                 json={"question": question, "top_k": 4}, timeout=budget.cap(120, f"/api/ask của {user}"))
        assert response.status_code == 200, f"/api/ask của {user} trả {response.status_code}: {response.text[:300]}"
        cited = {c["doc_id"] for c in response.json().get("citations", [])}
        allowed = ids_in(env, *USERS[user])
        assert cited and cited <= allowed, (f"/api/ask của {user} phải có trích dẫn và chỉ từ {sorted(USERS[user])}; "
                                            f"trích {sorted(cited)}, ngoài quyền {sorted(cited - allowed)}")


def done_files(env: Integrated) -> list[str]:
    raw = kubectl(env.site.vm, "exec deploy/quillo-worker -- find /data/inbox -type f ! -name '.*'", 60)
    assert raw.returncode == 0, f"Không liệt kê được inbox của worker: {raw.stderr[-300:]}"
    return sorted(raw.stdout.split("\n"))


def test_m07_connector_idempotent(capstone, integrated):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = integrated.ready(budget)
    before = {d["doc_id"]: d["created_at"] for d in env.documents(env.admin)}
    inbox_before = done_files(env)
    env.connector(budget, "Lần chạy thứ hai (share không đổi)")
    time.sleep(IDLE_WAIT)
    after = {d["doc_id"]: d["created_at"] for d in env.documents(env.admin)}
    assert after == before, ("Chạy connector lần hai khi share không đổi mà quillo nạp lại hoặc đổi tài liệu "
                             f"(created_at hay danh sách khác)\ntrước: {before}\nsau: {after}")
    assert done_files(env) == inbox_before, "Chạy connector lần hai khi share không đổi mà inbox có tệp mới (nạp trùng)"

    share = env.site.fileshare_dir
    (share / REMOVED).unlink()
    changed = contract(CHANGED, secrets.token_hex(4).upper()) + b"\nAmendment No. 1: payment due within 45 days.\n"
    (share / CHANGED).write_bytes(changed)
    old_changed, removed = env.docs[CHANGED], env.docs[REMOVED]
    env.connector(budget, "Sau khi xoá một tệp và sửa một tệp trên share")
    new_changed = doc_id(changed)
    stored = env.wait_docs(budget, {new_changed}, "Sau khi xoá/sửa tệp trên share", gone={removed, old_changed})
    at_path = [d["doc_id"] for d in stored if d["filename"] == CHANGED]
    assert at_path == [new_changed], f"{CHANGED} phải còn đúng một bản (nội dung mới), quillo có {at_path}"
    untouched = {doc for rel, doc in env.docs.items() if rel not in (REMOVED, CHANGED)}
    now = {d["doc_id"]: d["created_at"] for d in stored}
    assert all(now.get(doc) == before[doc] for doc in untouched), "Tài liệu không đổi trên share bị nạp lại"
    env.docs.pop(REMOVED)
    env.docs[CHANGED] = new_changed


def repo_files(repo: Path) -> list[str]:
    """Tệp của repo (đã commit hoặc chưa bị .gitignore chặn)."""
    listed = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    if listed.returncode != 0:
        pytest.fail(f"{repo} chưa phải repo git (M00): {listed.stderr.strip()}")
    return sorted(name for name in listed.stdout.split("\0") if name)


def forms(value: str) -> list[str]:
    return [value, base64.b64encode(value.encode()).decode()]


def secret_refs(spec: dict) -> set[str]:
    names = {v["secret"]["secretName"] for v in spec.get("volumes") or [] if "secret" in v}
    for c in [*spec.get("initContainers", []), *spec.get("containers", [])]:
        for env in c.get("env") or []:
            ref = (env.get("valueFrom") or {}).get("secretKeyRef")
            if ref:
                names.add(ref["name"])
        names |= {e["secretRef"]["name"] for e in c.get("envFrom") or [] if "secretRef" in e}
    return names


def test_m07_secrets_not_in_values(capstone, integrated):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = integrated.ready(budget)
    m = env.site.vm
    planted = {"client secret OIDC": env.site.keycloak_client[1], "mật khẩu file share": env.site.fileshare_creds[1]}

    committed = []
    for rel in repo_files(capstone):
        path = capstone / rel
        if (path.suffix.lower() in CONFIG_SUFFIXES or path.name.startswith(".env")) and path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            committed += [f"{rel}: {match.group(1)}" for match in SECRET_KEY.finditer(text)
                          if not match.group(2).startswith(("$", "/", "{{", "<"))]
    assert not committed, ("Repo có giá trị secret viết thẳng (dùng Secret tạo từ tệp ngoài repo):\n"
                           + "\n".join(committed))

    for label, value in planted.items():
        for text in env.outputs:
            assert value not in text, f"Output của make deploy/connector-once in ra {label}"
    helm = vm_sh(m, f"helm get values {RELEASE} -n {NAMESPACE} -a -o json; helm get manifest {RELEASE} -n {NAMESPACE}", 60)
    assert helm.returncode == 0, helm.stderr
    objects = kubectl(m, "get deployments,statefulsets,cronjobs,jobs,pods,configmaps -o json", 60)
    assert objects.returncode == 0, objects.stderr
    for label, value in planted.items():
        for form in forms(value):
            assert form not in helm.stdout, f"{label} nằm trong values hoặc manifest của release Helm"
            assert form not in objects.stdout, f"{label} nằm thẳng trong spec Deployment/CronJob/Pod hoặc ConfigMap"

    holders: dict[str, set[str]] = {label: set() for label in planted}
    for item in kjson(m, "get secrets")["items"]:
        decoded = {base64.b64decode(v).decode(errors="replace").strip() for v in (item.get("data") or {}).values()}
        for label, value in planted.items():
            if any(value in text for text in decoded):
                holders[label].add(item["metadata"]["name"])
    missing = [label for label, names in holders.items() if not names]
    assert not missing, f"Không Secret nào trong namespace {NAMESPACE} chứa {missing} (tạo Secret từ tệp ngoài repo)"
    api = secret_refs(kjson(m, "get deployment quillo-api")["spec"]["template"]["spec"])
    assert api & holders["client secret OIDC"], (f"Deployment quillo-api phải đọc client secret từ Secret "
                                                 f"{sorted(holders['client secret OIDC'])}, đang tham chiếu {sorted(api)}")
    jobs = [cj["spec"]["jobTemplate"]["spec"]["template"]["spec"] for cj in kjson(m, "get cronjobs")["items"]]
    assert jobs, f"Namespace {NAMESPACE} chưa có CronJob nào cho connector"
    assert any(secret_refs(spec) & holders["mật khẩu file share"] for spec in jobs), (
        f"CronJob của connector phải đọc mật khẩu share từ Secret {sorted(holders['mật khẩu file share'])}")

    patterns = " ".join(f"-e {shlex.quote(value)}" for value in planted.values())
    logs = kubectl(m, "logs deploy/quillo-api --tail=-1; kubectl -n quillo logs -l app.kubernetes.io/component=connector "
                      "--tail=-1 --prefix", 120)
    for label, value in planted.items():
        assert value not in logs.stdout + logs.stderr, f"{label} nằm trong log của pod api hoặc Job connector"
    leaked = vm_sh(m, f"grep -rlsF {patterns} {CUSTOMER_FILES} --exclude='*.tar' --exclude='*.gguf' 2>/dev/null "
                      "| head -n 20", 120)
    assert not leaked.stdout.strip(), f"Secret nằm trong tệp trên máy khách: {leaked.stdout.split()}"
