"""M10: bảng rà soát điều khoản rủi ro cho phòng pháp chế, là extension quillo nạp từ ConfigMap (không fork, không mạng).

Dùng chung môi trường production của M09 (`capstonekit.Production`, snapshot `capstone-m07`): bộ chấm dựng bundle
`VERSION=1.0.0` của bạn, chạy `make deploy` của bạn, nạp hai hợp đồng có điều khoản rủi ro rồi xem `/ui/clauses` bằng
token quản trị và token SSO thật của `an` (legal), `binh` (finance)."""

import ast
import hashlib
import html
import json
import random
import re
import subprocess
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

import pytest
import requests

import fdekit
from capstonekit import (
    BUNDLE_TIMEOUT,
    DEPLOY_TIMEOUT,
    IDP_REQUEST,
    PROD,
    REMOTE_BUNDLE,
    ROOT,
    VERSION,
    Budget,
    Production,
    bundle_version_vars,
    k8s_diagnostics,
    kjson,
    kubectl,
    make,
    need_files,
    output,
    release_member,
    vm_sh,
)

EXT = "extensions/clause_review"
MODULE = "clause_review"
DELIVERY = ("Makefile", "delivery/fetch_release.sh", f"sites/{PROD}.conf", IDP_REQUEST, "deploy/values-extension.yaml",
            f"{EXT}/__init__.py")
MOUNT = "/opt/quillo/extensions"
PRODUCT_SRC = ROOT / "tracks" / "fde" / "product" / "src" / "quillo"
IMAGE_MODULES = {"fastapi", "starlette", "jinja2", "markupsafe", "pydantic", "pydantic_core", "annotated_types",
                 "annotated_doc", "anyio", "sniffio", "httpx", "httpcore", "h11", "idna", "certifi", "click", "uvicorn",
                 "psycopg", "psycopg_binary", "cryptography", "cffi", "pycparser", "jwt", "pypdf", "multipart",
                 "python_multipart", "prometheus_client", "typing_extensions", "typing_inspection", "opentelemetry"}
LEGAL_DOC = ("DISTRIBUTION AGREEMENT\n\nThis Distribution Agreement is made between Harrow Optics (the Supplier) and "
             "the Company (the Distributor).\n\n1. Appointment. The Supplier appoints the Distributor as its exclusive "
             "distributor of the Products in the territory known as {marker}.\n\n2. Term. This Agreement runs for two "
             "years.\n")
FINANCE_DOC = ("LOAN SERVICING AGREEMENT\n\nThis Loan Servicing Agreement is made between Corvid Capital (the Servicer) "
               "and the Company.\n\n1. Fees. The Company pays the Servicer a monthly fee under schedule {marker}.\n\n"
               "2. Liability. In no event shall the Servicer be liable for indirect or consequential damages.\n")


class Rows(HTMLParser):
    """Các dòng `<tr data-rule data-doc-id data-chunk>` và ô `<td class="excerpt">` của bảng."""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[dict] = []
        self.current: dict | None = None
        self.in_excerpt = False
        self.tables = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.tables += 1
        if tag == "tr" and "data-doc-id" in attrs:
            self.current = {"rule": attrs.get("data-rule", ""), "doc_id": attrs["data-doc-id"],
                            "chunk": attrs.get("data-chunk", ""), "excerpt": ""}
            self.rows.append(self.current)
        if tag == "td" and self.current is not None and "excerpt" in (attrs.get("class") or "").split():
            self.in_excerpt = True

    def handle_endtag(self, tag):
        if tag == "td":
            self.in_excerpt = False
        if tag == "tr":
            self.current = None

    def handle_data(self, data):
        if self.in_excerpt and self.current is not None:
            self.current["excerpt"] += data


def parse(text: str) -> tuple[int, list[dict]]:
    parser = Rows()
    parser.feed(text)
    return parser.tables, parser.rows


def flat(text: str) -> str:
    return " ".join(html.unescape(text).replace("…", " ").split())


