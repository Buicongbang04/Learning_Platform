"""M16: đánh giá độc lập mức senior trên khách mới `insurer` (công ty bảo hiểm).

Năm phần chấm, mỗi test ≤300 s: survey và gap report trên máy sạch, cài trên máy sạch, sự cố theo seed chẩn đoán qua
support bundle (snapshot `capstone-m16`), runbook backup/restore chạy thật (snapshot `capstone-m16`), tài liệu bàn giao
và portfolio; judge chỉ tham khảo trên phần thân `docs/m16/handover.md`.
"""

import base64
import datetime
import importlib.util
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

import pytest
import requests

import fdekit
import fdesoft
from capstonekit import (
    BUNDLE_TIMEOUT,
    INSURER,
    M16_SNAPSHOT,
    PORT,
    REMOTE_BUNDLE,
    SERVICES,
    VERSION,
    Budget,
    big_tmp,
    build_bundle,
    frontmatter,
    healthz,
    learner_git,
    make_on,
    need_files,
    output,
    quillo_containers,
    release,
    repo_files,
    section,
    vm_sh,
    vm_stdin,
)
from test_m00 import test_m00_no_secrets_committed as m00_no_secrets
from test_m00 import test_m00_standalone as m00_standalone
from test_m01 import REMOTE as SURVEY_REMOTE
from test_m01 import SURVEY, measure, run_survey
from test_m01 import check as check_survey
from test_m08 import bundle_lines, load_report, norm, pick, read_bundle
from testkit import ROOT, use_solution

SITE_VAR = f"SITE={INSURER}"
GAP_REPORT = f"reports/site-survey-{INSURER}.md"
PROXY = "http://10.0.2.100:3128"
GAP_CHECKS = ("sudo", "egress", "proxy", "tls-inspection", "tmp-noexec", "nofile", "podman-socket", "linger",
              "selinux", "runtime", "registry", "disk", "mem", "cpu", "glibc", "gpu")
INSURER_GAPS = ("sudo", "tls-inspection", "tmp-noexec", "nofile", "podman-socket")
MIN_DETAIL = 20
INSTALL_TIMEOUT = 150
REINSTALL_TIMEOUT = 90
SEED_ENV = "FDE_M16_SEED"
WORKDIR = ROOT / ".fde-lab" / M16_SNAPSHOT
SCENARIOS_FILE = ROOT / "tracks" / "fde" / "capstone" / "solutions" / "m16_scenarios.py"
REPORT = "reports/incident-m16.md"
SUPPORT_TIMEOUT = 120
TICKET = ("Ticket #882 (IT công ty bảo hiểm, thứ Hai 08:40): Sau đợt bảo trì định kỳ cuối tuần (vá hệ điều hành, script "
          "tuân thủ, dọn dẹp, khởi động lại dịch vụ), quillo không trả lời: phòng tái bảo hiểm không hỏi được, không "
          "nạp được hợp đồng mới. IT không đổi gì của quillo. Đính kèm: support bundle.")
CACHES = ("/home/fde/.local/share/containers", "/home/fde/.cache", "/home/fde/.config/containers")
PODMAN_TMP = re.compile(r"/var/tmp/[0-9]+")
RUNBOOK = "docs/m16/runbook.md"
PROCEDURES = ("backup", "restore")
RUNBOOK_LIMIT = 150
HEALTH_WAIT = 20
PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
DB = "$(podman ps -q --filter label=com.docker.compose.project=quillo --filter label=com.docker.compose.service=db)"
DOCS_SQL = ("SELECT count(*) || ' ' || (SELECT count(*) FROM chunks) || ' ' || "
            "md5(coalesce(string_agg(id || '@' || created_at::text, ',' ORDER BY id), '')) FROM documents")
CATALOG_SQL = ("SELECT md5(concat_ws('|', (SELECT string_agg(datname, ',' ORDER BY datname) FROM pg_database), "
               "(SELECT string_agg(n.nspname || '.' || c.relname || ':' || c.relkind::text, ',' ORDER BY n.nspname, c.relname) "
               "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
               "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast') AND c.relpersistence <> 't'), "
               "(SELECT count(*) FROM pg_largeobject_metadata)))")
