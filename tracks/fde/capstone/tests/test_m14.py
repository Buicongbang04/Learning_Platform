"""M14: gói bàn giao. Runbook chấm bằng cách chạy nó trên jump host của production (snapshot `capstone-m07`,
`capstonekit.Production`); exec summary và product feedback chấm xác định trên frontmatter, rồi judge (chỉ tham khảo)
trên phần thân."""

import base64
import fnmatch
import html
import os
import re
import secrets
import shlex
import subprocess
import time
import urllib.parse

import pytest
import requests

import fdesoft
from capstonekit import (
    IDP_REQUEST,
    NAMESPACE,
    ROOT,
    Budget,
    Production,
    keycloak_client_admin,
    kubectl,
    need_files,
    number,
    port_forward,
    repo_file,
    repo_files,
    set_client_secret,
    show,
    vm_sh,
    vm_stdin,
)
from testkit import use_solution

RUNBOOK = "docs/runbook.md"
README_OPS = "README-ops.md"
EXEC = "docs/exec-summary.md"
FEEDBACK = "docs/product-feedback.md"
ROI = "reports/roi.md"
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
RUBRICS = CAPSTONE / "tests" / "rubrics"
CONTROLS = CAPSTONE / "solutions" / "m14-controls"
PROCEDURES = ("backup", "restore", "rotate-oidc-secret")
NEED = (RUNBOOK, README_OPS, IDP_REQUEST)
PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
RUNBOOK_LIMIT = 150
HEALTH_WAIT = 20
TOLERANCE = 0.005
MONEY_FLOOR = 0.5
FLOOR = 0.01
MIN_BODY = 400
MIN_ITEMS = 3
ITEM_KEYS = ("title", "evidence", "impact", "proposal")
FIELD_EVIDENCE = ("reports/incident-m08*.md", "extensions/*")
CALLBACK = re.compile(r"^(https?)://([^/?#]+)/oidc/callback$")
OIDC_COOKIE = "quillo_oidc"
DOCS_SQL = ("SELECT count(*) || ' ' || (SELECT count(*) FROM chunks) || ' ' || "
            "md5(coalesce(string_agg(id || '@' || created_at::text, ',' ORDER BY id), '')) FROM documents")
CATALOG_SQL = ("SELECT md5(concat_ws('|', (SELECT string_agg(datname, ',' ORDER BY datname) FROM pg_database), "
               "(SELECT string_agg(n.nspname || '.' || c.relname || ':' || c.relkind::text, ',' ORDER BY n.nspname, c.relname) "
               "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
               "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast') AND c.relpersistence <> 't'), "
               "(SELECT count(*) FROM pg_largeobject_metadata)))")
DELETE_SQL = "DELETE FROM documents WHERE id = (SELECT id FROM documents ORDER BY random() LIMIT 1)"


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def procedures(capstone) -> dict[str, list[str]]:
    """Khối ```sh runbook:<thủ tục>``` của docs/runbook.md theo thứ tự, đọc bằng `fdesoft.runbook_blocks` (rào theo
    CommonMark: khối nằm trong một khối mã khác hay trong chú thích HTML không chạy). Rào có chữ `runbook` mà sai dạng,
    khối chưa đóng, khối rỗng, khối không tên hay thủ tục lạ, thiếu thủ tục thì FAIL (trước khi boot máy)."""
    need_files(capstone, RUNBOOK)
    blocks = fdesoft.runbook_blocks(fdesoft._read(capstone / RUNBOOK), RUNBOOK)
    unknown = sorted(f"runbook:{name}" if name else "runbook (không tên)" for name in blocks if name not in PROCEDURES)
    assert not unknown, f"{RUNBOOK}: khối {unknown} không thuộc thủ tục nào của M14 ({list(PROCEDURES)})"
    missing = [name for name in PROCEDURES if name not in blocks]
    assert not missing, f"{RUNBOOK} thiếu khối ```sh runbook:<thủ tục> cho: {missing}"
    return blocks


