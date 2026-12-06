"""Triển khai extension "bảng rà soát điều khoản rủi ro" lên quillo ở máy staging của công ty luật. Chạy thẳng tệp này
từ gốc repo (`PYTHONPATH=. uv run python <tệp>`) để dựng đúng máy của test và tự thử: in lệnh SSH, cổng quillo, chờ Enter."""

import importlib
import json
import secrets
import shlex
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests
import yaml

import fdekit
from testkit import Exercise, run_sandboxed

ex = Exercise(__file__)
SNAPSHOT = "10-rapid-prototyping-lawfirm"
PROFILE = "lawfirm-staging"
MEMORY_MB = 3072
INSTALL = "/home/fde/quillo-1.0.0"
RULES = f"{INSTALL}/extensions/riskreview/rules.yaml"
DEPLOY_TIMEOUT = 150
HEALTH_TIMEOUT = 120
OFFLINE = {"PIP_NO_INDEX": "1", "PIP_INDEX_URL": "http://127.0.0.1:9/simple", "UV_OFFLINE": "1",
           "HTTP_PROXY": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9",
           "http_proxy": "http://127.0.0.1:9", "https_proxy": "http://127.0.0.1:9", "NO_PROXY": "", "no_proxy": ""}
PROBE_PHRASES = ("sole discretion", "assign", "governed by", "audit", "force majeure", "trademark")


def sh(m: fdekit.VM, cmd: str, timeout: float = 60) -> subprocess.CompletedProcess:
    for attempt in range(3):
        try:
            done = m.ssh(cmd, timeout=timeout)
        except subprocess.TimeoutExpired:
            pytest.fail(f"Lệnh trong VM chạy quá {timeout:.0f} s: {cmd[:150]}")
        if done.returncode != 255 or attempt == 2:
            return done
        time.sleep(2)
    return done


