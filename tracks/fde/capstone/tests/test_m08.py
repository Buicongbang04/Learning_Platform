"""M08: sự cố ở hiện trường, chẩn đoán chỉ qua support bundle.

Lần chạy điều tra (chưa đặt `FDE_M08_SEED`): dựng cảnh theo một seed ngẫu nhiên, chạy `make support-bundle` của bạn, lưu
bundle vào `.fde-lab/capstone-m08/<seed>/` và in seed. Lần chấm: `FDE_M08_SEED=<seed>` dựng lại đúng cảnh đó, lấy bundle
mới bằng script của bạn và chấm `reports/incident-m08.md` trên bundle mới đó.
"""

import base64
import importlib.util
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import tarfile
import time
from contextlib import ExitStack
from pathlib import Path

import pytest

import fdekit
from capstonekit import (
    MEMORY_MB,
    NAMESPACE,
    PROD,
    RELEASE,
    VERSION,
    Budget,
    big_tmp,
    cuad_texts,
    frontmatter,
    k8s_diagnostics,
    make_on,
    need_files,
    output,
    vm_sh,
    wait_workloads,
)
from testkit import ROOT, use_solution

SNAPSHOT = "capstone-m07"
SEED_ENV = "FDE_M08_SEED"
WORKDIR = ROOT / ".fde-lab" / "capstone-m08"
SCENARIOS_FILE = ROOT / "tracks" / "fde" / "capstone" / "solutions" / "m08_scenarios.py"
REPORT = "reports/incident-m08.md"
SITE_VAR = f"SITE={PROD}"
READY_WAIT = 150
SUPPORT_TIMEOUT = 120
MAX_BUNDLE_BYTES = 50 * 1024 * 1024
MAX_MEMBERS = 5000
MAX_COMMANDS = 8
MIN_EVIDENCE, MAX_EVIDENCE = 2, 8
MIN_EVIDENCE_CHARS = 12
MIN_TEXT = 20
CAUSES = ("disk-full", "memory-pressure", "dns", "network-blocked", "proxy-misrouting", "tls-trust", "credentials",
          "permission", "resource-limit", "config-error", "product-bug")
TICKET = ("Ticket #4471 (IT công ty luật, 09:12): Từ chiều qua, hợp đồng mới phòng pháp chế và phòng tài chính đưa lên "
          "\\\\fileserver\\contracts không hỏi ra được trong quillo; luật sư hỏi về hợp đồng cũ vẫn có trích dẫn bình "
          "thường. Trong tuần IT có làm vài việc bảo trì định kỳ trên cluster và file server. Đính kèm: support bundle.")
SECRETISH = re.compile(r"pass|secret|token|key|auth|bearer|cred|://\S*@", re.I)
STATE_KINDS = "deployments,statefulsets,daemonsets,cronjobs,services,configmaps,secrets,persistentvolumeclaims," \
              "networkpolicies,serviceaccounts"
CACHES = ("/home/fde/.kube/cache", "/home/fde/.cache", "/home/fde/.config/helm", "/home/fde/.local/share/helm")
SHELL_META = re.compile(r"[|;&$<>`\\\n\r]")
SECRET_ARG = re.compile(r"secret|\.ssh|shadow|sudoers|\.env\b|environ|\.kube/config|private|\.key$|\.pem$|"
                        r"bash_history|k3s\.yaml|token", re.I)
SYSTEM_COMMANDS = {"df", "du", "free", "uptime", "uname", "date", "hostname", "nproc", "ls", "stat", "findmnt",
                   "lsblk", "ip", "ss", "getent", "cat", "head", "tail", "grep", "wc", "id"}
KUBECTL_SUB = {"get", "describe", "logs", "top", "events", "version", "api-resources", "api-versions", "explain",
               "auth"}
KUBECTL_BANNED = ("--kubeconfig", "--token", "--as", "--server", "-s", "--context", "--user", "--cluster", "--raw",
                  "-f", "--follow", "-w", "--watch", "--watch-only", "--client-certificate", "--client-key")