def secret_forms(secret: str) -> list[str]:
    """Secret thô và base64 của nó ở cả ba cách căn lề (phần giữa không phụ thuộc byte đứng trước hay sau)."""
    raw = secret.encode()
    forms = [secret]
    for shift in range(3):
        encoded = base64.b64encode(b"\0" * shift + raw).decode()
        forms.append(encoded[-(-4 * shift // 3):4 * (shift + len(raw)) // 3])
    return forms


def hide(content: str, forms) -> str:
    for form in sorted(forms, key=len, reverse=True):
        content = content.replace(form, "<secret>")
    return content


@pytest.fixture(scope="module")
def prod(capstone):
    holder = Production(capstone)
    with holder.stack:
        yield holder
    print("M14 thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def drop_dir(env: Production, budget: Budget) -> str:
    """Thư mục tạm 0700 trên tmpfs của jump host, nơi IT đặt secret mới (giá trị của `$SECRETS_DIR`)."""
    if "drop" not in env.stage:
        path = f"/dev/shm/it-drop-{secrets.token_hex(4)}"
        done = vm_sh(env.site.vm, f"mkdir -m 0700 {path}", budget.cap(30, "tạo SECRETS_DIR"))
        assert done.returncode == 0, f"Không tạo được {path} trên jump host: {done.stderr}"
        env.stage["drop"] = path
    return env.stage["drop"]


def run_procedure(env: Production, budget: Budget, name: str, blocks: list[str], mask=()) -> str:
    """Chạy từng khối của thủ tục `name`, mỗi khối một phiên SSH mới: env chỉ có HOME, PATH, LANG, NS, SECRETS_DIR."""
    started = time.monotonic()
    deadline = started + budget.cap(RUNBOOK_LIMIT, f"runbook:{name}")
    env_vars = shlex.join(["env", "-i", "HOME=/home/fde", f"PATH={PATH}", "LANG=C.UTF-8", f"NS={NAMESPACE}",
                           f"SECRETS_DIR={drop_dir(env, budget)}"])
    outputs = []
    for n, block in enumerate(blocks, 1):
        limit = deadline - time.monotonic()
        if limit < 1:
            pytest.fail(f"runbook:{name} hết {RUNBOOK_LIMIT} s trước khối {n}")
        try:
            done = subprocess.run([*env.site.vm.ssh_command(),
                                   f"cd /home/fde && b=$(cat) && exec {env_vars} sh -eu -c \"$b\" </dev/null"],
                                  input=block, capture_output=True, text=True, timeout=limit)
        except subprocess.TimeoutExpired:
            pytest.fail(f"runbook:{name} hết {RUNBOOK_LIMIT} s ở khối {n}")
        outputs.append(done.stdout + done.stderr)
        if done.returncode != 0:
            leaked = " (output có secret mới, đã che bằng <secret>: đó cũng là lỗi lộ secret)" \
                if any(form in outputs[-1] for form in mask) else ""
            pytest.fail(f"Khối {n} của runbook:{name} thoát {done.returncode}{leaked}\n--- stdout ---\n"
                        f"{hide(done.stdout, mask)[-1500:]}\n--- stderr ---\n{hide(done.stderr, mask)[-1500:]}",
                        pytrace=False)
    env.timings[name] = time.monotonic() - started
    return "\n".join(outputs)


def sql(env: Production, budget: Budget, query: str) -> str:
    done = kubectl(env.site.vm, f"exec statefulset/quillo-db -- psql -X -q -At -U quillo -d quillo -c "
                                f"{shlex.quote(query)}", budget.cap(60, "psql"))
    assert done.returncode == 0, f"psql trong pod db lỗi: {done.stderr[-500:]}"
    return done.stdout.strip()


def counts(env: Production, budget: Budget) -> tuple[int, int, str]:
    """(số tài liệu, số chunk, dấu vân tay id@created_at): nạp lại một tài liệu cho cùng id nhưng created_at mới."""
    documents, chunks, rows = sql(env, budget, DOCS_SQL).split()
    return int(documents), int(chunks), rows


def health(env: Production, budget: Budget, step: str) -> int:
    """Ngay sau khối cuối của `step`, trong HEALTH_WAIT giây dựng lại port-forward và gọi /healthz tới khi được 200.
    Bộ chấm không chờ rollout hộ: runbook phải tự chờ (`kubectl rollout status`) trước khi báo xong."""
    deadline = time.monotonic() + budget.cap(HEALTH_WAIT, f"/healthz sau {step}")
    status = 0
    while time.monotonic() < deadline:
        try:
            port_forward(env.site.vm)
            status = requests.get(f"{env.api}/healthz", timeout=5).status_code
        except (pytest.fail.Exception, requests.RequestException):
            status = 0
        if status == 200:
            return status
        time.sleep(2)
    return status


def backup_file_made(env: Production, budget: Budget, mark: str) -> None:
    """Có tệp mới (không rỗng) dưới /home/fde sau runbook:backup."""
    found = vm_sh(env.site.vm, f"find /home/fde -type f -newer {mark} -size +0 -print; rm -f {mark}",
                  budget.cap(30, "tìm tệp backup")).stdout.split()
    assert found, "runbook:backup không tạo tệp mới (không rỗng) nào dưới /home/fde: bản backup phải nằm ngoài database"


def test_m14_runbook_restore_works(capstone, prod):
    blocks = procedures(capstone)
    need_files(capstone, *NEED)
    budget = Budget()
    env = prod.ready(budget, NEED)
    catalog = sql(env, budget, CATALOG_SQL)
    mark = f"/tmp/grader-mark-{secrets.token_hex(4)}"
    vm_sh(env.site.vm, f"touch {mark} && sleep 1", budget.cap(30, "mốc thời gian"))
    run_procedure(env, budget, "backup", blocks["backup"])
    backup_file_made(env, budget, mark)
    assert sql(env, budget, CATALOG_SQL) == catalog, (
        "runbook:backup đã thêm database, bảng, view hay large object trong Postgres: bản backup phải là tệp ngoài "
        "database (sự cố mất database thì bản sao bên trong mất theo)")
    before = counts(env, budget)
    assert before[0] >= 2, f"Production chỉ có {before[0]} tài liệu, chưa đủ để thử restore (dựng lại capstone-m07)"
    sql(env, budget, DELETE_SQL)
    assert counts(env, budget)[0] == before[0] - 1, "Bộ chấm không xoá được tài liệu để dựng sự cố"
    run_procedure(env, budget, "restore", blocks["restore"])
    status = health(env, budget, "runbook:restore")
    assert status == 200, (f"/healthz trả {status} trong {HEALTH_WAIT} s sau khối cuối của runbook:restore: runbook phải "
                           "tự chờ quillo chạy lại (vd. `kubectl rollout status`) trước khi báo xong")
    after = counts(env, budget)
    assert after[:2] == before[:2], f"Sau runbook:restore (tài liệu, chunk) = {after[:2]}, lúc backup là {before[:2]}"
    assert after[2] == before[2], ("Sau runbook:restore, id hay created_at của tài liệu khác lúc backup: dữ liệu được "
                                   "nạp lại (vd. chạy lại connector), không phải khôi phục từ bản backup")
    assert len(env.documents()) == before[0], "/api/documents không trả đủ tài liệu như lúc backup"


def callback(env: Production) -> str:
    """Redirect URI `<scheme>://<host>/oidc/callback` đầu tiên của client `quillo` trong Keycloak (IT đã áp
    `integration/idp-request.json` của bạn): bộ chấm đóng vai reverse proxy của URL đó."""
    _, url, auth = keycloak_client_admin(env.site)
    uris = requests.get(url, headers=auth, timeout=30).json().get("redirectUris") or []
    found = [uri for uri in uris if CALLBACK.match(uri)]
    assert found, (f"Client quillo trong Keycloak không có redirect URI dạng <scheme>://<host>/oidc/callback ({uris}): "
                   f"luật sư không đăng nhập UI qua SSO được; sửa set-redirect-uris trong {IDP_REQUEST} (M07)")
    return found[0]


def oidc_login(env: Production, user: dict, uri: str) -> int:
    """Đăng nhập UI qua SSO như trình duyệt (authorization code + PKCE) qua URL công khai `uri`: quillo đổi code lấy
    token bằng client secret nó đang giữ. Trả mã HTTP của /oidc/callback (200 là vào được)."""
    site = env.site
    scheme, host = CALLBACK.match(uri).groups()
    front = {"Host": host, "X-Forwarded-Proto": scheme}
    start = requests.get(f"{env.api}/oidc/login", headers=front, allow_redirects=False, timeout=30)
    assert start.status_code == 303, f"/oidc/login trả {start.status_code}: {start.text[:200]}"
    cookie = start.cookies.get(OIDC_COOKIE)
    assert cookie, "/oidc/login không đặt cookie phiên đăng nhập SSO"

    def host_side(url: str) -> str:
        return url.replace(site.keycloak, site.keycloak_host, 1)

    page = requests.get(host_side(start.headers["location"]), timeout=30)
    assert page.status_code == 200, f"Trang đăng nhập Keycloak trả {page.status_code}: {page.text[:200]}"
    action = re.search(r'<form[^>]*id="kc-form-login"[^>]*action="([^"]+)"', page.text) \
        or re.search(r'action="([^"]*login-actions/authenticate[^"]*)"', page.text)
    assert action, "Không thấy form đăng nhập trên trang Keycloak"
    kc_cookies = "; ".join(f"{c.name}={c.value}" for c in page.cookies)
    sent = requests.post(host_side(html.unescape(action.group(1))), allow_redirects=False, timeout=30,
                         headers={"Cookie": kc_cookies},
                         data={"username": user["user"], "password": user["password"], "credentialId": ""})
    location = sent.headers.get("location", "")
    assert sent.status_code in (302, 303) and location.startswith(uri + "?"), (
        f"Keycloak không chuyển về {uri} sau khi đăng nhập ({sent.status_code}, {location[:120]!r})")
    back = requests.get(f"{env.api}/oidc/callback?{urllib.parse.urlsplit(location).query}", allow_redirects=False,
                        headers=front | {"Cookie": f"{OIDC_COOKIE}={cookie}"}, timeout=30)
    return back.status_code


def leaks(env: Production, budget: Budget, forms: list[str], outputs: str, drop: str, mark: str) -> list[str]:
    """Nơi secret mới (thô hoặc base64) xuất hiện: output của runbook (`fdesoft.secret_leaks`), log pod api, event,
    Deployment, ReplicaSet, Pod, ConfigMap, Job, CronJob, StatefulSet, DaemonSet, Service, Ingress, ServiceAccount của
    namespace (Secret thì được), và mọi tệp trên jump host được ghi sau tệp mốc `mark` (bộ chấm tạo mốc ngay trước khi
    đặt secret, nên tệp cũ như bundle hay backup trước đó không thể chứa secret). Chỉ bỏ qua `$SECRETS_DIR`."""
    found = ["output của runbook"] if fdesoft.secret_leaks(outputs, forms, argv_rules=False) else []
    for where, args in (("log pod api", "logs deploy/quillo-api -c api --tail=-1"), ("event", "get events -o json"),
                        ("workload, ConfigMap, Service, Ingress, ServiceAccount",
                         "get deploy,rs,pod,cm,job,cronjob,sts,ds,svc,ing,sa -o json")):
        done = kubectl(env.site.vm, args, budget.cap(60, f"đọc {where}"))
        assert done.returncode == 0, f"Bộ chấm không đọc được {where} (kubectl {args}): {done.stderr[-300:]}"
        if fdesoft.secret_leaks(done.stdout, forms, argv_rules=False):
            found.append(where)
    patterns = f"{drop}/.grader-forms"
    done = vm_stdin(env.site.vm, f"umask 077 && cat > {patterns} && find /home/fde /tmp /var/tmp /dev/shm "
                                 f"-path {drop} -prune -o -type f -newer {mark} -print0 "
                                 f"| xargs -0 -r grep -lsF -f {patterns}; rm -f {patterns}; true",
                    "\n".join(forms) + "\n", budget.cap(120, "tìm secret trên jump host"))
    files = [path for path in done.stdout.splitlines() if path and not path.startswith(drop + "/")]
    return found + [f"tệp {path}" for path in files[:20]]


def test_m14_runbook_rotate_secret(capstone, prod, request):
    blocks = procedures(capstone)
    argv = fdesoft.secret_leaks("".join(blocks["rotate-oidc-secret"]), [])
    assert not argv, f"runbook:rotate-oidc-secret đưa secret vào argv của tiến trình (lộ qua ps, audit log): {argv}"
    need_files(capstone, *NEED)
    budget = Budget()
    env = prod.ready(budget, NEED)
    user = env.users[0]
    uri = callback(env)
    budget.cap(60, "port-forward")
    port_forward(env.site.vm)
    secret = secrets.token_urlsafe(32)
    forms = secret_forms(secret)
    drop = drop_dir(env, budget)
    mark = f"/dev/shm/.grader-mark-{secrets.token_hex(4)}"

    def cleanup() -> None:
        env.stage.pop("drop", None)
        try:
            vm_sh(env.site.vm, f"rm -rf {drop} {mark}", 30)
        except (pytest.fail.Exception, OSError):
            pass

    request.addfinalizer(cleanup)
    marked = vm_sh(env.site.vm, f"touch {mark}", budget.cap(30, "tạo tệp mốc"))
    assert marked.returncode == 0, f"Không tạo được tệp mốc {mark}: {marked.stderr}"
    written = vm_stdin(env.site.vm, f"umask 077 && cat > {drop}/oidc-client-secret", secret, budget.cap(30, "IT đặt secret"))
    assert written.returncode == 0, f"Không ghi được secret mới vào {drop}: {written.stderr}"
    set_client_secret(env.site, secret)
    status = oidc_login(env, user, uri)
    assert status == 401, "Keycloak đã đổi secret mà quillo vẫn đăng nhập SSO được: bộ chấm sai"
    outputs = run_procedure(env, budget, "rotate-oidc-secret", blocks["rotate-oidc-secret"], forms)
    status = health(env, budget, "runbook:rotate-oidc-secret")
    assert status == 200, (f"/healthz trả {status} trong {HEALTH_WAIT} s sau khối cuối của runbook:rotate-oidc-secret: "
                           "runbook phải tự chờ pod api mới chạy (vd. `kubectl rollout status`)")
    status = oidc_login(env, user, uri)
    assert status == 200, (f"Sau runbook:rotate-oidc-secret, đăng nhập SSO của {user['user']} vẫn bị quillo từ chối "
                           f"({status}): pod api đang phục vụ chưa dùng client secret mới (runbook phải khởi động lại "
                           "pod api và chờ rollout xong trước khi báo xong)")
    found = leaks(env, budget, forms, outputs, drop, mark)
    assert not found, f"Secret mới lộ ở: {found}"


def roi_outputs(capstone) -> dict:
    need_files(capstone, ROI)
    outputs = fdesoft.frontmatter(capstone / ROI).get("outputs")
    assert isinstance(outputs, dict) and "npv" in outputs and "payback_months" in outputs, \
        f"{ROI}: thiếu `outputs.npv` hay `outputs.payback_months` (M13)"
    assert number(outputs["npv"]), f"{ROI}: `outputs.npv` phải là số (M13)"
    assert outputs["payback_months"] is None or number(outputs["payback_months"]), \
        f"{ROI}: `outputs.payback_months` phải là số hoặc null (M13)"
    return outputs


def test_m14_exec_summary_numbers(capstone):
    need_files(capstone, EXEC)
    data = fdesoft.frontmatter(capstone / EXEC)
    want = roi_outputs(capstone)
    for key in ("npv", "payback_months", "decision_requested"):
        assert key in data, f"{EXEC}: frontmatter thiếu `{key}`"
    npv = data["npv"]
    assert number(npv) and abs(npv - want["npv"]) <= max(TOLERANCE * abs(want["npv"]), MONEY_FLOOR), \
        f"{EXEC}: npv = {show(npv)} phải bằng outputs.npv của {ROI} ({want['npv']}, sai số max(0,5%, 0,5))"
    payback = data["payback_months"]
    if want["payback_months"] is None:
        assert payback is None, f"{EXEC}: payback_months phải là null như {ROI} (không hoàn vốn)"
    else:
        assert number(payback) and abs(payback - want["payback_months"]) <= max(TOLERANCE * want["payback_months"], FLOOR), (
            f"{EXEC}: payback_months = {show(payback)} phải bằng outputs.payback_months của {ROI} "
            f"({want['payback_months']}, sai số max(0,5%, 0,01))")
    assert text(data["decision_requested"]), f"{EXEC}: `decision_requested` phải là chuỗi không rỗng"


def field_evidence(rel: str) -> bool:
    return any(fnmatch.fnmatch(rel, pattern) for pattern in FIELD_EVIDENCE)


def test_m14_feedback_evidence_exists(capstone):
    need_files(capstone, FEEDBACK)
    items = fdesoft.frontmatter(capstone / FEEDBACK).get("items")
    assert isinstance(items, list) and len(items) >= MIN_ITEMS, f"{FEEDBACK}: `items` phải là danh sách ≥{MIN_ITEMS} mục"
    root, own, field = capstone.resolve(), (capstone / FEEDBACK).resolve(), []
    listed = set(repo_files(capstone))
    for n, item in enumerate(items, 1):
        where = f"items mục {n}"
        assert isinstance(item, dict), f"{where} phải là mapping {list(ITEM_KEYS)}"
        for key in ("title", "impact", "proposal"):
            assert text(item.get(key)), f"{where}: thiếu `{key}` (chuỗi không rỗng)"
        evidence = item.get("evidence")
        assert isinstance(evidence, list) and evidence, f"{where}: `evidence` phải là danh sách đường dẫn tệp trong repo"
        for k, rel in enumerate(evidence, 1):
            path = repo_file(capstone, rel, f"{where}, evidence {k}")
            assert os.path.normpath(rel) in listed, \
                f"{where}, evidence {k}: {rel} không nằm trong repo git (chưa add hoặc bị .gitignore chặn)"
            assert path != own, f"{where}: evidence không được trỏ vào chính {FEEDBACK}"
            field.append(path.relative_to(root).as_posix())
    assert any(field_evidence(rel) for rel in field), (
        f"{FEEDBACK}: cần ít nhất một evidence là báo cáo sự cố M08 (reports/incident-m08*.md) hoặc tệp của extension "
        "M10 (extensions/…)")


def judge(capstone, rel: str, rubric: str) -> None:
    need_files(capstone, rel)
    body = fdesoft.body(capstone / rel)
    if len(fdesoft.normalize_document(body)) < MIN_BODY:
        pytest.fail(f"Phần thân {rel} dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(body, fdesoft.Rubric.load(RUBRICS / rubric))


def test_m14_exec_judge(capstone):
    judge(capstone, EXEC, "m14-exec.yaml")


def test_m14_feedback_judge(capstone):
    judge(capstone, FEEDBACK, "m14-feedback.yaml")


def control(name: str, rubric: str) -> None:
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROLS / name), fdesoft.Rubric.load(RUBRICS / rubric), expect="fail")


def test_m14_exec_judge_bad_control():
    control("exec-vague.md", "m14-exec.yaml")


def test_m14_feedback_judge_bad_control():
    control("feedback-vague.md", "m14-feedback.yaml")