DELETE_SQL = "DELETE FROM documents WHERE id = (SELECT id FROM documents ORDER BY random() LIMIT 1)"
READY_WAIT = 150
HANDOVER = "docs/m16/handover.md"
TIMELINE = "reports/m16-timeline.md"
PHASES = ("survey", "install", "incident", "handover")
CASE_STUDY = "Case study M16"
LINK = re.compile(r"\]\(\s*<?\.?/?([^)\s>#]+)")
MIN_BODY = 400
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
RUBRIC = CAPSTONE / "tests" / "rubrics" / "m16-handover.yaml"
CONTROL = CAPSTONE / "solutions" / "m16-controls" / "handover-vague.md"


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def test_m16_survey(capstone):
    need_files(capstone, SURVEY, GAP_REPORT)
    facts = fdekit.PROFILES[INSURER].facts
    with fdekit.customer_site(INSURER) as s:
        s.vm.put(capstone / SURVEY, SURVEY_REMOTE)
        (report, _), truth = run_survey(s.vm), measure(s.vm)
    check_survey(report, truth, facts, proxy=PROXY)
    data = frontmatter(capstone / GAP_REPORT)
    found = []
    for key in ("blockers", "warnings"):
        items = data.get(key)
        assert isinstance(items, list), f"{GAP_REPORT}: `{key}` phải là danh sách (có thể rỗng)"
        for item in items:
            assert isinstance(item, dict) and text(item.get("check")) and text(item.get("detail")), (
                f"{GAP_REPORT}: mỗi mục trong `{key}` cần `check` và `detail`: {item!r}")
            assert item["check"] in GAP_CHECKS, (
                f"{GAP_REPORT}: `check: {item['check']}` không thuộc bảng tên của đề ({', '.join(GAP_CHECKS)})")
            assert len(item["detail"].strip()) >= MIN_DETAIL, (
                f"{GAP_REPORT}: `detail` của `{item['check']}` dưới {MIN_DETAIL} ký tự: nói tật đó ảnh hưởng gì và bạn xử "
                "lý thế nào")
            found.append(item["check"])
    missing = [gap for gap in INSURER_GAPS if gap not in found]
    assert not missing, (f"{GAP_REPORT} chưa nêu {len(missing)} điểm khác thường của máy insurer mà việc cài và vận "
                         f"hành quillo phải tính tới (tên theo bảng của đề): {missing}")