class Rows(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.found: list[tuple[str, str, int]] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        values = dict(attrs)
        if tag == "tr" and "data-rule" in values:
            try:
                self.found.append((values["data-rule"], values.get("data-file", ""), int(values.get("data-chunk", ""))))
            except ValueError:
                self.found.append((values["data-rule"], values.get("data-file", ""), -1))


def parse_rows(html: str) -> list[tuple[str, str, int]]:
    parser = Rows()
    parser.feed(html)
    return parser.found


class Staging:
    def __init__(self, site: fdekit.Site) -> None:
        self.vm = site.vm
        self.api = f"http://127.0.0.1:{site.vm.port(18080)}"
        self.token = sh(self.vm, f"sed -n 's/^QUILLO_ADMIN_TOKEN=//p' {INSTALL}/.env").stdout.strip()
        assert len(self.token) >= 16, "Không đọc được QUILLO_ADMIN_TOKEN trong .env của snapshot"
        self.auth = {"Authorization": f"Bearer {self.token}"}

    def health(self, label: str, timeout: float = HEALTH_TIMEOUT) -> None:
        deadline = time.monotonic() + timeout
        last = ""
        while time.monotonic() < deadline:
            try:
                response = requests.get(f"{self.api}/healthz", timeout=5)
                body = response.json() if response.headers.get("content-type", "").startswith("application/json") \
                    else {}
                if response.status_code == 200 and body.get("version") == "1.0.0":
                    return
                last = f"HTTP {response.status_code} {response.text[:200]}"
            except requests.RequestException as error:
                last = type(error).__name__
            time.sleep(2)
        logs = sh(self.vm, f"cd {INSTALL} && docker ps -a --format '{{{{.Names}}}} {{{{.Status}}}}'; "
                           "docker logs --tail 15 $(docker ps -aq --filter label=com.docker.compose.service=api "
                           "| head -n 1) 2>&1", timeout=60)
        pytest.fail(f"{label}: quillo không trả /healthz 200 (version 1.0.0) sau {timeout:.0f} s ({last})\n"
                    f"{logs.stdout[-3000:]}{logs.stderr[-500:]}")

    def api_container(self) -> str:
        done = sh(self.vm, f"cd {INSTALL} && docker compose ps -q api", timeout=60)
        assert done.returncode == 0 and done.stdout.strip(), f"Không thấy container api: {done.stderr[-300:]}"
        return done.stdout.strip()

    def documents(self) -> list[str]:
        response = requests.get(f"{self.api}/api/documents", headers=self.auth, timeout=30)
        assert response.status_code == 200, f"GET /api/documents trả {response.status_code}: {response.text[:300]}"
        return sorted(d["filename"] for d in response.json())

    def chunks(self) -> list[tuple[str, int, str]]:
        query = ("SELECT coalesce(json_agg(json_build_array(d.filename, c.chunk, c.text)), '[]') "
                 "FROM chunks c JOIN documents d ON d.id = c.doc_id")
        done = sh(self.vm, f"cd {INSTALL} && docker compose -f compose.yaml exec -T db psql -X -q -At -U quillo -d quillo "
                           f"-c {shlex.quote(query)}", timeout=60)
        assert done.returncode == 0, f"psql trong container db lỗi: {done.stderr[-500:]}"
        return [(f, int(c), t) for f, c, t in json.loads(done.stdout)]

    def rows(self, rule: str | None, label: str) -> list[tuple[str, str, int]]:
        params = {"rule": rule} if rule else {}
        response = requests.get(f"{self.api}/ext/risk/rows", params=params, headers=self.auth, timeout=60)
        assert response.status_code == 200, f"{label}: /ext/risk/rows trả {response.status_code}: {response.text[:300]}"
        return parse_rows(response.text)

    def deploy(self, work: Path) -> None:
        env = {"SSH": shlex.join(self.vm.ssh_command()), "SRC": str(ex.target), "WORK": str(work), **OFFLINE}
        try:
            done = run_sandboxed(["sh", str(ex.path("deploy.sh"))], writable=[work], cwd=work, env=env,
                                 timeout=DEPLOY_TIMEOUT, input="")
        except subprocess.TimeoutExpired:
            pytest.fail(f"deploy.sh chạy quá {DEPLOY_TIMEOUT} s")
        assert done.returncode == 0, (f"deploy.sh thoát {done.returncode}\n--- stdout ---\n{done.stdout[-2500:]}\n"
                                      f"--- stderr ---\n{done.stderr[-2500:]}")


def expected(rules: list[dict], chunks: list[tuple[str, int, str]]) -> set[tuple[str, str, int]]:
    found = set()
    for rule in rules:
        phrases = [str(p).lower() for p in rule["phrases"]]
        for filename, chunk, text in chunks:
            if any(p in text.lower() for p in phrases):
                found.add((rule["id"], filename, chunk))
    return found


def probe_rule(chunks: list[tuple[str, int, str]]) -> tuple[dict, str]:
    present = [p for p in PROBE_PHRASES if any(p in text.lower() for _, _, text in chunks)]
    assert present, "Snapshot hỏng: không cụm từ thử nào có trong hợp đồng"
    tag = secrets.token_hex(3)
    rule = {"id": f"kiem-tra-{tag}", "label": f"Luật thử {tag}", "severity": "thap",
            "phrases": [secrets.choice(present)]}
    block = (f"  - id: {rule['id']}\n    label: {rule['label']}\n    severity: thap\n    phrases:\n"
             f"      - {rule['phrases'][0]}\n")
    return rule, block


def check_board(st: Staging, rules: list[dict], chunks: list[tuple[str, int, str]], label: str) -> None:
    want = expected(rules, chunks)
    got = st.rows(None, label)
    assert len(got) == len(set(got)), f"{label}: /ext/risk/rows có dòng trùng"
    missing, extra = sorted(want - set(got)), sorted(set(got) - want)
    assert not missing and not extra, f"{label}: bảng sai. Thiếu {missing[:5]}, thừa {extra[:5]}"
    for rule in rules:
        only = st.rows(rule["id"], label)
        assert set(only) == {w for w in want if w[0] == rule["id"]}, f"{label}: ?rule={rule['id']} trả sai dòng"


ACL_SPEC = "legal:hop-dong/legal/, finance:/hop-dong/finance"
ACL_CHUNKS = [("hop-dong/legal/nda.txt", 0, "The Licensee shall not assign this Agreement."),
              ("hop-dong/finance/loan.txt", 1, "Neither party may assign its rights."),
              ("hop-dong/board.txt", 2, "No party shall assign without consent."),
              ("hop-dong/legal-old/memo.txt", 3, "The supplier may assign to an affiliate.")]
ACL_VIEWERS = {"admin": (frozenset(), True, {0, 1, 2, 3}), "luat-su": (frozenset({"legal"}), False, {0}),
               "ke-toan": (frozenset({"finance"}), False, {1}),
               "ca-hai": (frozenset({"legal", "finance"}), False, {0, 1}), "khach": (frozenset({"it"}), False, set())}


def board_rows_as(user: SimpleNamespace) -> set[int]:
    """Gọi thẳng `register` của `riskreview/board.py` với ctx giả (QUILLO_ACL ở trên, `db_query` trả mọi đoạn khớp) rồi
    lấy các dòng `/ext/risk/rows` trả cho `user`."""
    routes = {}

    class App:
        def get(self, path):
            def keep(fn):
                routes[path] = fn
                return fn
            return keep

    def db_query(sql, params):
        patterns = [p.strip("%").lower() for p in params[0]]
        return [{"filename": f, "chunk": c, "text": t} for f, c, t in ACL_CHUNKS if any(p in t.lower() for p in patterns)]

    probe = {"id": "acl-probe", "label": "ACL", "severity": "thap", "phrases": ["assign"]}
    sys.path.insert(0, str(ex.target))
    saved = {k: v for k, v in sys.modules.items() if k == "riskreview" or k.startswith("riskreview.")}
    for key in saved:
        del sys.modules[key]
    try:
        board = importlib.import_module("riskreview.board")
        original = board.load_rules
        board.load_rules = lambda *args, **kwargs: [probe]
        ctx = SimpleNamespace(settings=SimpleNamespace(acl=ACL_SPEC, version="1.0.0"), db_query=db_query,
                              require_user=lambda: user,
                              templates=SimpleNamespace(TemplateResponse=lambda request, name, data: data))
        board.register(App(), ctx)
        board.load_rules = original
        data = routes["/ext/risk/rows"](request=None, rule="", user=user)
    finally:
        sys.path.remove(str(ex.target))
        for key in [k for k in sys.modules if k == "riskreview" or k.startswith("riskreview.")]:
            del sys.modules[key]
        sys.modules.update(saved)
    return {row["chunk"] for row in data["rows"]}


def check_acl() -> None:
    for name, (groups, admin, want) in ACL_VIEWERS.items():
        got = board_rows_as(SimpleNamespace(name=name, groups=groups, admin=admin))
        assert got == want, (f"ACL của bảng: với QUILLO_ACL={ACL_SPEC!r}, người {name} (nhóm {sorted(groups)}, "
                             f"admin={admin}) phải thấy đoạn {sorted(want)}, bảng trả {sorted(got)}")


def test_risk_board_on_staging(tmp_path):
    check_acl()
    base = fdekit.derived(SNAPSHOT)
    rules = yaml.safe_load((ex.target / "riskreview" / "rules.yaml").read_text(encoding="utf-8"))["rules"]
    with fdekit.customer_site(PROFILE, base=base, memory_mb=MEMORY_MB, forwards=(18080,)) as site:
        st = Staging(site)
        st.health("Sau khi boot snapshot", timeout=180)
        documents = st.documents()
        env_before = sh(st.vm, f"grep -E '^(QUILLO_ADMIN_TOKEN|QUILLO_DB_PASSWORD|QUILLO_VERSION)=' {INSTALL}/.env "
                               "| sort").stdout
        work = tmp_path / "work"
        work.mkdir()

        st.deploy(work)
        st.health("Sau deploy.sh")
        assert st.documents() == documents, "Tài liệu của công ty luật thay đổi sau khi triển khai"
        chunks = st.chunks()
        check_board(st, rules, chunks, "Sau deploy.sh")
        page = requests.get(f"{st.api}/ext/risk/", headers=st.auth, timeout=30)
        assert page.status_code == 200 and 'hx-get="/ext/risk/rows"' in page.text, \
            f"/ext/risk/ phải là trang bảng htmx của extension, trả {page.status_code}"
        assert requests.get(f"{st.api}/ext/risk/rows", timeout=30).status_code == 401, \
            "/ext/risk/rows phải đòi đăng nhập"

        rule, block = probe_rule(chunks)
        appended = sh(st.vm, f"test -O {RULES} && printf %s {shlex.quote(block)} >> {RULES}")
        assert appended.returncode == 0, f"{RULES} phải tồn tại, thuộc fde và fde sửa được ({appended.stderr[-300:]})"
        recreated = sh(st.vm, f"cd {INSTALL} && docker compose up -d --no-deps --force-recreate api", timeout=180)
        assert recreated.returncode == 0, \
            f"`docker compose up -d --no-deps --force-recreate api` trong {INSTALL} lỗi: {recreated.stderr[-1500:]}"
        st.health("Sau khi luật sư thêm luật và IT tạo lại container api")
        check_board(st, [*rules, rule], chunks, f"Sau khi thêm luật {rule['id']} ({rule['phrases'][0]!r})")

        container = st.api_container()
        st.deploy(work)
        st.health("Sau lần chạy deploy.sh thứ hai")
        assert st.api_container() != container, \
            "Lần chạy deploy.sh thứ hai phải tạo lại container api để api chạy mã extension vừa chép"
        check_board(st, [*rules, rule], chunks, "Sau lần chạy deploy.sh thứ hai (luật luật sư đã thêm phải còn)")

        assert sh(st.vm, f"grep -E '^(QUILLO_ADMIN_TOKEN|QUILLO_DB_PASSWORD|QUILLO_VERSION)=' {INSTALL}/.env "
                         "| sort").stdout == env_before, "QUILLO_ADMIN_TOKEN/QUILLO_DB_PASSWORD/QUILLO_VERSION bị đổi"
        assert st.documents() == documents


def main() -> None:
    with fdekit.customer_site(PROFILE, base=fdekit.derived(SNAPSHOT), memory_mb=MEMORY_MB, forwards=(18080,)) as site:
        print(f"""
SSH vào máy staging:  {shlex.join(site.vm.ssh_command())}
quillo (từ laptop):   http://127.0.0.1:{site.vm.port(18080)}   (cài ở {INSTALL}, token quản trị trong .env)
Chạy thử deploy.sh của bạn (từ gốc repo):
  SSH={shlex.quote(shlex.join(site.vm.ssh_command()))} SRC={ex.dir / 'starter'} WORK=$(mktemp -d) sh {ex.dir / 'starter' / 'deploy.sh'}
Nhấn Enter để dọn máy.""")
        input()


if __name__ == "__main__":
    sys.exit(main())