@pytest.fixture(scope="module")
def custom(capstone):
    holder = Production(capstone)
    with holder.stack:
        yield holder
    print("M10 thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def deployed(env: Production, budget: Budget) -> Production:
    stage = env.stage
    if stage.get("failed"):
        pytest.fail(f"Triển khai extension đã lỗi ở test trước: {stage['failed']}")
    if "planted" in stage:
        return env
    stage["failed"] = "make deploy với extension lỗi (xem test đầu tiên của milestone)"
    m = env.site.vm
    bundle = env.tmp / "bundle-ext"
    done = make(env.repo, "bundle", *bundle_version_vars(PROD, bundle, VERSION), writable=[env.tmp],
                timeout=budget.cap(BUNDLE_TIMEOUT, "make bundle"))
    assert done.returncode == 0, f"make bundle SITE={PROD} VERSION={VERSION} thoát mã {done.returncode}\n{output(done)}"
    vm_sh(m, f"rm -rf {REMOTE_BUNDLE}", 60)
    m.put(bundle, REMOTE_BUNDLE)
    done = env.run(budget, "deploy", DEPLOY_TIMEOUT, f"REMOTE_BUNDLE={REMOTE_BUNDLE}", f"REGISTRY={env.site.registry}")
    if done.returncode != 0:
        stage["failed"] = f"make deploy thoát mã {done.returncode}"
        pytest.fail(f"make deploy (bundle có extension) thoát mã {done.returncode}\n{output(done)}\n{k8s_diagnostics(m)}")
    env.forward()
    planted = {}
    for folder, template, rule in (("legal", LEGAL_DOC, "exclusivity"), ("finance", FINANCE_DOC, "liability-cap")):
        marker = f"R-{random.randrange(16 ** 8):08X}"
        files = {"file": (f"Planted {folder} {marker}.txt", template.format(marker=marker).encode(), "text/plain")}
        response = requests.post(f"{env.api}/api/documents", headers={"Authorization": f"Bearer {env.admin}"},
                                 files=files, data={"folder": folder}, timeout=120)
        assert response.status_code == 201, f"Nạp hợp đồng thử vào {folder}/ trả {response.status_code}: {response.text[:200]}"
        planted[folder] = {"doc_id": response.json()["doc_id"], "rule": rule}
    stage["files"] = {d["doc_id"]: d["filename"] for d in env.documents()}
    stage["planted"] = planted
    stage["failed"] = ""
    return env


def board(env: Production, token: str | None, query: str = "") -> tuple[int, str]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = requests.get(f"{env.api}/ui/clauses{query}", headers=headers, timeout=60, allow_redirects=False)
    except requests.RequestException as error:
        pytest.fail(f"GET /ui/clauses không trả lời: {error}")
    return response.status_code, response.text


def chunk_text(env: Production, doc_id: str, chunk: str) -> str:
    assert re.fullmatch(r"[0-9a-f]{16}", doc_id) and chunk.isdigit(), f"data-doc-id/data-chunk lạ: {doc_id!r} {chunk!r}"
    done = kubectl(env.site.vm, f"exec statefulset/quillo-db -- psql -X -At -U quillo -d quillo -c "
                                f"\"SELECT text FROM chunks WHERE doc_id = '{doc_id}' AND chunk = {chunk}\"", 60)
    assert done.returncode == 0, done.stderr[-300:]
    return done.stdout


def user_token(env: Production, user: str) -> str:
    try:
        return fdekit.keycloak_token(env.site, user, fdekit.KEYCLOAK_PASSWORDS[user])
    except requests.HTTPError as error:
        pytest.fail(f"Keycloak không cấp token cho {user}: {error}")


def test_m10_extension_served(capstone, custom):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = deployed(custom.ready(budget, DELIVERY), budget)
    files, planted = env.stage["files"], env.stage["planted"]
    status, text = board(env, env.admin)
    assert status == 200, f"/ui/clauses (token quản trị) trả {status}: {text[:300]}"
    tables, rows = parse(text)
    assert tables and rows, "/ui/clauses phải trả trang HTML có <table> và các dòng <tr data-rule data-doc-id data-chunk>"
    unknown = {r["doc_id"] for r in rows} - set(files)
    assert not unknown, f"Dòng trỏ tới tài liệu không có trong quillo: {sorted(unknown)}"
    for folder, item in planted.items():
        hit = [r for r in rows if r["doc_id"] == item["doc_id"] and r["rule"] == item["rule"]]
        assert hit, f"Hợp đồng thử trong {folder}/ có điều khoản {item['rule']} nhưng bảng không có dòng nào cho nó"
    sample = [r for r in rows if r["doc_id"] in {p["doc_id"] for p in planted.values()}]
    sample += random.sample(rows, min(4, len(rows)))
    for row in sample:
        excerpt, source = flat(row["excerpt"]), " ".join(chunk_text(env, row["doc_id"], row["chunk"]).split())
        assert len(excerpt) >= 20 and excerpt in source, (
            f"Trích đoạn của dòng {row['rule']} / {files.get(row['doc_id'])} đoạn {row['chunk']} phải là một đoạn "
            f"nguyên văn (≥ 20 ký tự) của chính đoạn đó: {excerpt[:120]!r}")
    status, text = board(env, env.admin, "?rule=exclusivity")
    assert status == 200, f"/ui/clauses?rule=exclusivity trả {status}"
    _, only = parse(text)
    assert only and {r["rule"] for r in only} == {"exclusivity"}, "?rule=exclusivity phải chỉ trả dòng của luật đó"
    assert planted["legal"]["doc_id"] in {r["doc_id"] for r in only}, "?rule=exclusivity thiếu hợp đồng thử của legal/"
    for user, folder, other in (("an", "legal", "finance"), ("binh", "finance", "legal")):
        status, text = board(env, user_token(env, user))
        assert status == 200, f"/ui/clauses của {user} trả {status}: {text[:300]}"
        _, seen = parse(text)
        outside = sorted({files.get(r["doc_id"], r["doc_id"]) for r in seen
                          if not files.get(r["doc_id"], "").startswith(folder + "/")})
        assert not outside, f"{user} (nhóm {folder}) thấy điều khoản của tài liệu ngoài {folder}/: {outside}"
        assert planted[folder]["doc_id"] in {r["doc_id"] for r in seen}, (
            f"{user} không thấy hợp đồng thử của {folder}/ trong bảng")
        assert planted[other]["doc_id"] not in {r["doc_id"] for r in seen}
    status, text = board(env, None)
    assert status != 200 or not parse(text)[1], "Không đăng nhập mà /ui/clauses vẫn trả các dòng điều khoản"
    leaks = env.leaked()
    assert not leaks, f"Output của make deploy chứa {leaks} (client secret, mật khẩu)"


def repo_files(repo: Path) -> list[str]:
    listed = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    if listed.returncode != 0:
        pytest.fail(f"{repo} chưa phải repo git (M00): {listed.stderr.strip()}")
    return sorted(name for name in listed.stdout.split("\0") if name)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def registry_config(host: str, reference: str) -> str | None:
    accept = ", ".join(("application/vnd.oci.image.manifest.v1+json", "application/vnd.docker.distribution.manifest.v2+json"))
    request = urllib.request.Request(f"http://{host}/v2/quillo-api/manifests/{reference}", headers={"Accept": accept})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)["config"]["digest"]
    except (urllib.error.URLError, KeyError, ValueError):
        return None