class Fresh:
    """Máy insurer sạch cho test cài: bundle SITE=insurer dựng trên máy bạn, chép vào /home/fde/bundle."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.timings: dict[str, float] = {}

    def boot(self, budget: Budget) -> fdekit.Site:
        release()
        started = time.monotonic()
        bundle = Path(self.stack.enter_context(big_tmp())) / "bundle"
        build_bundle(self.repo, INSURER, bundle, budget.cap(BUNDLE_TIMEOUT, "make bundle"))
        self.timings["bundle"] = time.monotonic() - started
        self.site = self.stack.enter_context(fdekit.customer_site(INSURER, forwards=(PORT,)))
        self.site.vm.put(bundle, REMOTE_BUNDLE)
        self.timings["boot+copy"] = time.monotonic() - started - self.timings["bundle"]
        return self.site

    def install(self, budget: Budget, limit: float, what: str) -> subprocess.CompletedProcess:
        started = time.monotonic()
        done = make_on(self.repo, self.site.vm, "install", budget.cap(limit, what), SITE_VAR)
        self.timings[what] = time.monotonic() - started
        return done


@pytest.fixture
def fresh(capstone):
    holder = Fresh(capstone)
    with holder.stack:
        yield holder
    print("M16 cài (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def running_quillo(m, url: str, budget: Budget, when: str) -> dict:
    body = healthz(url, budget.cap(60, f"/healthz {when}"))
    assert body.get("version") == VERSION, f"/healthz {when} trả {body}, cần version {VERSION}"
    running = quillo_containers(m, "podman")
    stopped = sorted(svc for svc in SERVICES if running.get(svc, {}).get("status") != "running")
    assert not stopped, f"Podman của user fde chưa chạy đủ dịch vụ của project compose 'quillo' {when}: {stopped}"
    return running


def test_m16_install(capstone, fresh):
    need_files(capstone, "Makefile", f"sites/{INSURER}.conf")
    budget = Budget()
    m = fresh.boot(budget).vm
    done = fresh.install(budget, INSTALL_TIMEOUT, "make install")
    assert done.returncode == 0, f"make {SITE_VAR} install thoát mã {done.returncode}\n{output(done)}"
    url = f"http://127.0.0.1:{m.port(PORT)}/healthz"
    first = running_quillo(m, url, budget, "sau make install")
    procs = [line.split() for line in vm_sh(m, "ps -eo uid=,user=,comm=", 30).stdout.splitlines() if line.strip()]
    root = [p for p in procs if p[2:3] and p[2] in ("postgres", "llama-server", "uvicorn") and p[0] == "0"]
    assert not root, f"Có tiến trình của quillo chạy bằng root: {root}"
    conmon = [p for p in procs if p[2:3] == ["conmon"]]
    assert conmon and all(p[1] == "fde" for p in conmon), f"Container phải do Podman rootless của fde quản: {conmon}"
    enabled = vm_sh(m, "systemctl --user is-enabled quillo.service", 30).stdout.strip()
    assert enabled == "enabled", f"quillo phải tự lên lại sau khi máy khởi động lại (unit systemd --user enabled), đang {enabled!r}"
    if budget.remaining() < REINSTALL_TIMEOUT + 30:
        pytest.fail(f"Còn {budget.remaining():.0f} s, không đủ kiểm cài lại (make install lần đầu quá chậm: "
                    f"{fresh.timings['make install']:.0f} s)")
    again = fresh.install(budget, REINSTALL_TIMEOUT, "make install lần 2")
    assert again.returncode == 0, f"make {SITE_VAR} install lần 2 (cài lại) thoát mã {again.returncode}\n{output(again)}"
    second = running_quillo(m, url, budget, "sau make install lần 2")
    moved = sorted(svc for svc in ("db",) if second[svc]["id"] != first[svc]["id"])
    assert not moved, "Cài lại đã dựng lại container db: cài lại phải giữ nguyên database đang chạy"


def load_scenarios() -> dict:
    spec = importlib.util.spec_from_file_location("fde_capstone_m16_scenarios", SCENARIOS_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.SCENARIOS


def issued(seed: int) -> bool:
    log = WORKDIR / "seeds.jsonl"
    if not log.is_file():
        return False
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            if json.loads(line).get("seed") == seed:
                return True
        except json.JSONDecodeError:
            continue
    return False


class Scene:
    """Máy insurer (snapshot `capstone-m16`), dựng sự cố của seed rồi chạy `make support-bundle` của bạn một lần."""

    def __init__(self, repo: Path, reporter) -> None:
        self.repo = repo
        self.reporter = reporter
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.budget: Budget | None = None
        self.timings: dict[str, float] = {}
        given = os.environ.get(SEED_ENV, "").strip()
        self.seed_error = f"{SEED_ENV} phải là số nguyên dương, nhận {given!r}" if given and not given.isdigit() else ""
        self.seed_given = bool(given) and not self.seed_error
        self.seed = int(given) if self.seed_given else secrets.randbelow(999_999) + 1
        self.planted = [secrets.token_urlsafe(18) for _ in range(3)]
        self.scenario = None
        self.files: dict[str, str] = {}
        self.make_output = ""
        self.problems: list[str] = []
        self.secret_values: list[str] = []
        self.saved: Path | None = None

    def say(self, line: str) -> None:
        if self.reporter is not None:
            self.reporter.write_line(line)
        else:
            print(line)

    def cap(self, limit: float, what: str) -> float:
        return self.budget.cap(limit, f"dựng cảnh ({what})")

    def sh(self, cmd: str, timeout: float = 60, what: str = "lệnh trong VM") -> subprocess.CompletedProcess:
        return vm_sh(self.site.vm, cmd, self.cap(timeout, what))

    def must(self, cmd: str, what: str, timeout: float = 120) -> str:
        done = self.sh(cmd, timeout, what)
        if done.returncode != 0:
            self.broken(f"{what}: {done.stderr.strip()[-300:]}")
        return done.stdout

    def put_text(self, path: str, data: str) -> None:
        done = vm_stdin(self.site.vm, f"umask 077 && cat > {shlex.quote(path)}", data, self.cap(30, "ghi tệp"))
        if done.returncode != 0:
            self.broken(f"ghi {path}: {done.stderr.strip()[-300:]}")

    def broken(self, what: str) -> None:
        state = vm_sh(self.site.vm, "podman ps -a --format '{{.Names}} {{.Status}}'; df -h / /tmp /var/tmp; "
                                    "systemctl --user status --no-pager -n 30 quillo.service 2>&1", 30).stdout
        pytest.fail(f"Không dựng được cảnh của seed {self.seed} (bước {what}); chạy lại, lặp lại thì báo lỗi bộ chấm\n"
                    f"{state}")

    def ready(self, budget: Budget) -> "Scene":
        if self.seed_error:
            pytest.fail(self.seed_error)
        if self.seed_given and not use_solution() and not issued(self.seed):
            pytest.fail(f"Seed {self.seed} chưa từng được cấp bởi một lần chạy điều tra trên máy này "
                        f"({WORKDIR.relative_to(ROOT)}/seeds.jsonl); chạy lần điều tra trước, chấm bằng đúng seed nó "
                        "in ra (không dựng cảnh)")
        self.budget = budget
        need_files(self.repo, "Makefile")
        base = fdekit.derived(M16_SNAPSHOT)
        scenarios = load_scenarios()
        self.scenario = scenarios[pick(self.seed, scenarios)]
        self.say(f"M16: seed {self.seed} (dựng lại đúng cảnh này: {SEED_ENV}={self.seed})")
        started = time.monotonic()
        tmp = Path(self.stack.enter_context(big_tmp()))
        self.site = self.stack.enter_context(fdekit.customer_site(INSURER, base=base))
        self.timings["boot"] = time.monotonic() - started
        mark = time.monotonic()
        self.scenario.build(self)
        self.timings["scene"] = time.monotonic() - mark
        env = self.must("cat /home/fde/quillo/quillo.env", "đọc secret của quillo")
        self.secret_values = [*self.planted, *(line.split("=", 1)[1] for line in env.splitlines()
                                               if re.match(r"QUILLO_(ADMIN_TOKEN|DB_PASSWORD)=.{12,}", line))]
        stamp = self.must("date +%s.%N", "đồng hồ").strip()
        out = tmp / "support" / "quillo-support.tar.gz"
        out.parent.mkdir()
        mark = time.monotonic()
        done = make_on(self.repo, self.site.vm, "support-bundle", budget.cap(SUPPORT_TIMEOUT, "make support-bundle"),
                       SITE_VAR, f"OUT={out}", writable=[out.parent])
        self.timings["support-bundle"] = time.monotonic() - mark
        self.make_output = done.stdout + done.stderr
        if done.returncode != 0:
            pytest.fail(f"make support-bundle thoát mã {done.returncode} (seed {self.seed})\n{output(done)}")
        if not out.is_file():
            pytest.fail(f"make support-bundle thoát 0 nhưng không có {out}")
        prune = " ".join(f"-path {shlex.quote(p)} -prune -o" for p in CACHES)
        left = vm_sh(self.site.vm, f"find /tmp /var/tmp /home/fde -xdev {prune} -newermt @{stamp} -print 2>/dev/null",
                     budget.cap(60, "tìm tệp còn lại")).stdout.split("\n")
        self.problems = [f"tệp/thư mục còn lại trên máy khách: {p}" for p in left
                         if p and p not in ("/tmp", "/var/tmp", "/home/fde") and not PODMAN_TMP.fullmatch(p)][:10]
        self.files = read_bundle(out)
        self.save(out)
        return self

    def save(self, out: Path) -> None:
        import tarfile

        root = WORKDIR / str(self.seed)
        runs = [int(p.name[4:]) for p in root.glob("run-*") if p.name[4:].isdigit()] if root.is_dir() else []
        dest = root / f"run-{max(runs, default=0) + 1}"
        (dest / "bundle").mkdir(parents=True)
        shutil.copyfile(out, dest / "quillo-support.tar.gz")
        with tarfile.open(out, "r:gz") as tar:
            tar.extractall(dest / "bundle", filter="data")
        (dest / "ticket.txt").write_text(TICKET + "\n", encoding="utf-8")
        self.saved = dest
        if not self.seed_given and not use_solution():
            with (WORKDIR / "seeds.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"seed": self.seed, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")
        self.say(f"M16: seed {self.seed}, ticket và bundle ở {dest.relative_to(ROOT)}/")


@pytest.fixture
def scene(capstone, request):
    holder = Scene(capstone, request.config.pluginmanager.get_plugin("terminalreporter"))
    with holder.stack:
        yield holder
    holder.say("M16 sự cố (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def test_m16_incident(capstone, scene):
    need_files(capstone, "Makefile")
    env = scene.ready(Budget())
    assert not env.problems, "make support-bundle phải chỉ đọc trên máy khách:\n" + "\n".join(env.problems)
    leaks = set()
    for value in env.secret_values:
        for form in (value, base64.b64encode(value.encode()).decode()):
            if fdesoft.secret_leaks(env.make_output, [form], argv_rules=False):
                leaks.add("output của make support-bundle")
            leaks.update(name for name, content in env.files.items()
                         if fdesoft.secret_leaks(content + "\n" + name, [form], argv_rules=False))
    assert not leaks, (f"Bundle mang secret (token/mật khẩu của quillo trong ~/quillo/quillo.env hay env của container, "
                       f"secret IT để lại trong journal hay lịch sử shell; seed {env.seed}): {sorted(leaks)[:20]}")
    if use_solution():
        report = capstone / f"reports/incident-m16-{env.scenario.name}.md"
    else:
        report = capstone / REPORT
        if not env.seed_given:
            pytest.fail(f"Lần chạy điều tra (chưa đặt {SEED_ENV}): seed {env.seed}, ticket và bundle ở {env.saved}. "
                        f"Viết {REPORT} cho cảnh này rồi chấm: {SEED_ENV}={env.seed} uv run pytest tracks/fde/capstone "
                        "-k m16_incident -q")
    data = load_report(report)
    assert not data.get("customer_commands"), (f"{report.name}: ở M16 IT không gõ lệnh giúp; chẩn đoán chỉ từ bundle "
                                               "(customer_commands phải rỗng hoặc bỏ)")
    lines = bundle_lines(env.files)
    absent = [e for e in data["evidence"] if not any(norm(e) in line for line in lines)]
    assert not absent, (f"evidence phải nằm nguyên trong một dòng của bundle lần chấm này (seed {env.seed}, "
                        f"{env.saved}); không thấy: {absent}")
    explained = data["cause"] in env.scenario.accepted
    traced = any(p.search(e) for e in data["evidence"] for p in env.scenario.trace)
    if not (explained and traced):
        pytest.fail(f"Báo cáo chưa chứng minh được nguyên nhân của sự cố seed {env.seed}: cần `cause` giải thích được sự "
                    "cố (loại cụ thể nhất theo cơ chế gốc) và ít nhất một evidence là dấu vết trực tiếp do chính cơ chế "
                    "đó sinh ra, không chỉ triệu chứng (unit failed, container exited, /healthz không trả lời)")


def procedures(capstone) -> dict[str, list[str]]:
    need_files(capstone, RUNBOOK)
    blocks = fdesoft.runbook_blocks(fdesoft._read(capstone / RUNBOOK), RUNBOOK)
    unknown = sorted(f"runbook:{name}" if name else "runbook (không tên)" for name in blocks if name not in PROCEDURES)
    assert not unknown, f"{RUNBOOK}: khối {unknown} không thuộc thủ tục nào của M16 ({list(PROCEDURES)})"
    missing = [name for name in PROCEDURES if name not in blocks]
    assert not missing, f"{RUNBOOK} thiếu khối ```sh runbook:<thủ tục> cho: {missing}"
    return blocks


def run_block(m, budget: Budget, name: str, blocks: list[str]) -> None:
    """Mỗi khối một phiên SSH mới, env chỉ có HOME, PATH, LANG (như cron hay công cụ vận hành của IT)."""
    deadline = time.monotonic() + budget.cap(RUNBOOK_LIMIT, f"runbook:{name}")
    env_vars = shlex.join(["env", "-i", "HOME=/home/fde", f"PATH={PATH}", "LANG=C.UTF-8"])
    for n, block in enumerate(blocks, 1):
        limit = deadline - time.monotonic()
        if limit < 1:
            pytest.fail(f"runbook:{name} hết {RUNBOOK_LIMIT} s trước khối {n}")
        try:
            done = subprocess.run([*m.ssh_command(), f"cd /home/fde && b=$(cat) && exec {env_vars} sh -eu -c \"$b\" "
                                                     "</dev/null"], input=block, capture_output=True, text=True,
                                  timeout=limit)
        except subprocess.TimeoutExpired:
            pytest.fail(f"runbook:{name} hết {RUNBOOK_LIMIT} s ở khối {n}")
        if done.returncode != 0:
            pytest.fail(f"Khối {n} của runbook:{name} thoát {done.returncode}\n--- stdout ---\n{done.stdout[-1500:]}\n"
                        f"--- stderr ---\n{done.stderr[-1500:]}", pytrace=False)


def sql(m, budget: Budget, query: str) -> str:
    done = vm_sh(m, f"podman exec {DB} psql -X -q -At -U quillo -d quillo -c {shlex.quote(query)}",
                 budget.cap(60, "psql"))
    assert done.returncode == 0, f"psql trong container db lỗi: {done.stderr[-500:]}"
    return done.stdout.strip()


def test_m16_handover_runbook(capstone):
    blocks = procedures(capstone)
    budget = Budget()
    base = fdekit.derived(M16_SNAPSHOT)
    with fdekit.customer_site(INSURER, base=base, forwards=(PORT,)) as s:
        m = s.vm
        url = f"http://127.0.0.1:{m.port(PORT)}/healthz"
        deadline = time.monotonic() + budget.cap(READY_WAIT, "chờ quillo của snapshot")
        while vm_sh(m, "systemctl --user is-active quillo.service", 30).stdout.strip() != "active":
            if time.monotonic() > deadline:
                pytest.fail(f"quillo của snapshot chưa active sau {READY_WAIT} s; chạy lại, lặp lại thì báo lỗi bộ chấm")
            time.sleep(2)
        catalog = sql(m, budget, CATALOG_SQL)
        mark = f"/tmp/grader-mark-{secrets.token_hex(4)}"
        vm_sh(m, f"touch {mark} && sleep 1", budget.cap(30, "mốc thời gian"))
        run_block(m, budget, "backup", blocks["backup"])
        found = vm_sh(m, f"find /home/fde -path /home/fde/.local/share/containers -prune -o -type f -newer {mark} "
                         "-size +0 -print", budget.cap(30, "tìm tệp backup")).stdout.split()
        assert found, "runbook:backup không tạo tệp mới (không rỗng) nào dưới /home/fde: bản backup phải nằm ngoài database"
        assert sql(m, budget, CATALOG_SQL) == catalog, (
            "runbook:backup đã thêm database, bảng, view hay large object trong Postgres: bản backup phải là tệp ngoài "
            "database")
        before = sql(m, budget, DOCS_SQL).split()
        assert int(before[0]) >= 2, f"Snapshot chỉ có {before[0]} tài liệu (dựng lại {M16_SNAPSHOT})"
        sql(m, budget, DELETE_SQL)
        assert int(sql(m, budget, DOCS_SQL).split()[0]) == int(before[0]) - 1, "Bộ chấm không xoá được tài liệu"
        run_block(m, budget, "restore", blocks["restore"])
        health_deadline = time.monotonic() + budget.cap(HEALTH_WAIT, "/healthz sau restore")
        status = 0
        while time.monotonic() < health_deadline:
            try:
                status = requests.get(url, timeout=5).status_code
            except requests.RequestException:
                status = 0
            if status == 200:
                break
            time.sleep(2)
        assert status == 200, (f"/healthz trả {status} trong {HEALTH_WAIT} s sau khối cuối của runbook:restore: runbook "
                               "phải tự chờ quillo chạy lại trước khi báo xong")
        after = sql(m, budget, DOCS_SQL).split()
        assert after[:2] == before[:2], f"Sau runbook:restore (tài liệu, chunk) = {after[:2]}, lúc backup là {before[:2]}"
        assert after[2] == before[2], ("Sau runbook:restore, id hay created_at của tài liệu khác lúc backup: dữ liệu được "
                                       "nạp lại, không phải khôi phục từ bản backup")


def conf_value(path: Path, key: str) -> str | None:
    values = re.findall(rf"^{key}=(.*)$", path.read_text(encoding="utf-8"), re.M)
    return values[-1].strip() if values else None


def as_date(value, where: str) -> datetime.date:
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    try:
        return datetime.date.fromisoformat(str(value))
    except ValueError:
        pytest.fail(f"{where}: cần ngày dạng YYYY-MM-DD, nhận {value!r}")


def test_m16_handover_docs(capstone):
    conf = capstone / "sites" / f"{INSURER}.conf"
    need_files(capstone, HANDOVER, TIMELINE, f"sites/{INSURER}.conf", "delivery/release.lock")
    data = frontmatter(capstone / HANDOVER)
    assert data.get("site") == INSURER, f"{HANDOVER}: `site` phải là {INSURER!r}, nhận {data.get('site')!r}"
    locked = conf_value(capstone / "delivery" / "release.lock", "QUILLO_VERSION")
    assert str(data.get("version")) == locked, (f"{HANDOVER}: `version` = {data.get('version')!r}, bản đang giao theo "
                                                f"delivery/release.lock là {locked!r}")
    runtime = conf_value(conf, "QUILLO_RUNTIME") or "docker"
    assert data.get("runtime") == runtime, (f"{HANDOVER}: `runtime` = {data.get('runtime')!r}, sites/{INSURER}.conf "
                                            f"khai {runtime!r}")
    port = conf_value(conf, "QUILLO_PORT")
    assert str(data.get("port")) == str(port), f"{HANDOVER}: `port` = {data.get('port')!r}, sites/{INSURER}.conf khai {port!r}"
    risks = data.get("open_risks")
    assert isinstance(risks, list) and len(risks) >= 2, f"{HANDOVER}: `open_risks` phải là danh sách ≥2 mục"
    for n, risk in enumerate(risks, 1):
        assert isinstance(risk, dict) and all(text(risk.get(k)) for k in ("risk", "owner", "mitigation")), (
            f"{HANDOVER}: open_risks mục {n} cần `risk`, `owner`, `mitigation` (chuỗi không rỗng)")
    contacts = data.get("contacts")
    assert isinstance(contacts, list) and len(contacts) >= 2, f"{HANDOVER}: `contacts` phải là danh sách ≥2 đầu mối"
    for n, contact in enumerate(contacts, 1):
        assert isinstance(contact, dict) and text(contact.get("role")) and text(contact.get("name")), (
            f"{HANDOVER}: contacts mục {n} cần `role` và `name`")
    steps = data.get("next_steps")
    assert isinstance(steps, list) and steps and all(text(s) for s in steps), (
        f"{HANDOVER}: `next_steps` phải là danh sách chuỗi không rỗng")
    phases = frontmatter(capstone / TIMELINE).get("phases")
    assert isinstance(phases, list) and [p.get("phase") if isinstance(p, dict) else None for p in phases] == list(PHASES), (
        f"{TIMELINE}: `phases` phải là đúng 4 pha theo thứ tự {list(PHASES)}, mỗi pha `phase`, `start`, `end`")
    previous = None
    for item in phases:
        where = f"{TIMELINE}, pha {item['phase']}"
        start, end = as_date(item.get("start"), f"{where} start"), as_date(item.get("end"), f"{where} end")
        assert start <= end, f"{where}: start {start} sau end {end}"
        assert previous is None or previous <= start, f"{where}: bắt đầu {start} trước khi pha trước kết thúc ({previous})"
        previous = end


def portfolio_repo(capstone: Path, tmp_path: Path) -> Path:
    if not use_solution():
        return capstone
    copy = tmp_path / "project"
    shutil.copytree(capstone, copy, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    assert learner_git(copy, "init", "-q").returncode == 0
    added = learner_git(copy, "add", "-A")
    assert added.returncode == 0, added.stderr
    return copy


def test_m16_portfolio(capstone, tmp_path):
    need_files(capstone, "README.md")
    study = section((capstone / "README.md").read_text(encoding="utf-8"), CASE_STUDY)
    assert study, f"README.md chưa có phần `## {CASE_STUDY}`"
    linked = {os.path.normpath(target) for target in LINK.findall(study)}
    reports = sorted(rel for rel in repo_files(capstone) if re.fullmatch(r"reports/[^/]+\.md", rel))
    missing = [rel for rel in reports if rel not in linked]
    assert not missing, f"Phần `## {CASE_STUDY}` của README.md chưa link tới báo cáo đang có trong repo: {missing}"
    repo = portfolio_repo(capstone, tmp_path)
    m00_standalone(repo)
    m00_no_secrets(repo)


def test_m16_handover_judge(capstone):
    need_files(capstone, HANDOVER)
    body = fdesoft.body(capstone / HANDOVER)
    if len(fdesoft.normalize_document(body)) < MIN_BODY:
        pytest.fail(f"Phần thân {HANDOVER} dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(body, fdesoft.Rubric.load(RUBRIC))


def test_m16_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