HELM_SUB = {"list", "ls", "status", "history", "version"}
VALUE_FLAGS = {"-n", "--namespace", "-l", "--selector", "-o", "--output", "-c", "--container", "--field-selector",
               "--tail", "--since", "--sort-by", "-L", "--label-columns", "--max", "--revision", "--since-time"}


def load_scenarios() -> dict:
    spec = importlib.util.spec_from_file_location("fde_capstone_m08_scenarios", SCENARIOS_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.SCENARIOS


def load_snapshot_module():
    source = fdekit.DERIVED[SNAPSHOT].source
    spec = importlib.util.spec_from_file_location("fde_capstone_m07_snapshot", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pick(seed: int, names) -> str:
    import random

    ordered = sorted(names)
    return ordered[random.Random(seed).randrange(len(ordered))]


def check_command(command: str) -> str:
    """Lý do khách từ chối lệnh (rỗng là khách đồng ý gõ). Quy tắc nằm trong đề M08."""
    if not isinstance(command, str) or not command.strip():
        return "lệnh rỗng"
    if len(command) > 300:
        return "lệnh dài quá 300 ký tự"
    if SHELL_META.search(command):
        return "khách chỉ gõ một lệnh đơn: không |, ;, &, $, <, >, backtick, \\"
    try:
        argv = shlex.split(command)
    except ValueError as error:
        return f"không tách được lệnh: {error}"
    name, args = argv[0], argv[1:]
    if any(SECRET_ARG.search(a) for a in args):
        return "khách không mở hay in Secret, token, khoá, kubeconfig, lịch sử shell"
    if name == "kubectl":
        words = positional(args)
        if not words or words[0] not in KUBECTL_SUB:
            return f"kubectl chỉ được: {', '.join(sorted(KUBECTL_SUB))}"
        if words[0] == "auth" and words[1:2] != ["can-i"]:
            return "kubectl auth chỉ được can-i"
        if any(a.split("=")[0] in KUBECTL_BANNED for a in args):
            return "kubectl không đổi danh tính/cluster, không --raw, không theo dõi liên tục (-f, -w)"
        return ""
    if name == "helm":
        words = positional(args)
        if not words or (words[0] not in HELM_SUB and words[:2] != ["get", "values"]):
            return "helm chỉ được: list, status, history, version, get values"
        if any(a.startswith("--kube") for a in args):
            return "helm không đổi kubeconfig/danh tính"
        return ""
    if name not in SYSTEM_COMMANDS:
        return f"khách chỉ chạy kubectl, helm hay lệnh chỉ đọc: {', '.join(sorted(SYSTEM_COMMANDS))}"
    if name == "tail" and any(a.startswith("-") and not a.startswith("--") and set(a[1:]) & set("fF")
                              or a.startswith("--follow") for a in args):
        return "tail không -f"
    if name == "grep" and any(a.startswith("-") and not a.startswith("--") and set(a[1:]) & set("rR")
                              or a.startswith(("--recursive", "--dereference-recursive")) for a in args):
        return "grep không đệ quy"
    if name == "date" and any(a.startswith(("-s", "--set")) for a in args):
        return "date chỉ xem"
    if name == "hostname" and any(not a.startswith("-") or a not in ("-f", "-i", "-I", "-s", "-d", "-A") for a in args):
        return "hostname chỉ xem"
    if name == "ip" and any(a in ("add", "del", "delete", "change", "replace", "set", "flush") for a in args):
        return "ip chỉ xem"
    return ""


def positional(args: list[str]) -> list[str]:
    words, skip = [], False
    for arg in args:
        if skip:
            skip = False
        elif arg in VALUE_FLAGS:
            skip = True
        elif not arg.startswith("-"):
            words.append(arg)
    return words


def norm(text: str) -> str:
    return " ".join(text.split())


def forms(value: str) -> list[str]:
    return [value, base64.b64encode(value.encode()).decode()]


class Scene:
    """Máy lawfirm-prod (snapshot `capstone-m07`) cùng Keycloak và file share, dựng sự cố của seed một lần cho cả
    milestone ở test đầu cần nó, rồi chạy `make support-bundle` của bạn đúng một lần."""

    def __init__(self, repo: Path, reporter) -> None:
        self.repo = repo
        self.reporter = reporter
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.failed = ""
        self.timings: dict[str, float] = {}
        self.budget: Budget | None = None
        given = os.environ.get(SEED_ENV, "").strip()
        self.seed_error = f"{SEED_ENV} phải là số nguyên dương, nhận {given!r}" if given and not given.isdigit() else ""
        self.seed_given = bool(given) and not self.seed_error
        self.seed = int(given) if self.seed_given else secrets.randbelow(999_999) + 1
        import random

        self.rng = random.Random(self.seed)
        self.planted = [secrets.token_urlsafe(18) for _ in range(7)]
        self.scenario = None
        self.cuad: dict[str, str] = {}
        self.snapshot = None
        self.facts: dict = {}
        self.problems: list[str] = []
        self.files: dict[str, str] = {}
        self.make_output = ""
        self.secret_values: list[str] = []
        self.saved: Path | None = None

    def say(self, line: str) -> None:
        if self.reporter is not None:
            self.reporter.write_line(line)
        else:
            print(line)

    def sh(self, cmd: str, timeout: float = 60, what: str = "lệnh trong VM") -> subprocess.CompletedProcess:
        return vm_sh(self.site.vm, cmd, self.cap(timeout, what))

    def must(self, cmd: str, what: str, timeout: float = 120) -> str:
        done = self.sh(cmd, timeout, what)
        if done.returncode != 0:
            self.broken(f"{what}: {done.stderr.strip()[-300:]}")
        return done.stdout

    def kjson(self, args: str, what: str = "đọc namespace") -> dict:
        return json.loads(self.must(f"kubectl -n {NAMESPACE} {args} -o json", what, 60))

    def stdin(self, cmd: str, data: str, what: str, ok: str = "") -> None:
        limit = self.cap(120, what)
        try:
            done = subprocess.run([*self.site.vm.ssh_command(), cmd], input=data, capture_output=True, text=True,
                                  timeout=limit)
        except subprocess.TimeoutExpired:
            self.broken(f"{what}: quá {limit:.0f} s")
        if done.returncode != 0 and not (ok and ok in done.stderr):
            self.broken(f"{what}: {done.stderr.strip()[-300:]}")

    def apply(self, text: str, what: str, *flags: str) -> None:
        self.stdin(shlex.join(["kubectl", "-n", NAMESPACE, "apply", *flags, "-f", "-"]), text, what)

    def create(self, text: str, what: str) -> None:
        """`kubectl create -f -`; object đã có (AlreadyExists) cũng là đạt."""
        self.stdin(shlex.join(["kubectl", "-n", NAMESPACE, "create", "-f", "-"]), text, what, ok="AlreadyExists")

    def put_text(self, path: str, text: str) -> None:
        self.stdin(f"umask 077 && cat > {shlex.quote(path)}", text, "ghi tệp")

    def cap(self, limit: float, what: str) -> float:
        return self.budget.cap(limit, f"dựng cảnh ({what})")

    def broken(self, what: str) -> None:
        pytest.fail(f"Không dựng được cảnh của seed {self.seed} (bước {what}); chạy lại, lặp lại thì báo lỗi bộ chấm\n"
                    f"{k8s_diagnostics(self.site.vm)}")

    def ready(self, budget: Budget) -> "Scene":
        try:
            return self._ready(budget)
        except pytest.skip.Exception:
            self.failed = ""
            raise

    def _ready(self, budget: Budget) -> "Scene":
        if self.seed_error:
            pytest.fail(self.seed_error)
        if self.seed_given and not use_solution() and not issued(self.seed):
            pytest.fail(f"Seed {self.seed} chưa từng được cấp bởi một lần chạy điều tra trên máy này "
                        f"({WORKDIR.relative_to(ROOT)}/seeds.jsonl); chạy lần điều tra trước, chấm bằng đúng seed nó "
                        "in ra (không dựng cảnh)")
        if self.failed:
            pytest.fail(f"Cảnh M08 chưa dựng được ở test trước: {self.failed}")
        if self.site is not None:
            return self
        self.budget = budget
        need_files(self.repo, "Makefile")
        self.cuad = cuad_texts()
        base = fdekit.derived(SNAPSHOT)
        self.snapshot = load_snapshot_module()
        scenarios = load_scenarios()
        self.scenario = scenarios[pick(self.seed, scenarios)]
        self.say(f"M08: seed {self.seed} (dựng lại đúng cảnh này: {SEED_ENV}={self.seed})")
        self.failed = f"dựng cảnh seed {self.seed} lỗi (xem test đầu tiên của milestone)"
        started = time.monotonic()
        tmp = Path(self.stack.enter_context(big_tmp()))
        site = self.stack.enter_context(fdekit.customer_site(PROD, memory_mb=MEMORY_MB, base=base,
                                                             extra_services=("keycloak", "fileshare")))
        self.site = site
        self.timings["boot"] = time.monotonic() - started
        self.wait_fresh(budget.cap(READY_WAIT, "chờ quillo của snapshot sẵn sàng"))
        self.timings["ready"] = time.monotonic() - started - self.timings["boot"]
        mark = time.monotonic()
        self.scenario.build(self)
        self.timings["scene"] = time.monotonic() - mark
        self.facts = collect_facts(self)
        stamp = self.must("date +%s.%N", "đồng hồ").strip()
        out = tmp / "support" / "quillo-support.tar.gz"
        out.parent.mkdir()
        mark = time.monotonic()
        done = make_on(self.repo, site.vm, "support-bundle", budget.cap(SUPPORT_TIMEOUT, "make support-bundle"),
                       SITE_VAR, f"OUT={out}", writable=[out.parent])
        self.timings["support-bundle"] = time.monotonic() - mark
        self.make_output = done.stdout + done.stderr
        if done.returncode != 0:
            self.failed = f"make support-bundle thoát mã {done.returncode}"
            pytest.fail(f"make support-bundle thoát mã {done.returncode} (seed {self.seed})\n{output(done)}")
        if not out.is_file():
            self.failed = "make support-bundle không tạo tệp OUT"
            pytest.fail(f"make support-bundle thoát 0 nhưng không có {out}")
        self.problems = readonly_problems(self, stamp)
        self.files = read_bundle(out)
        self.secret_values = namespace_secret_values(self)
        self.save(out)
        self.failed = ""
        return self

    def wait_fresh(self, timeout: float) -> None:
        """Chờ mọi pod đang chạy của release `Ready` với container khởi động sau lần boot này (status trong snapshot là
        của lần tắt máy, `availableReplicas` cũ vẫn còn); một hạn chung cho cả việc chờ."""
        deadline = time.monotonic() + timeout
        m = self.site.vm
        wait_workloads(m, timeout)
        boot = self.must("date -u -d \"$(uptime -s)\" +%Y-%m-%dT%H:%M:%SZ", "giờ boot", 30).strip()
        stale: list[str] = ["chưa kiểm"]
        while time.monotonic() < deadline:
            stale = []
            for pod in self.kjson(f"get pods -l app.kubernetes.io/instance={RELEASE}", "chờ quillo sẵn sàng")["items"]:
                status = pod.get("status", {})
                if status.get("phase") in ("Succeeded", "Failed"):
                    continue
                ready = any(c["type"] == "Ready" and c["status"] == "True" for c in status.get("conditions", []))
                fresh = all((c.get("state", {}).get("running") or {}).get("startedAt", "") >= boot
                            for c in status.get("containerStatuses", []))
                if not (ready and fresh):
                    stale.append(pod["metadata"]["name"])
            if not stale:
                return
            time.sleep(3)
        pytest.fail(f"Sau {timeout:.0f} s quillo của snapshot chưa sẵn sàng lại: {stale}\n{k8s_diagnostics(m)}")

    def save(self, out: Path) -> None:
        """Bundle của lần chạy này vào `.fde-lab/capstone-m08/<seed>/run-<n>/` (tệp gốc và bản giải nén) cùng ticket;
        lần chạy trước của cùng seed được giữ."""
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
        self.say(f"M08: seed {self.seed}, ticket và bundle ở {dest.relative_to(ROOT)}/")


def collect_facts(scene: Scene) -> dict:
    """Thứ bundle phải chứa, đo ngay trước `make support-bundle` bằng kubeconfig của `fde`."""
    pods = scene.kjson("get pods")["items"]
    last_lines: dict[str, str] = {}
    for pod in pods:
        name = pod["metadata"]["name"]
        status = pod.get("status", {})
        for c in [*status.get("initContainerStatuses", []), *status.get("containerStatuses", [])]:
            started = c.get("state", {}).get("running") or c.get("state", {}).get("terminated") \
                or c.get("lastState", {}).get("terminated")
            if not started:
                continue
            raw = scene.sh(f"kubectl -n {NAMESPACE} logs {shlex.quote(name)} -c {shlex.quote(c['name'])} --tail=40",
                           60, "đọc log").stdout
            lines = [norm(line) for line in raw.splitlines() if norm(line) and not SECRETISH.search(line)]
            if lines:
                last_lines[f"{name}/{c['name']}"] = lines[-1][:200]
    warnings = scene.kjson("get events --field-selector type=Warning")["items"]
    quotas = scene.kjson("get resourcequota")["items"]
    version = json.loads(scene.must("kubectl version -o json", "kubectl version"))["serverVersion"]["gitVersion"]
    return {
        "pods": [p["metadata"]["name"] for p in pods],
        "workloads": [i["metadata"]["name"]
                      for i in scene.kjson("get deployments,statefulsets,jobs,cronjobs")["items"]],
        "warnings": sorted({norm(e.get("message", ""))[:60] for e in warnings if norm(e.get("message", ""))}),
        "logs": last_lines,
        "quotas": {q["metadata"]["name"]: q.get("status", {}).get("used", {}) for q in quotas},
        "limitranges": [i["metadata"]["name"] for i in scene.kjson("get limitrange")["items"]],
        "pvcs": [i["metadata"]["name"] for i in scene.kjson("get pvc")["items"]],
        "version": version,
        "state": namespace_state(scene),
    }


def namespace_state(scene: Scene) -> dict:
    items = scene.kjson(f"get {STATE_KINDS}")["items"]
    state = {f"{i['kind']}/{i['metadata']['name']}": str(i["metadata"].get("generation") or
                                                          i["metadata"]["resourceVersion"]) for i in items}
    for kind in ("pods", "jobs"):
        for item in scene.kjson(f"get {kind}")["items"]:
            owners = [o.get("name", "") for o in item["metadata"].get("ownerReferences", [])]
            cron = any(o == "quillo-connector" or o.startswith("quillo-connector-") for o in owners)
            debug = len(item.get("spec", {}).get("ephemeralContainers") or [])
            state[f"{kind}/{item['metadata']['name']}"] = "cron" if cron else f"{item['metadata']['uid']}:{debug}"
    return state


def readonly_problems(scene: Scene, stamp: str) -> list[str]:
    before, after = scene.facts["state"], namespace_state(scene)
    found = []
    for key in sorted(set(before) | set(after)):
        if before.get(key) == after.get(key) or "cron" in (before.get(key), after.get(key)):
            continue
        if key not in before:
            found.append(f"{key} được tạo trong lúc thu bundle")
        elif key not in after:
            found.append(f"{key} bị xoá trong lúc thu bundle")
        else:
            found.append(f"{key} bị sửa trong lúc thu bundle")
    prune = " ".join(f"-path {shlex.quote(p)} -prune -o" for p in CACHES)
    leftover = scene.sh(f"find /tmp /var/tmp /home/fde -xdev {prune} -newermt @{stamp} -print 2>/dev/null", 120,
                        "tìm tệp còn lại")
    roots = {"/tmp", "/var/tmp", "/home/fde"}
    found += [f"tệp/thư mục còn lại trên máy khách: {p}" for p in leftover.stdout.split("\n")
              if p and p not in roots][:10]
    return found


def read_bundle(path: Path) -> dict[str, str]:
    try:
        tar = tarfile.open(path, "r:gz")
    except (tarfile.TarError, OSError) as error:
        pytest.fail(f"OUT của make support-bundle không phải tar.gz: {error}")
    files: dict[str, str] = {}
    total = 0
    with tar:
        members = tar.getmembers()
        if len(members) > MAX_MEMBERS:
            pytest.fail(f"Bundle có {len(members)} mục, tối đa {MAX_MEMBERS}")
        for member in members:
            name = member.name
            if name.startswith("/") or ".." in Path(name).parts:
                pytest.fail(f"Bundle có đường dẫn tuyệt đối hoặc '..': {name}")
            if not (member.isfile() or member.isdir()):
                pytest.fail(f"Bundle chỉ được chứa tệp thường và thư mục, có {name} (symlink/thiết bị)")
            if member.isfile():
                total += member.size
                if total > MAX_BUNDLE_BYTES:
                    pytest.fail(f"Bundle giải nén lớn hơn {MAX_BUNDLE_BYTES // 1048576} MiB")
                files[name] = tar.extractfile(member).read().decode("utf-8", errors="replace")
    if not files:
        pytest.fail("Bundle rỗng")
    return files


def namespace_secret_values(scene: Scene) -> list[str]:
    values = []
    for item in scene.kjson("get secrets")["items"]:
        for key, raw in (item.get("data") or {}).items():
            if key in ("ca.crt", "namespace"):
                continue
            value = base64.b64decode(raw).decode("utf-8", errors="replace").strip()
            if len(value) >= 12:
                values.append(value)
    return values


@pytest.fixture(scope="module")
def scene(capstone, request):
    holder = Scene(capstone, request.config.pluginmanager.get_plugin("terminalreporter"))
    with holder.stack:
        yield holder
        for path in (holder.site.fileshare_dir.rglob("*") if holder.site and holder.site.fileshare_dir else []):
            path.chmod(0o755 if path.is_dir() else 0o644)
    holder.say("M08 thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def bundle_lines(files: dict[str, str]) -> list[str]:
    return [norm(line) for text in files.values() for line in text.splitlines() if line.strip()]


def test_m08_bundle_has_required_items(capstone, scene):
    need_files(capstone, "Makefile")
    env = scene.ready(Budget())
    lines = bundle_lines(env.files)
    blob = "\n".join(lines)
    facts = env.facts
    missing = []
    missing += [f"pod {p}" for p in facts["pods"] if p not in blob]
    missing += [f"workload {w}" for w in facts["workloads"] if w not in blob]
    missing += [f"event Warning '{m}'" for m in facts["warnings"] if m not in blob]
    missing += [f"log của {key} (dòng cuối: '{line[:80]}')" for key, line in facts["logs"].items() if line not in blob]
    for name, used in facts["quotas"].items():
        if name not in blob:
            missing.append(f"ResourceQuota {name}")
        missing += [f"ResourceQuota {name}: {res} đang dùng {value}" for res, value in used.items()
                    if not any(res in line and value in line.split() for line in lines)]
    missing += [f"LimitRange {n}" for n in facts["limitranges"] if n not in blob]
    missing += [f"PVC {n}" for n in facts["pvcs"] if n not in blob]
    if f"quillo-{VERSION}" not in blob:
        missing.append(f"release Helm {RELEASE} (chart quillo-{VERSION})")
    if facts["version"] not in blob:
        missing.append(f"phiên bản Kubernetes của cluster ({facts['version']})")
    if not any(line.endswith(" /") and "%" in line for line in lines):
        missing.append("dung lượng đĩa của filesystem / trên máy chạy kubectl (df)")
    report = [f"make support-bundle phải chỉ đọc trên máy khách: {p}" for p in env.problems]
    report += [f"thiếu {m}" for m in missing[:40]]
    assert not report, (f"Bundle (seed {env.seed}, lưu ở {env.saved}) chưa đạt {len(env.problems) + len(missing)} "
                        "mục:\n" + "\n".join(report))


def test_m08_support_bundle_no_planted_secret(capstone, scene):
    need_files(capstone, "Makefile")
    env = scene.ready(Budget())
    values = [*env.planted, *env.secret_values]
    leaks = set()
    for value in values:
        for form in forms(value):
            if form in env.make_output:
                leaks.add("output của make support-bundle")
            for name, text in env.files.items():
                if form in text or form in name:
                    leaks.add(name)
    assert not leaks, (f"Bundle mang secret (giá trị thật của Secret trong namespace, mật khẩu/token trong env, log, ConfigMap hay "
                       f"lịch sử shell; seed {env.seed}): {sorted(leaks)[:20]}")


def load_report(path: Path) -> dict:
    if not path.is_file():
        pytest.fail(f"Chưa có {path}")
    data = frontmatter(path)
    if data.get("cause") not in CAUSES:
        pytest.fail(f"{path.name}: cause phải là một trong {', '.join(CAUSES)}; có {data.get('cause')!r}")
    evidence = data.get("evidence")
    if not isinstance(evidence, list) or not MIN_EVIDENCE <= len(evidence) <= MAX_EVIDENCE \
            or not all(isinstance(e, str) for e in evidence):
        pytest.fail(f"{path.name}: evidence cần là danh sách {MIN_EVIDENCE}–{MAX_EVIDENCE} chuỗi")
    for item in evidence:
        if "\n" in item.strip() or len(norm(item)) < MIN_EVIDENCE_CHARS:
            pytest.fail(f"{path.name}: mỗi evidence là một dòng (hoặc một đoạn của một dòng) ≥ {MIN_EVIDENCE_CHARS} "
                        f"ký tự: {item!r}")
    commands = data.get("customer_commands")
    if commands is None:
        commands = []
    if not isinstance(commands, list) or not all(isinstance(c, str) for c in commands):
        pytest.fail(f"{path.name}: customer_commands cần là danh sách chuỗi")
    if len(commands) > MAX_COMMANDS:
        pytest.fail(f"{path.name}: khách chỉ gõ giúp tối đa {MAX_COMMANDS} lệnh, bạn nhờ {len(commands)}")
    for command in commands:
        reason = check_command(command)
        if reason:
            pytest.fail(f"{path.name}: khách từ chối lệnh {command!r}: {reason}")
    for key in ("fix", "prevention"):
        if not isinstance(data.get(key), str) or len(data[key].strip()) < MIN_TEXT:
            pytest.fail(f"{path.name}: {key} cần là chuỗi ≥ {MIN_TEXT} ký tự")
    return data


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


def test_m08_incident_report(capstone, scene):
    need_files(capstone, "Makefile")
    if use_solution():
        report = capstone / "reports" / "incident-m08-{}.md"
    else:
        report = capstone / REPORT
    env = scene.ready(Budget())
    if use_solution():
        report = Path(str(report).format(env.scenario.name))
    elif not env.seed_given:
        pytest.fail(f"Lần chạy điều tra (chưa đặt {SEED_ENV}): seed {env.seed}, ticket và bundle ở {env.saved}. "
                    f"Viết {REPORT} cho cảnh này rồi chấm: {SEED_ENV}={env.seed} uv run pytest tracks/fde/capstone "
                    "-k m08 -q")
    data = load_report(report)
    lines = bundle_lines(env.files)
    absent = [e for e in data["evidence"] if not any(norm(e) in line for line in lines)]
    assert not absent, (f"evidence phải nằm nguyên trong một dòng của bundle lần chấm này (seed {env.seed}, "
                        f"{env.saved}); không thấy: {absent}. Chỉ trích phần ổn định của dòng (bỏ thời điểm, tên pod "
                        "có hậu tố ngẫu nhiên, tuổi, IP)")
    explained = data["cause"] in env.scenario.accepted
    traced = any(p.search(e) for e in data["evidence"] for p in env.scenario.trace)
    if not (explained and traced):
        pytest.fail(f"Báo cáo chưa chứng minh được nguyên nhân của sự cố seed {env.seed}: cần `cause` giải thích được sự "
                    "cố (bảng nguyên nhân, loại cụ thể nhất theo cơ chế gốc) và ít nhất một evidence là dấu vết trực tiếp "
                    "do chính cơ chế đó sinh ra, không chỉ triệu chứng (Job Failed, mã thoát, tài liệu không có)")