def bundle_config() -> str:
    import io
    import tarfile

    with tarfile.open(fileobj=io.BytesIO(release_member("images/quillo-api.tar"))) as tar:
        index = json.load(tar.extractfile("manifest.json"))
    return "sha256:" + index[0]["Config"].rsplit("/", 1)[1].removesuffix(".json")


def api_pod(env: Production) -> dict:
    pods = [p for p in kjson(env.site.vm, "get pods -l app.kubernetes.io/component=api")["items"]
            if p.get("status", {}).get("phase") == "Running" and not p["metadata"].get("deletionTimestamp")]
    assert len(pods) == 1, f"Cần đúng một pod api đang chạy, có {len(pods)}"
    return pods[0]


def test_m10_no_fork(capstone, custom):
    need_files(capstone, *DELIVERY)
    product = {digest(p.read_bytes()): p.relative_to(PRODUCT_SRC).as_posix() for p in PRODUCT_SRC.rglob("*")
               if p.is_file() and p.suffix in (".py", ".html", ".css") and p.stat().st_size >= 200}
    assert len(product) >= 10, "Bộ chấm không đọc được mã nguồn quillo để so (kiểm lại repo học)"
    copies = []
    for rel in repo_files(capstone):
        path = capstone / rel
        if re.search(r"(^|/)src/quillo/|(^|/)quillo/(app|rag|ingest|auth|extensions)\.py$", rel):
            copies.append(f"{rel} (cây mã quillo)")
        elif path.is_file() and not path.is_symlink() and path.stat().st_size < 5_000_000 and \
                digest(path.read_bytes()) in product:
            copies.append(f"{rel} (giống hệt quillo/{product[digest(path.read_bytes())]})")
    assert not copies, "Repo chứa bản sao mã quillo (fork); tuỳ biến bằng extension:\n" + "\n".join(copies[:10])
    budget = Budget()
    env = deployed(custom.ready(budget, DELIVERY), budget)
    pod = api_pod(env)
    spec = pod["spec"]
    assert [c["name"] for c in spec["containers"]] == ["api"] and not spec.get("initContainers"), (
        f"Pod api chỉ được có container api của chart (không initContainer, sidecar cài thêm gì): "
        f"{[c['name'] for c in spec['containers']]}, init {[c['name'] for c in spec.get('initContainers', [])]}")
    image = spec["containers"][0]["image"]
    assert image == f"{env.site.registry}/quillo-api:{VERSION}", (
        f"Pod api phải chạy đúng image quillo-api:{VERSION} của bản phát hành từ registry nội bộ, đang chạy {image}")
    want = bundle_config()
    status = next(s for s in pod["status"]["containerStatuses"] if s["name"] == "api")
    configs = {registry_config(env.site.registry_host, VERSION)}
    if "@sha256:" in status.get("imageID", ""):
        configs.add(registry_config(env.site.registry_host, status["imageID"].split("@", 1)[1]))
    configs.discard(None)
    assert configs == {want}, (f"Image quillo-api trong registry/pod (config {sorted(configs)}) khác image trong "
                               f"bundle ({want}): đừng dựng lại image quillo")
    env_vars = {e["name"]: e.get("value", "") for e in spec["containers"][0].get("env", [])}
    assert MODULE in env_vars.get("QUILLO_EXTENSIONS", "").split(","), (
        f"Pod api phải nạp extension {MODULE} qua QUILLO_EXTENSIONS, đang là {env_vars.get('QUILLO_EXTENSIONS')!r}")
    mounts = {v["mountPath"]: v["name"] for v in spec["containers"][0].get("volumeMounts", [])}
    volumes = {v["name"]: v for v in spec.get("volumes", [])}
    assert "configMap" in volumes.get(mounts.get(MOUNT, ""), {}), (
        f"Mã extension phải đi vào pod qua một ConfigMap mount ở {MOUNT} (values extensions.configMap)")


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), str(path))):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.add(node.module.split(".")[0])
    return found


def provided(root: Path) -> set[str]:
    names = {p.parent.name for p in root.rglob("__init__.py")} | {p.stem for p in root.rglob("*.py")}
    import zipfile

    for archive in [*root.rglob("*.whl"), *root.rglob("*.zip")]:
        with zipfile.ZipFile(archive) as handle:
            names |= {n.split("/")[0].removesuffix(".py") for n in handle.namelist()}
    return names


def foreign(root: Path) -> list[str]:
    allowed = set(sys.stdlib_module_names) | IMAGE_MODULES | provided(root) | {MODULE}
    bad = []
    for path in sorted(root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        for name in sorted(imports(path)):
            if name == "quillo" or name not in allowed:
                bad.append(f"{path.relative_to(root).as_posix()}: import {name}")
    return bad


def test_m10_extension_airgapped(capstone, custom, tmp_path):
    need_files(capstone, *DELIVERY)
    control = tmp_path / "control"
    control.mkdir()
    (control / "__init__.py").write_text("import yaml\nfrom quillo import db\n")
    assert len(foreign(control)) == 2, "Bộ chấm không nhận ra import ngoài (kiểm lại bộ chấm)"
    root = capstone / EXT
    bad = foreign(root)
    assert not bad, ("Extension import thư viện không có trong image quillo và không đi kèm trong extensions/clause_review "
                     "(hoặc import mã nội bộ của quillo):\n" + "\n".join(bad[:15]))
    budget = Budget()
    env = deployed(custom.ready(budget, DELIVERY), budget)
    local = {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in root.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}
    script = ("import hashlib, json, os; r = '" + f"{MOUNT}/{MODULE}" + "'; print(json.dumps({os.path.relpath(os.path.join(b, n), r): "
              "hashlib.sha256(open(os.path.join(b, n), 'rb').read()).hexdigest() for b, d, f in os.walk(r, followlinks=True) "
              "for n in f if '__pycache__' not in b and not n.endswith('.pyc')}))")
    done = kubectl(env.site.vm, f"exec deploy/quillo-api -c api -- python -c \"{script}\"", 60)
    assert done.returncode == 0, f"Không đọc được {MOUNT}/{MODULE} trong pod api: {done.stderr[-300:]}"
    remote = json.loads(done.stdout)
    differ = sorted(rel for rel in local if remote.get(rel) != local[rel])
    extra = sorted(rel for rel in remote if rel not in local and rel.endswith(".py"))
    assert not differ and not extra, (f"Mã extension trong pod khác {EXT} của repo: khác/thiếu {differ[:8]}, thừa {extra[:8]}")
    logs = kubectl(env.site.vm, "logs deploy/quillo-api -c api --tail=-1", 60).stdout
    assert f"đã nạp extension {MODULE}" in logs, "Log của pod api không có dòng 'đã nạp extension clause_review'"
