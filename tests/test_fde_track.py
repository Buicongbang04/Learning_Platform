"""Validator nội dung track FDE: track.json, README, module, bài tập, test không gọi docker/qemu trần."""

import ast
import base64
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / "tracks" / "fde"
MODULES_DIR = TRACK / "modules"

MODULE_IDS = [
    "00-introduction",
    "01-site-survey",
    "02-packaging-delivery",
    "03-airgapped-proxy",
    "04-restricted-hosts",
    "05-gpu-field",
    "06-k8s-at-customer",
    "07-customer-integration",
    "08-field-troubleshooting",
    "09-production-trust",
    "10-rapid-prototyping",
    "11-discovery-requirements",
    "12-scoping-sequencing",
    "13-business-roi",
    "14-communication-stakeholders",
    "15-dsa-core",
    "16-dsa-advanced",
    "17-system-design-core",
    "18-system-design-fde",
    "19-cloud-iac",
    "20-fde-interview",
]
CLOUD_LAB_IDS = ["c1-aws-byoc", "c2-gcp-azure", "c3-cloud-gpu-inference"]
CLOUD_LAB = "cloud-lab"
MILESTONE_AFTER = {f"m{i:02d}": MODULE_IDS[i] for i in range(15)} | {"m15": "18-system-design-fde", "m16": "20-fde-interview"}
PHASE1_MODULES = MODULE_IDS[:4]
PHASE1_MILESTONES = ["m00", "m01", "m02", "m03"]
PHASE2_MODULES = MODULE_IDS[4:11]
PHASE2_MILESTONES = ["m04", "m05", "m06", "m07", "m08", "m09", "m10"]
PHASE3_MODULES = MODULE_IDS[11:15]
PHASE3_MILESTONES = ["m11", "m12", "m13", "m14"]
PHASE4_MODULES = MODULE_IDS[15:21] + CLOUD_LAB_IDS
PHASE4_MILESTONES = ["m15", "m16"]
CAPSTONE_RUBRICS = TRACK / "capstone" / "tests" / "rubrics"
RUBRIC_NAME = re.compile(r"^(m\d{2})(?:-[a-z0-9-]+)?\.yaml$")
NO_BASIC_MINIMUM = {"00-introduction"}
LARGE_MODULES = {"15-dsa-core", "16-dsa-advanced"}
MAX_EXERCISES = 9
MAX_EXERCISES_LARGE = 30

LEVELS = ("basic", "intermediate", "advanced")
EXERCISE_HEADINGS = ["Mục tiêu", "Đề bài", "Tiêu chí đạt", "Gợi ý"]
MILESTONE_HEADINGS = ["Mục tiêu", "Việc cần làm", "Kết quả nộp", "Tiêu chí đạt"]
INSTALL_HEADING = "0. Cài đặt"
REFERENCES = re.compile(r"^\d+\.\s+Tài liệu tham khảo$")
SLUG = re.compile(r"^\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$")
FENCE = re.compile(r"^(```|~~~)")
H2 = re.compile(r"^## (?!#)(.+)$")
FRONTMATTER = re.compile(r"^---\n([\s\S]*?)\n---\n?")
PIPE_SUDO_SH = re.compile(r"\|\s*sudo\b(?:\s+-\S+)*\s+(?:ba|z|da)?sh\b")
IGNORED_PARTS = {"__pycache__", ".pytest_cache"}


def h2_titles(text: str) -> list[str]:
    titles = []
    in_fence = False
    for line in text.replace("\r\n", "\n").split("\n"):
        if FENCE.match(line.strip()):
            in_fence = not in_fence
            continue
        match = None if in_fence else H2.match(line)
        if match:
            titles.append(match.group(1).strip())
    return titles


def mermaid_blocks(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip() == "```mermaid")


def split_frontmatter(text: str) -> tuple[dict | None, str]:
    text = text.replace("\r\n", "\n")
    match = FRONTMATTER.match(text)
    if not match:
        return None, text
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None, text[match.end():]
    return (data if isinstance(data, dict) else None), text[match.end():]


def visible_files(folder: Path) -> list[Path]:
    return sorted(
        p.relative_to(folder)
        for p in folder.rglob("*")
        if p.is_file() and not IGNORED_PARTS & set(p.parts) and p.suffix != ".pyc"
    )


def check_module_readme(path: Path) -> list[str]:
    if not path.is_file():
        return [f"{path}: thiếu README.md"]
    text = path.read_text(encoding="utf-8")
    errors = []
    if not text.startswith("# "):
        errors.append(f"{path}: dòng đầu phải là '# Tên module'")
    titles = h2_titles(text)
    if INSTALL_HEADING in titles[1:]:
        errors.append(f"{path}: '## {INSTALL_HEADING}' phải là phần đầu tiên")
    sections = [t for t in titles if t != INSTALL_HEADING]
    if not 5 <= len(sections) <= 8:
        errors.append(f"{path}: có {len(sections)} phần '## ' (không tính Cài đặt), cần 5–8")
    if mermaid_blocks(text) < 2:
        errors.append(f"{path}: cần ít nhất 2 khối mermaid, có {mermaid_blocks(text)}")
    if not sections or not REFERENCES.match(sections[-1]):
        errors.append(f"{path}: phần cuối phải là '## N. Tài liệu tham khảo'")
    return errors


def check_interview(path: Path) -> list[str]:
    if not path.is_file():
        return [f"{path}: thiếu interview.md"]
    text = path.read_text(encoding="utf-8")
    errors = []
    if not text.startswith("# "):
        errors.append(f"{path}: dòng đầu phải là '# Câu hỏi phỏng vấn: ...'")
    count = len(h2_titles(text))
    if count < 12:
        errors.append(f"{path}: có {count} câu hỏi, cần ít nhất 12")
    return errors


def check_exercise(ex_dir: Path) -> list[str]:
    level = ex_dir.parent.name
    readme = ex_dir / "README.md"
    if not SLUG.match(ex_dir.name):
        return [f"{ex_dir}: tên thư mục bài phải dạng NN-slug"]
    if not readme.is_file():
        return [f"{ex_dir}: thiếu README.md"]
    data, body = split_frontmatter(readme.read_text(encoding="utf-8"))
    if data is None:
        return [f"{readme}: thiếu frontmatter YAML hợp lệ"]
    errors = []
    for key in ("title", "level", "files", "run"):
        if key not in data:
            errors.append(f"{readme}: frontmatter thiếu '{key}'")
    if "level" in data and data["level"] != level:
        errors.append(f"{readme}: level '{data['level']}' không khớp thư mục '{level}'")
    if "run" in data and not isinstance(data["run"], list):
        errors.append(f"{readme}: 'run' phải là danh sách")
    files = data.get("files")
    if "files" in data and not isinstance(files, list):
        errors.append(f"{readme}: 'files' phải là danh sách")
        files = []
    for item in files or []:
        rel = item if isinstance(item, str) else item.get("path") if isinstance(item, dict) else None
        if not rel:
            errors.append(f"{readme}: mục files thiếu 'path'")
        elif not (ex_dir / rel).exists():
            errors.append(f"{readme}: files có '{rel}' nhưng tệp không tồn tại")
    titles = h2_titles(body)
    if titles != EXERCISE_HEADINGS:
        errors.append(f"{readme}: heading '## ' phải đúng {EXERCISE_HEADINGS}, đang là {titles}")
    solution = ex_dir.parents[2] / "solutions" / level / ex_dir.name
    if not (solution / "SOLUTION.md").is_file():
        errors.append(f"{solution}: thiếu SOLUTION.md")
    if level in ("basic", "intermediate") and (ex_dir / "starter").is_dir():
        for rel in visible_files(ex_dir / "starter"):
            if not (solution / rel).is_file():
                errors.append(f"{solution}: thiếu lời giải trùng tên starter/{rel.as_posix()}")
    if (ex_dir / "quiz.yaml").is_file() and not (solution / "quiz-answers.yaml").is_file():
        errors.append(f"{solution}: có quiz.yaml nhưng thiếu quiz-answers.yaml")
    errors += check_document_exercise(ex_dir, solution, body)
    return errors


def flat(text: str) -> str:
    return " ".join(text.split())


def check_rubric(rubric_path: Path, doc_text: str, doc_name: str) -> list[str]:
    import fdesoft

    raw = yaml.safe_load(rubric_path.read_text(encoding="utf-8")) if rubric_path.is_file() else None
    items = raw.get("items") if isinstance(raw, dict) else None
    if isinstance(items, list) and len(items) > fdesoft.MAX_RUBRIC_ITEMS:
        return [f"{rubric_path}: rubric có {len(items)} mục, tối đa {fdesoft.MAX_RUBRIC_ITEMS} (judge chạy trên CPU)"]
    try:
        rubric = fdesoft.Rubric.load(rubric_path)
    except pytest.fail.Exception as error:
        return [f"{rubric_path}: rubric không hợp lệ: {error}"]
    published = flat(doc_text)
    return [f"{doc_name}: thiếu nguyên văn tiêu chí `{item.id}` của {rubric_path.name} (rubric phải công khai)"
            for item in rubric.items if flat(item.criterion) not in published]


def check_document_exercise(ex_dir: Path, solution: Path, readme_body: str) -> list[str]:
    rubric = ex_dir / "rubric.yaml"
    if not rubric.is_file():
        return []
    errors = check_rubric(rubric, readme_body, str(ex_dir / "README.md"))
    if ex_dir.parent.name in ("basic", "intermediate"):
        samples = [f for f in solution.rglob("*.md") if f.name != "SOLUTION.md"] if solution.is_dir() else []
        if not samples:
            errors.append(f"{solution}: bài có rubric.yaml cần bài mẫu .md (ngoài SOLUTION.md) để chạy judge với SOLUTION=1")
    return errors


def check_capstone_rubrics(rubric_dir: Path, docs: dict[str, Path]) -> list[str]:
    if not rubric_dir.is_dir():
        return []
    errors = []
    for path in sorted(rubric_dir.glob("*.yaml")):
        match = RUBRIC_NAME.match(path.name)
        if not match or match.group(1) not in docs:
            errors.append(f"{path}: tên rubric phải là mNN.yaml hoặc mNN-<phần>.yaml của một milestone có thật")
            continue
        doc = docs[match.group(1)]
        if not doc.is_file():
            errors.append(f"{path}: milestone {match.group(1)} chưa có đề {doc.name}")
            continue
        errors += check_rubric(path, doc.read_text(encoding="utf-8"), str(doc))
    return errors


def exercise_dirs(module_dir: Path) -> list[Path]:
    root = module_dir / "exercises"
    if not root.is_dir():
        return []
    return sorted(d for level in root.iterdir() if level.is_dir() for d in level.iterdir() if d.is_dir())


def check_exercise_layout(module_dir: Path) -> list[str]:
    root = module_dir / "exercises"
    if not root.is_dir():
        return [f"{module_dir}: thiếu exercises/"]
    errors = [f"{p}: mức không hợp lệ, chỉ có {LEVELS}" for p in sorted(root.iterdir()) if p.name not in LEVELS]
    counts = {level: len([d for d in (root / level).iterdir() if d.is_dir()]) if (root / level).is_dir() else 0 for level in LEVELS}
    total = sum(counts.values())
    most = MAX_EXERCISES_LARGE if module_dir.name in LARGE_MODULES else MAX_EXERCISES
    if not 4 <= total <= most:
        errors.append(f"{module_dir}: có {total} bài, cần 4–{most}")
    if counts["basic"] < 3 and module_dir.name not in NO_BASIC_MINIMUM:
        errors.append(f"{module_dir}: có {counts['basic']} bài basic, cần ít nhất 3")
    if counts["advanced"] < 2:
        errors.append(f"{module_dir}: có {counts['advanced']} bài advanced, cần ít nhất 2")
    return errors


DIRECT_DOCKER = re.compile(
    r"""\b_docker\s*\(|[\[(]\s*["']docker["']\s*,|\b(?:subprocess\.\w+|os\.system|os\.popen|Popen)\s*\(\s*f?["']docker\s"""
)
DIRECT_QEMU = re.compile(r"""["']qemu-system""")


def check_tools_via_helpers(path: Path) -> list[str]:
    """Test của bài tập, capstone, sản phẩm chỉ dùng Docker qua testkit.DockerLab/fdekit và QEMU qua fdekit."""
    errors = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if DIRECT_DOCKER.search(line):
            errors.append(f"{path}:{n}: gọi docker trực tiếp; dùng testkit.DockerLab hoặc fdekit")
        if DIRECT_QEMU.search(line):
            errors.append(f"{path}:{n}: gọi qemu-system trực tiếp; dùng fdekit.vm hoặc fdekit.customer_site")
    return errors


def check_no_pipe_sudo(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8").replace("\\\n", " ")
    return [
        f"{path}:{n}: không hướng dẫn cài bằng '... | sudo bash'"
        for n, line in enumerate(text.splitlines(), 1)
        if PIPE_SUDO_SH.search(line)
    ]


def check_milestone_doc(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors = []
    if not text.startswith("# "):
        errors.append(f"{path}: dòng đầu phải là '# Tiêu đề'")
    titles = h2_titles(text)
    missing = [h for h in MILESTONE_HEADINGS if h not in titles]
    if missing:
        errors.append(f"{path}: thiếu phần {missing}")
    return errors


DSA_PERF_KEYS = ("func", "n", "units", "complexity")
MACHINE_UNITS = "đơn vị máy"


def number_forms(n: int) -> set[str]:
    return {str(n), f"{n:,}".replace(",", "."), f"{n:_}"}


def units_text(units: float) -> str:
    return f"{units:g}".replace(".", ",") + f" {MACHINE_UNITS}"


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def defined_functions(path: Path) -> set[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return set()
    return {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def direct_learner_calls(path: Path) -> list[str]:
    """Lời gọi thẳng hàm người học trong tiến trình pytest: `mod.f(...)`, `ex.module(...).f(...)`, `f = mod.f; f(...)`."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as error:
        return [f"{path}: không đọc được cú pháp ({error.msg})"]

    def loads_module(node, loaders) -> bool:
        if not isinstance(node, ast.Call):
            return False
        func = node.func
        return (isinstance(func, ast.Attribute) and func.attr == "module") or (isinstance(func, ast.Name) and func.id in loaders)

    loaders: set[str] = set()
    for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
        if any(isinstance(r, ast.Return) and loads_module(r.value, set()) for r in ast.walk(fn)):
            loaders.add(fn.name)
    modules = {t.id for a in ast.walk(tree) if isinstance(a, ast.Assign) and loads_module(a.value, loaders)
               for t in a.targets if isinstance(t, ast.Name)}

    def is_module(node) -> bool:
        return loads_module(node, loaders) or (isinstance(node, ast.Name) and node.id in modules)

    def is_learner_attr(node) -> bool:
        if isinstance(node, ast.Attribute):
            return is_module(node.value)
        return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr" \
            and bool(node.args) and is_module(node.args[0])

    learner = {t.id for a in ast.walk(tree) if isinstance(a, ast.Assign) and is_learner_attr(a.value)
               for t in a.targets if isinstance(t, ast.Name)}
    errors = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if is_learner_attr(node.func) or (isinstance(node.func, ast.Name) and node.func.id in learner):
            errors.append(f"{path}:{node.lineno}: gọi thẳng mã người học trong tiến trình pytest; "
                          "dùng fdedsa.call, check_perf hoặc run_limited")
    return errors


def check_dsa_exercise(ex_dir: Path) -> list[str]:
    """Bài DSA (module trong LARGE_MODULES): có test thì có `complexity` + `perf`, test hiệu năng, naive.py, README nêu số."""
    readme = ex_dir / "README.md"
    if not readme.is_file():
        return []
    data, body = split_frontmatter(readme.read_text(encoding="utf-8"))
    if data is None:
        return []
    body = flat(body)
    tests = sorted((ex_dir / "tests").rglob("*.py")) if (ex_dir / "tests").is_dir() else []
    tests = [t for t in tests if not IGNORED_PARTS & set(t.parts)]
    errors = [e for t in tests for e in direct_learner_calls(t)]
    if "complexity" not in data:
        if tests or "perf" in data:
            errors.append(f"{readme}: bài DSA có test cần 'complexity' và 'perf' trong frontmatter")
        return errors
    complexity = data["complexity"]
    if not isinstance(complexity, str) or not complexity.strip():
        errors.append(f"{readme}: 'complexity' phải là chuỗi, vd. \"O(n log n)\"")
    elif complexity not in body:
        errors.append(f"{readme}: README phải nêu độ phức tạp '{complexity}'")
    perf = data.get("perf")
    if not isinstance(perf, list) or not perf:
        return errors + [f"{readme}: 'perf' phải là danh sách {{func, n, units, complexity}}"]
    naive = ex_dir.parents[2] / "solutions" / ex_dir.parent.name / ex_dir.name / "naive.py"
    if not naive.is_file():
        errors.append(f"{naive}: thiếu lời giải ngây thơ cho test_perf_naive_rejected")
    naive_funcs = defined_functions(naive) if naive.is_file() else set()
    for entry in perf:
        if not isinstance(entry, dict) or any(k not in entry for k in DSA_PERF_KEYS):
            errors.append(f"{readme}: mục perf {entry!r} cần đủ {DSA_PERF_KEYS}")
            continue
        func, n, units = entry["func"], entry["n"], entry["units"]
        if not isinstance(n, int) or not is_number(n) or not is_number(units):
            errors.append(f"{readme}: perf {func}: n phải là số nguyên > 0, units là số > 0")
            continue
        if naive.is_file() and func not in naive_funcs:
            errors.append(f"{naive}: thiếu hàm {func}")
        if str(entry["complexity"]) not in body:
            errors.append(f"{readme}: README phải nêu độ phức tạp '{entry['complexity']}' của {func}")
        if not number_forms(n) & {s.strip("._") for s in re.findall(r"[\d._]+", body)}:
            errors.append(f"{readme}: README phải nêu n = {n} của {func}")
        if units_text(units) not in body:
            errors.append(f"{readme}: README phải nêu giới hạn '{units_text(units)}' của {func}")
    joined = "\n".join(t.read_text(encoding="utf-8") for t in tests)
    for needle in ("fdedsa.check_perf", "fdedsa.expect_rejected"):
        if needle not in joined:
            errors.append(f"{ex_dir}: test cần {needle}")
    return errors


LIVE_ARG = re.compile(r"^(?:apply|ssm|gcloud|az|aws)$")
LIVE_COMMAND = re.compile(r"(?:^|[\s;&|(])(?:gcloud|az|aws)\s+[a-z]")
LIVE_SDK = {("boto3", "client"), ("boto3", "resource"), ("boto3", "Session"), ("boto3.session", "Session")}
DEFAULT_CREDENTIALS = re.compile(
    r"""~/\.aws|^\.aws$|\.aws/(?:credentials|config)|AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY|AWS_SESSION_TOKEN"""
    r"""|GOOGLE_APPLICATION_CREDENTIALS"""
)
QUIET_CALLS = {"skip", "fail", "xfail", "importorskip"}


def dotted(node) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{dotted(node.value)}.{node.attr}"
    return ""


def quiet_strings(tree: ast.AST) -> set[int]:
    """id() của hằng chuỗi trong docstring và trong thông điệp pytest.skip/fail/xfail: không phải lời gọi cloud."""
    quiet = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                quiet.add(id(first.value))
        if isinstance(node, ast.Call) and dotted(node.func).split(".")[-1] in QUIET_CALLS:
            quiet |= {id(sub) for arg in [*node.args, *node.keywords] for sub in ast.walk(arg)}
    return quiet


def own_nodes(scope: ast.AST):
    """Nút thuộc đúng `scope` (module hay hàm), không đi vào hàm hay lớp lồng bên trong."""
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(node))


SCOPES = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def import_aliases(tree: ast.AST) -> dict[str, str]:
    """Tên cục bộ → tên đầy đủ: `import boto3 as b` cho b → boto3, `from fdecloud import require_cloud` cho
    require_cloud → fdecloud.require_cloud."""
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                aliases[item.asname or item.name.split(".")[0]] = item.name if item.asname else item.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module:
            for item in node.names:
                aliases[item.asname or item.name] = f"{node.module}.{item.name}"
    return aliases


def resolved(node, aliases: dict[str, str]) -> str:
    name = dotted(node)
    head, _, rest = name.partition(".")
    full = aliases.get(head, head)
    return f"{full}.{rest}" if rest else full


def live_call(node, quiet: set[int], aliases: dict[str, str]) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in quiet:
        return bool(LIVE_ARG.match(node.value) or LIVE_COMMAND.search(node.value))
    if isinstance(node, ast.Call):
        name = resolved(node.func, aliases)
        return name.endswith(".apply") or tuple(name.rsplit(".", 1)) in LIVE_SDK
    return False


def gated(scope: ast.AST, aliases: dict[str, str]) -> bool:
    if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        if any(arg.arg == "cloud" for arg in [*scope.args.args, *scope.args.kwonlyargs]):
            return True
    return any(isinstance(node, ast.Call) and resolved(node.func, aliases) == "fdecloud.require_cloud"
               for node in own_nodes(scope))


def cloud_test_problems(path: Path) -> list[str]:
    """Mỗi phạm vi (module, hàm, lambda, lớp) gọi cloud phải tự gọi `fdecloud.require_cloud(` (tên import lại cũng
    được), nhận tham số `cloud` (CloudEnv do hàm đã qua cổng truyền vào), hoặc nằm trong một phạm vi đã qua cổng; không
    chuỗi nào nhắc credential mặc định. Bỏ qua docstring và thông điệp skip/fail."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as error:
        return [f"{path}: không đọc được cú pháp ({error.msg})"]
    quiet = quiet_strings(tree)
    aliases = import_aliases(tree)
    parent = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}

    def inherited(scope) -> bool:
        node = parent.get(scope)
        while node is not None:
            if isinstance(node, SCOPES) and not isinstance(node, ast.Module) and gated(node, aliases):
                return True
            node = parent.get(node)
        return False

    errors = []
    for scope in (n for n in ast.walk(tree) if isinstance(n, SCOPES)):
        calls = [node for node in own_nodes(scope) if live_call(node, quiet, aliases)]
        if calls and not gated(scope, aliases) and not inherited(scope):
            where = getattr(scope, "name", "lambda" if isinstance(scope, ast.Lambda) else "module")
            errors.append(f"{path}:{calls[0].lineno}: {where} gọi cloud (apply/ssm/gcloud/az/aws/boto3) mà không qua "
                          "fdecloud.require_cloud( hay tham số cloud")
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in quiet \
                and DEFAULT_CREDENTIALS.search(node.value):
            errors.append(f"{path}:{node.lineno}: không đọc credential mặc định; dùng CloudEnv.env của require_cloud")
    return errors


def check_cloud_lab(module_dir: Path) -> list[str]:
    """Cloud lab: README có phần chi phí và dọn dẹp, test live có cổng `require_cloud`, không đọc credential mặc định."""
    errors = []
    readme = module_dir / "README.md"
    titles = h2_titles(readme.read_text(encoding="utf-8")) if readme.is_file() else []
    for word in ("Chi phí", "Dọn dẹp"):
        if not any(word in t for t in titles):
            errors.append(f"{readme}: cần một phần '## ' có '{word}'")
    for ex in exercise_dirs(module_dir):
        tests = [t for t in sorted(ex.rglob("*.py")) if "tests" in t.relative_to(ex).parts and not IGNORED_PARTS & set(t.parts)]
        errors += [e for test in tests for e in cloud_test_problems(test)]
        document = not (ex / "tests").is_dir() or (ex / "rubric.yaml").is_file()
        if not document and not any(ex.rglob("COST.md")):
            errors.append(f"{ex}: bài có test cần COST.md (hoặc là bài tài liệu)")
    return errors


def check_track_json(data: dict) -> list[str]:
    errors = []
    expected = {
        "id": "fde",
        "name": "Forward Deployed Engineer",
        "icon": "plane-takeoff",
        "status": "active",
        "order": 8,
        "source": "https://roadmap.sh/forward-deployed-engineer",
    }
    for key, value in expected.items():
        if data.get(key) != value:
            errors.append(f"track.json: '{key}' phải là {value!r}, đang là {data.get(key)!r}")
    if not data.get("description"):
        errors.append("track.json: thiếu description")
    modules = data.get("modules") or []
    ids = [m.get("id") for m in modules]
    if ids != MODULE_IDS + CLOUD_LAB_IDS:
        errors.append(f"track.json: module ids phải đúng thứ tự {MODULE_IDS + CLOUD_LAB_IDS}, đang là {ids}")
    for module in modules:
        mid = str(module.get("id"))
        if not module.get("title") or not module.get("summary") or not module.get("topics"):
            errors.append(f"track.json: module {mid} thiếu title, summary hoặc topics")
        section = module.get("section")
        if section not in (None, CLOUD_LAB):
            errors.append(f"track.json: module {mid} có section {section!r}, chỉ được bỏ trống hoặc {CLOUD_LAB!r}")
        if (section == CLOUD_LAB) != mid.startswith("c"):
            errors.append(f"track.json: module {mid}: id bắt đầu bằng 'c' khi và chỉ khi section là {CLOUD_LAB!r}")
    cloud = {str(m.get("id")) for m in modules if m.get("section") == CLOUD_LAB}
    capstone = data.get("capstone") or {}
    if capstone.get("readme") != "capstone/README.md" or not capstone.get("title"):
        errors.append("track.json: capstone cần title và readme 'capstone/README.md'")
    milestones = capstone.get("milestones") or []
    if [m.get("id") for m in milestones] != list(MILESTONE_AFTER):
        errors.append(f"track.json: milestones phải là {list(MILESTONE_AFTER)}")
    for m in milestones:
        mid = m.get("id")
        if m.get("after") in cloud:
            errors.append(f"track.json: {mid} không được gắn vào module Cloud lab {m.get('after')}")
        if mid in MILESTONE_AFTER and m.get("after") != MILESTONE_AFTER[mid]:
            errors.append(f"track.json: {mid} phải after {MILESTONE_AFTER[mid]}, đang là {m.get('after')}")
        if not m.get("title") or not re.fullmatch(rf"capstone/milestones/{mid}-[a-z0-9-]+\.md", str(m.get("doc"))):
            errors.append(f"track.json: {mid} cần title và doc 'capstone/milestones/{mid}-<slug>.md'")
    return errors


def load_track() -> dict:
    return json.loads((TRACK / "track.json").read_text(encoding="utf-8"))


def modules_on_disk() -> list[Path]:
    if not MODULES_DIR.is_dir():
        return []
    return sorted(d for d in MODULES_DIR.iterdir() if d.is_dir())


CAPSTONE_PROJECT = TRACK / "capstone" / "solutions" / "project"


def track_test_files() -> list[Path]:
    """Test của bài tập, capstone, sản phẩm; trừ repo capstone tham chiếu (repo đứng riêng, có test riêng của nó)."""
    return sorted(
        p
        for p in TRACK.rglob("*.py")
        if "tests" in p.relative_to(TRACK).parts and not IGNORED_PARTS & set(p.parts) and not p.is_relative_to(CAPSTONE_PROJECT)
    )


def assert_clean(errors: list[str]) -> None:
    assert not errors, "\n".join(errors)


def test_track_json_declaration():
    assert_clean(check_track_json(load_track()))


def test_track_readme():
    text = (TRACK / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# ")
    assert mermaid_blocks(text) >= 2
    for module_id in MODULE_IDS + CLOUD_LAB_IDS:
        assert module_id in text, module_id
    for needle in ("Cloud lab", "/dev/kvm", "fdekit prepare", "FDE_CAPSTONE_DIR"):
        assert needle in text, needle


def test_capstone_readme():
    text = (TRACK / "capstone" / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# ")
    assert mermaid_blocks(text) >= 1
    for needle in ("uv run pytest tracks/fde/capstone", "SOLUTION=1", "FDE_CAPSTONE_DIR", "CUAD", "CC BY 4.0"):
        assert needle in text, needle
    for milestone in MILESTONE_AFTER:
        assert milestone.upper() in text, milestone


def test_module_dirs_are_declared():
    declared = set(MODULE_IDS + CLOUD_LAB_IDS)
    assert_clean([f"{d}: không có trong track.json" for d in modules_on_disk() if d.name not in declared])


def test_module_readmes():
    assert_clean([e for d in modules_on_disk() for e in check_module_readme(d / "README.md")])


def test_module_interviews():
    assert_clean([e for d in modules_on_disk() for e in check_interview(d / "interview.md")])


def test_module_exercise_layout():
    assert_clean([e for d in modules_on_disk() for e in check_exercise_layout(d)])


def test_exercises():
    assert_clean([e for d in modules_on_disk() for ex in exercise_dirs(d) for e in check_exercise(ex)])


def test_docker_and_qemu_only_through_helpers():
    assert_clean([e for p in track_test_files() for e in check_tools_via_helpers(p)])


def test_no_pipe_sudo_in_markdown():
    assert_clean([e for p in TRACK.rglob("*.md") for e in check_no_pipe_sudo(p)])


def test_milestone_docs_on_disk():
    docs = [TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]]
    assert_clean([e for p in docs if p.is_file() for e in check_milestone_doc(p)])


def test_phase1_present():
    missing = [m for m in PHASE1_MODULES if not (MODULES_DIR / m).is_dir()]
    docs = {m["id"]: TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]}
    missing += [docs[m].relative_to(ROOT).as_posix() for m in PHASE1_MILESTONES if not docs[m].is_file()]
    assert not missing, f"Phase 1 còn thiếu: {missing}"


def test_phase2_present():
    missing = [m for m in PHASE2_MODULES if not (MODULES_DIR / m).is_dir()]
    docs = {m["id"]: TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]}
    missing += [docs[m].relative_to(ROOT).as_posix() for m in PHASE2_MILESTONES if not docs[m].is_file()]
    assert not missing, f"Phase 2 còn thiếu: {missing}"


def test_phase3_present():
    missing = [m for m in PHASE3_MODULES if not (MODULES_DIR / m).is_dir()]
    docs = {m["id"]: TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]}
    missing += [docs[m].relative_to(ROOT).as_posix() for m in PHASE3_MILESTONES if not docs[m].is_file()]
    assert not missing, f"Phase 3 còn thiếu: {missing}"


def test_phase4_present():
    missing = [m for m in PHASE4_MODULES if not (MODULES_DIR / m).is_dir()]
    docs = {m["id"]: TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]}
    missing += [docs[m].relative_to(ROOT).as_posix() for m in PHASE4_MILESTONES if not docs[m].is_file()]
    assert not missing, f"Phase 4 còn thiếu: {missing}"


def test_dsa_exercises():
    assert_clean([e for d in modules_on_disk() if d.name in LARGE_MODULES for ex in exercise_dirs(d) for e in check_dsa_exercise(ex)])


def test_cloud_lab_live_tests_gated():
    assert_clean([e for d in modules_on_disk() if d.name in CLOUD_LAB_IDS for e in check_cloud_lab(d)])


def test_capstone_rubrics_published():
    docs = {m["id"]: TRACK / m["doc"] for m in load_track()["capstone"]["milestones"]}
    assert_clean(check_capstone_rubrics(CAPSTONE_RUBRICS, docs))


RUBRIC_OK = (
    "items:\n  - id: scope\n    criterion: Nêu rõ phạm vi pilot và điều không làm.\n    weight: 1\n"
    "  - id: risk\n    criterion: Mỗi rủi ro có người chịu trách nhiệm.\n    weight: 1\npass_score: 1\n"
)


def doc_exercise(tmp_path: Path, readme_body: str, sample: bool = True) -> tuple[Path, Path]:
    ex = tmp_path / "modules" / "11-x" / "exercises" / "basic" / "01-doc"
    sol = tmp_path / "modules" / "11-x" / "solutions" / "basic" / "01-doc"
    write(ex / "rubric.yaml", RUBRIC_OK)
    write(sol / "SOLUTION.md", "# Lời giải\n")
    if sample:
        write(sol / "doc.md", "---\nx: 1\n---\n")
    return ex, sol


def test_document_exercise_ok(tmp_path):
    body = "Tiêu chí:\n- Nêu rõ phạm vi pilot và\n  điều không làm.\n- Mỗi rủi ro có người chịu trách nhiệm.\n"
    ex, sol = doc_exercise(tmp_path, body)
    assert check_document_exercise(ex, sol, body) == []


def test_document_exercise_unpublished_criterion(tmp_path):
    body = "- Nêu rõ phạm vi pilot và điều không làm.\n"
    ex, sol = doc_exercise(tmp_path, body)
    assert any("`risk`" in e for e in check_document_exercise(ex, sol, body))


def test_document_exercise_needs_sample(tmp_path):
    body = "Nêu rõ phạm vi pilot và điều không làm. Mỗi rủi ro có người chịu trách nhiệm."
    ex, sol = doc_exercise(tmp_path, body, sample=False)
    assert any("bài mẫu" in e for e in check_document_exercise(ex, sol, body))


def test_document_exercise_bad_rubric(tmp_path):
    ex, sol = doc_exercise(tmp_path, "x")
    write(ex / "rubric.yaml", "items: []\npass_score: 1\n")
    assert any("rubric không hợp lệ" in e for e in check_document_exercise(ex, sol, "x"))


def test_document_exercise_rubric_item_limit(tmp_path):
    ex, sol = doc_exercise(tmp_path, "x")
    items = "".join(f"  - id: m{i}\n    criterion: Tiêu chí {i}.\n    weight: 1\n" for i in range(7))
    write(ex / "rubric.yaml", "items:\n" + items + "pass_score: 4\n")
    assert any("tối đa 6" in e for e in check_document_exercise(ex, sol, "x"))


def test_capstone_rubric_names_and_publication(tmp_path):
    doc = write(tmp_path / "m11-discovery.md", "Nêu rõ phạm vi pilot và điều không làm.")
    write(tmp_path / "rubrics" / "m11.yaml", RUBRIC_OK)
    write(tmp_path / "rubrics" / "notes.yaml", RUBRIC_OK)
    errors = check_capstone_rubrics(tmp_path / "rubrics", {"m11": doc})
    assert any("`risk`" in e for e in errors) and any("notes.yaml" in e for e in errors)


README_OK = (
    "# Module\n\nMở đầu.\n\n## 0. Cài đặt\n\nx\n\n"
    + "".join(f"## {i}. Phần {i}\n\nNội dung.\n\n" for i in range(1, 5))
    + "```mermaid\nflowchart LR\n  a --> b\n```\n\n```mermaid\nflowchart LR\n  b --> c\n```\n\n"
    + "## 5. Tài liệu tham khảo\n\n- link\n"
)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_h2_titles_ignores_fenced_code():
    text = "# T\n## A\n```bash\n## not a heading\n```\n~~~\n## nor this\n~~~\n## B\n### sub\n"
    assert h2_titles(text) == ["A", "B"]


def test_module_readme_valid(tmp_path):
    assert check_module_readme(write(tmp_path / "README.md", README_OK)) == []


def test_module_readme_missing(tmp_path):
    assert check_module_readme(tmp_path / "README.md")


def test_module_readme_first_line(tmp_path):
    errors = check_module_readme(write(tmp_path / "README.md", "Mở đầu\n" + README_OK))
    assert any("dòng đầu" in e for e in errors)


def test_module_readme_too_few_sections(tmp_path):
    text = README_OK.replace("## 4. Phần 4\n", "Phần 4\n")
    errors = check_module_readme(write(tmp_path / "README.md", text))
    assert any("có 4 phần" in e for e in errors)


def test_module_readme_install_not_counted(tmp_path):
    text = README_OK.replace("## 5. Tài liệu", "## 5. Thêm\n\n## 6. Thêm\n\n## 7. Thêm\n\n## 8. Tài liệu")
    assert check_module_readme(write(tmp_path / "README.md", text)) == []
    text = text.replace("## 0. Cài đặt", "## 0. Cài đặt khác")
    assert any("có 9 phần" in e for e in check_module_readme(write(tmp_path / "README.md", text)))


def test_module_readme_install_must_be_first(tmp_path):
    text = README_OK.replace("## 0. Cài đặt\n\nx\n\n", "").replace("## 5. Tài liệu", "## 0. Cài đặt\n\n## 5. Tài liệu")
    errors = check_module_readme(write(tmp_path / "README.md", text))
    assert any("phần đầu tiên" in e for e in errors)


def test_module_readme_needs_two_mermaid(tmp_path):
    text = README_OK.replace("```mermaid\nflowchart LR\n  b --> c\n```", "```text\nb\n```")
    errors = check_module_readme(write(tmp_path / "README.md", text))
    assert any("mermaid" in e for e in errors)


def test_module_readme_last_section_references(tmp_path):
    text = README_OK + "\n## 6. Phụ lục\n"
    errors = check_module_readme(write(tmp_path / "README.md", text))
    assert any("Tài liệu tham khảo" in e for e in errors)


def test_interview_counts_questions(tmp_path):
    good = "# Câu hỏi phỏng vấn: X\n\n" + "".join(f"## Câu {i}?\n\nĐáp.\n\n" for i in range(12))
    assert check_interview(write(tmp_path / "interview.md", good)) == []
    bad = good.replace("## Câu 11?", "Câu 11?")
    assert any("11 câu" in e for e in check_interview(write(tmp_path / "interview.md", bad)))
    assert check_interview(tmp_path / "missing.md")


EXERCISE_BODY = "\n## Mục tiêu\n\nx\n\n## Đề bài\n\nx\n\n## Tiêu chí đạt\n\n- x\n\n## Gợi ý\n\n### Gợi ý 1\n\nx\n"


def make_exercise(module: Path, level: str = "basic", slug: str = "01-demo", front: str | None = None, body: str = EXERCISE_BODY) -> Path:
    ex = module / "exercises" / level / slug
    sol = module / "solutions" / level / slug
    if front is None:
        front = f"title: Demo\nlevel: {level}\nservices: []\nfiles:\n  - path: starter/survey.sh\n    note: 2 TODO\n  - path: tests/test_survey.py\n    note: Không sửa\nrun:\n  - uv run pytest x -q\n"
    write(ex / "README.md", f"---\n{front}---\n{body}")
    write(ex / "starter" / "survey.sh", "#!/bin/sh\n")
    write(ex / "tests" / "test_survey.py", "def test_x():\n    pass\n")
    write(sol / "SOLUTION.md", "# Lời giải\n")
    write(sol / "survey.sh", "#!/bin/sh\n")
    return ex


def test_exercise_valid(tmp_path):
    assert check_exercise(make_exercise(tmp_path)) == []


def test_exercise_ignores_pycache_in_starter(tmp_path):
    ex = make_exercise(tmp_path)
    write(ex / "starter" / "__pycache__" / "x.cpython-312.pyc", "")
    assert check_exercise(ex) == []


def test_exercise_bad_slug(tmp_path):
    ex = make_exercise(tmp_path, slug="demo")
    assert any("NN-slug" in e for e in check_exercise(ex))


def test_exercise_missing_frontmatter_keys(tmp_path):
    ex = make_exercise(tmp_path, front="title: Demo\nlevel: basic\n")
    errors = check_exercise(ex)
    assert any("thiếu 'files'" in e for e in errors)
    assert any("thiếu 'run'" in e for e in errors)


def test_exercise_no_frontmatter(tmp_path):
    ex = make_exercise(tmp_path)
    write(ex / "README.md", EXERCISE_BODY)
    assert any("frontmatter" in e for e in check_exercise(ex))


def test_exercise_level_mismatch(tmp_path):
    ex = make_exercise(tmp_path, level="intermediate", front="title: D\nlevel: basic\nfiles: []\nrun: []\n")
    assert any("không khớp" in e for e in check_exercise(ex))


def test_exercise_files_path_must_exist(tmp_path):
    ex = make_exercise(tmp_path)
    (ex / "starter" / "survey.sh").unlink()
    assert any("starter/survey.sh" in e and "không tồn tại" in e for e in check_exercise(ex))


def test_exercise_extra_heading(tmp_path):
    ex = make_exercise(tmp_path, body=EXERCISE_BODY + "\n## Bối cảnh\n\nx\n")
    assert any("heading" in e for e in check_exercise(ex))


def test_exercise_basic_needs_solution_for_every_starter(tmp_path):
    ex = make_exercise(tmp_path)
    write(ex / "starter" / "conf" / "proxy.conf", "")
    assert any("starter/conf/proxy.conf" in e for e in check_exercise(ex))


def test_exercise_advanced_needs_solution_md_only(tmp_path):
    ex = make_exercise(tmp_path, level="advanced", front="title: D\nlevel: advanced\nfiles: []\nrun: []\n")
    sol = tmp_path / "solutions" / "advanced" / "01-demo"
    (sol / "survey.sh").unlink()
    assert check_exercise(ex) == []
    (sol / "SOLUTION.md").unlink()
    assert any("SOLUTION.md" in e for e in check_exercise(ex))


def test_exercise_quiz_needs_answers(tmp_path):
    ex = make_exercise(tmp_path)
    write(ex / "quiz.yaml", "questions: []\n")
    assert any("quiz-answers.yaml" in e for e in check_exercise(ex))


def test_exercise_layout_counts(tmp_path):
    module = tmp_path / "01-site-survey"
    for i in range(3):
        make_exercise(module, "basic", f"0{i + 1}-b")
    make_exercise(module, "intermediate", "04-i")
    make_exercise(module, "advanced", "05-a")
    assert any("advanced" in e for e in check_exercise_layout(module))
    make_exercise(module, "advanced", "06-a")
    assert check_exercise_layout(module) == []
    for i in range(4):
        make_exercise(module, "intermediate", f"1{i}-i")
    assert any("có 10 bài" in e for e in check_exercise_layout(module))


def test_exercise_layout_dsa_modules_allow_thirty(tmp_path):
    dsa = tmp_path / "15-dsa-core"
    for i in range(26):
        make_exercise(dsa, LEVELS[0] if i < 14 else LEVELS[1] if i < 22 else LEVELS[2], f"{i:02d}-x")
    assert check_exercise_layout(dsa) == []
    for i in range(26, 31):
        make_exercise(dsa, "basic", f"{i:02d}-x")
    assert any("có 31 bài" in e for e in check_exercise_layout(dsa))


def test_exercise_layout_basic_minimum_and_bad_level(tmp_path):
    for i, level in enumerate(["basic", "basic", "intermediate", "advanced", "advanced"]):
        make_exercise(tmp_path, level, f"0{i}-x")
    (tmp_path / "exercises" / "expert").mkdir()
    errors = check_exercise_layout(tmp_path)
    assert any("basic" in e for e in errors)
    assert any("expert" in e for e in errors)
    assert check_exercise_layout(tmp_path / "nothing")


def test_exercise_layout_module_00_exempt_from_basic_minimum(tmp_path):
    intro = tmp_path / "00-introduction"
    for i, level in enumerate(["basic", "intermediate", "advanced", "advanced"]):
        make_exercise(intro, level, f"0{i}-x")
    assert check_exercise_layout(intro) == []
    other = tmp_path / "01-site-survey"
    for i, level in enumerate(["basic", "intermediate", "advanced", "advanced"]):
        make_exercise(other, level, f"0{i}-x")
    assert any("basic" in e for e in check_exercise_layout(other))


def test_exercise_layout_too_few(tmp_path):
    for i, level in enumerate(["basic", "advanced", "advanced"]):
        make_exercise(tmp_path, level, f"0{i}-x")
    assert any("có 3 bài" in e for e in check_exercise_layout(tmp_path))


def test_direct_tool_detection(tmp_path):
    bad = [
        'from testkit import _docker\nresult = _docker("run", "--rm", "nginx")\n',
        'subprocess.run(["docker", "run", "--rm", "nginx"])\n',
        "subprocess.run(('docker', 'ps', '-a'))\n",
        'subprocess.check_output("docker run --rm nginx", shell=True)\n',
        "os.system('docker rm -f x')\n",
        'subprocess.run(["qemu-system-x86_64", "-m", "1024"])\n',
        "QEMU = 'qemu-system-x86_64'\n",
    ]
    for i, text in enumerate(bad):
        assert check_tools_via_helpers(write(tmp_path / f"bad{i}.py", text)), text
    good = (
        'ex.require_tool("docker")\n'
        'with fdekit.customer_site("hospital") as site:\n    site.vm.ssh("docker info")\n'
        'with fdekit.vm("lab-open") as m:\n    m.ssh("uname -r")\n'
        'shutil.which("docker")\n'
        "# qemu-system trong chú thích\n"
    )
    assert check_tools_via_helpers(write(tmp_path / "good.py", good)) == []


def test_pipe_sudo_detection(tmp_path):
    bad = [
        "curl -fsSL https://x.sh | sudo bash",
        "curl https://x | sudo sh",
        "wget -qO- https://x | sudo -E bash",
        "curl -fsSL https://x \\\n  | sudo bash",
        "cat install.sh | sudo sh",
    ]
    for i, line in enumerate(bad):
        assert check_no_pipe_sudo(write(tmp_path / f"{i}.md", f"```bash\n{line}\n```\n")), line
    good = "curl -fLO https://x/tool.tar.gz\nsha256sum -c tool.sha256\ncurl -s localhost | jq .\nsudo bash install.sh\necho x | sudo tee /etc/x\n"
    assert check_no_pipe_sudo(write(tmp_path / "ok.md", good)) == []


def test_track_test_files_skip_reference_project():
    files = track_test_files()
    assert not [p for p in files if p.is_relative_to(CAPSTONE_PROJECT)]
    assert any(p.is_relative_to(TRACK / "capstone" / "tests") for p in files) or not (TRACK / "capstone" / "tests").is_dir()


def test_milestone_doc_sections(tmp_path):
    good = "# M01\n\n## Mục tiêu\n\n## Việc cần làm\n\n## Kết quả nộp\n\n## Tiêu chí đạt\n"
    assert check_milestone_doc(write(tmp_path / "m.md", good)) == []
    bad = good.replace("## Kết quả nộp\n", "")
    assert any("Kết quả nộp" in e for e in check_milestone_doc(write(tmp_path / "m.md", bad)))


def valid_track() -> dict:
    modules = [{"id": m, "title": "t", "summary": "s", "topics": ["a"]} for m in MODULE_IDS]
    modules += [{"id": m, "title": "t", "summary": "s", "topics": ["a"], "section": CLOUD_LAB} for m in CLOUD_LAB_IDS]
    return {
        "id": "fde",
        "name": "Forward Deployed Engineer",
        "icon": "plane-takeoff",
        "status": "active",
        "order": 8,
        "source": "https://roadmap.sh/forward-deployed-engineer",
        "description": "x",
        "modules": modules,
        "capstone": {
            "title": "Trợ lý hợp đồng cho công ty luật",
            "readme": "capstone/README.md",
            "milestones": [{"id": k, "title": "t", "after": v, "doc": f"capstone/milestones/{k}-x.md"} for k, v in MILESTONE_AFTER.items()],
        },
    }


def test_milestone_after_table():
    assert MILESTONE_AFTER["m00"] == "00-introduction"
    assert MILESTONE_AFTER["m14"] == "14-communication-stakeholders"
    assert MILESTONE_AFTER["m15"] == "18-system-design-fde"
    assert MILESTONE_AFTER["m16"] == "20-fde-interview"
    assert len(MILESTONE_AFTER) == 17


def test_track_json_check_valid():
    assert check_track_json(valid_track()) == []


def test_track_json_check_catches_defects():
    data = valid_track()
    data["status"] = "soon"
    assert any("status" in e for e in check_track_json(data))
    data = valid_track()
    data["modules"][4]["id"] = "04-linux"
    assert any("module ids" in e for e in check_track_json(data))
    data = valid_track()
    data["capstone"]["milestones"][4]["after"] = "08-field-troubleshooting"
    assert any("m04" in e for e in check_track_json(data))
    data = valid_track()
    data["capstone"]["milestones"][0]["doc"] = "capstone/milestones/m01-x.md"
    assert any("m00" in e for e in check_track_json(data))
    data = valid_track()
    del data["modules"][0]["topics"]
    assert any("00-introduction" in e for e in check_track_json(data))


def test_track_json_cloud_lab_sections():
    data = valid_track()
    del data["modules"][-1]["section"]
    assert any("c3-cloud-gpu-inference" in e for e in check_track_json(data))
    data = valid_track()
    data["modules"][19]["section"] = CLOUD_LAB
    assert any("19-cloud-iac" in e for e in check_track_json(data))
    data = valid_track()
    data["modules"][0]["section"] = "paid"
    assert any("'paid'" in e for e in check_track_json(data))
    data = valid_track()
    data["capstone"]["milestones"][16]["after"] = "c1-aws-byoc"
    assert any("Cloud lab" in e for e in check_track_json(data))


DSA_FRONT = (
    'title: Demo\nlevel: basic\nfiles:\n  - path: starter/solution.py\n    note: x\nrun:\n  - uv run pytest x -q\n'
    'complexity: "O(n)"\nperf:\n  - func: dedupe\n    n: 200000\n    units: 8\n    complexity: "O(n)"\n'
)
DSA_BODY = EXERCISE_BODY.replace("## Tiêu chí đạt\n\n- x", "## Tiêu chí đạt\n\n- `dedupe` ở n = 200.000 xong trong 8 đơn vị máy, cần O(n).")
DSA_TEST = (
    "import fdedsa\nfrom testkit import Exercise\nex = Exercise(__file__)\n\n\ndef sol():\n    return ex.module('solution.py')\n\n\n"
    "def test_ok():\n    assert fdedsa.call(sol().dedupe, [1, 1]) == [1]\n\n\n"
    "def test_perf():\n    fdedsa.check_perf(sol().dedupe, lambda n: ([0] * n,), units=8, n=200000, complexity='O(n)')\n\n\n"
    "def test_perf_naive_rejected():\n    fdedsa.expect_rejected(ex.module('naive.py').dedupe, lambda n: ([0] * n,), units=8, n=200000)\n"
)


def dsa_exercise(tmp_path: Path, front: str = DSA_FRONT, body: str = DSA_BODY, test: str = DSA_TEST) -> Path:
    module = tmp_path / "15-dsa-core"
    ex = make_exercise(module, front=front, body=body)
    write(ex / "tests" / "test_survey.py", test)
    write(module / "solutions" / "basic" / "01-demo" / "naive.py", "def dedupe(xs):\n    return xs\n")
    return ex


def test_dsa_check_valid(tmp_path):
    assert check_dsa_exercise(dsa_exercise(tmp_path)) == []


def test_dsa_check_needs_complexity_when_tested(tmp_path):
    front = DSA_FRONT.split("complexity:")[0]
    assert any("'complexity'" in e for e in check_dsa_exercise(dsa_exercise(tmp_path, front=front)))
    quiz = dsa_exercise(tmp_path / "q", front=front)
    for path in (quiz / "tests").rglob("*.py"):
        path.unlink()
    (quiz / "tests").rmdir()
    assert check_dsa_exercise(quiz) == []


def test_dsa_check_needs_naive(tmp_path):
    ex = dsa_exercise(tmp_path)
    naive = tmp_path / "15-dsa-core" / "solutions" / "basic" / "01-demo" / "naive.py"
    write(naive, "def other(xs):\n    return xs\n")
    assert any("thiếu hàm dedupe" in e for e in check_dsa_exercise(ex))
    naive.unlink()
    assert any("naive.py" in e for e in check_dsa_exercise(ex))


def test_dsa_check_readme_states_numbers(tmp_path):
    ex = dsa_exercise(tmp_path, body=EXERCISE_BODY)
    errors = check_dsa_exercise(ex)
    assert any("O(n)" in e for e in errors)
    assert any("n = 200000" in e for e in errors)
    assert any("8 đơn vị máy" in e for e in errors)
    plain = DSA_BODY.replace("200.000", "200000")
    assert check_dsa_exercise(dsa_exercise(tmp_path / "p", body=plain)) == []


def test_dsa_check_bad_perf_entry(tmp_path):
    front = DSA_FRONT.replace("    units: 8\n", "")
    assert any("cần đủ" in e for e in check_dsa_exercise(dsa_exercise(tmp_path, front=front)))
    front = DSA_FRONT.replace("n: 200000", "n: 2.5")
    assert any("số nguyên" in e for e in check_dsa_exercise(dsa_exercise(tmp_path / "f", front=front)))


def test_dsa_check_needs_perf_tests(tmp_path):
    test = DSA_TEST.split("\n\n\ndef test_perf():")[0] + "\n"
    errors = check_dsa_exercise(dsa_exercise(tmp_path, test=test))
    assert any("check_perf" in e for e in errors) and any("expect_rejected" in e for e in errors)


def test_dsa_check_direct_calls(tmp_path):
    bad = [
        "def test_x():\n    assert sol().dedupe([1]) == [1]\n",
        "def test_x():\n    assert ex.module('solution.py').dedupe([1]) == [1]\n",
        "mod = ex.module('solution.py')\n\n\ndef test_x():\n    assert mod.dedupe([1]) == [1]\n",
        "def test_x():\n    f = sol().dedupe\n    assert f([1]) == [1]\n",
        "def test_x():\n    f = getattr(sol(), 'dedupe')\n    assert f([1]) == [1]\n",
        "def test_x():\n    cache = sol().LRU(2)\n",
    ]
    for i, extra in enumerate(bad):
        ex = dsa_exercise(tmp_path / str(i), test=DSA_TEST + "\n\n" + extra)
        assert any("gọi thẳng" in e for e in check_dsa_exercise(ex)), extra
    good = "def test_x():\n    f = sol().dedupe\n    assert fdedsa.call(f, [1]) == [1]\n    assert sol().LIMIT == 3\n"
    assert check_dsa_exercise(dsa_exercise(tmp_path / "ok", test=DSA_TEST + "\n\n" + good)) == []


CLOUD_README = README_OK.replace("## 3. Phần 3", "## 3. Chi phí và ngân sách").replace("## 4. Phần 4", "## 4. Dọn dẹp")
LIVE_TEST = "import fdecloud\n\n\ndef test_live():\n    cloud = fdecloud.require_cloud('aws', cap_usd=5)\n    lab.apply()\n"


def cloud_lab(tmp_path: Path, test: str = LIVE_TEST) -> Path:
    module = tmp_path / "c1-aws-byoc"
    write(module / "README.md", CLOUD_README)
    ex = make_exercise(module, "intermediate", "01-live")
    write(ex / "tests" / "test_survey.py", test)
    write(ex / "starter" / "COST.md", "# Chi phí\n")
    write(module / "solutions" / "intermediate" / "01-live" / "COST.md", "# Chi phí\n")
    doc = make_exercise(module, "advanced", "02-runbook", front="title: D\nlevel: advanced\nfiles: []\nrun: []\n")
    for path in (doc / "tests").rglob("*.py"):
        path.unlink()
    (doc / "tests").rmdir()
    return module


def test_cloud_lab_check_valid(tmp_path):
    assert check_cloud_lab(cloud_lab(tmp_path)) == []


def test_cloud_lab_check_readme_sections(tmp_path):
    module = cloud_lab(tmp_path)
    write(module / "README.md", README_OK)
    errors = check_cloud_lab(module)
    assert any("Chi phí" in e for e in errors) and any("Dọn dẹp" in e for e in errors)


def test_cloud_lab_check_live_needs_gate(tmp_path):
    for i, call in enumerate(["lab.apply()", "run(['aws', 'ssm', 'send-command'])", "run(['gcloud', 'compute'])",
                              "subprocess.run('az vm list', shell=True)"]):
        module = cloud_lab(tmp_path / str(i), test=f"def test_live():\n    {call}\n")
        assert any("require_cloud" in e for e in check_cloud_lab(module)), call


def test_cloud_lab_check_gate_per_function(tmp_path):
    for i, call in enumerate(["run(['aws', 's3', 'ls'])", "boto3.client('ec2')", "boto3.session.Session()",
                              "subprocess.run('aws ec2 describe-instances', shell=True)"]):
        module = cloud_lab(tmp_path / f"a{i}", test=f"def test_live():\n    {call}\n")
        assert any("require_cloud" in e for e in check_cloud_lab(module)), call
    two = LIVE_TEST + "\n\ndef test_other():\n    lab.apply()\n"
    errors = check_cloud_lab(cloud_lab(tmp_path / "two", test=two))
    assert len(errors) == 1 and "test_other" in errors[0], errors
    helper = ("import fdecloud\n\n\ndef deploy(cloud):\n    run(['aws', 'ssm', 'send-command'], env=cloud.env)\n\n\n"
              "def test_live():\n    deploy(fdecloud.require_cloud('aws', cap_usd=5))\n")
    assert check_cloud_lab(cloud_lab(tmp_path / "helper", test=helper)) == []
    quiet = ('"""Test live: chạy `aws ssm send-command`, đọc AWS_ACCESS_KEY_ID là sai."""\nimport pytest\n\n\n'
             'def test_static():\n    """Không gọi aws s3 ls, không apply."""\n'
             '    pytest.skip("cần aws sso login; không đặt AWS_ACCESS_KEY_ID")\n')
    assert check_cloud_lab(cloud_lab(tmp_path / "quiet", test=quiet)) == []
    aliased = ("import boto3 as b\nfrom fdecloud import require_cloud as gate\n\n\n"
               "def test_ok():\n    gate('aws', cap_usd=5)\n    b.client('ec2')\n\n\n"
               "def test_bad():\n    b.client('ec2')\n")
    errors = check_cloud_lab(cloud_lab(tmp_path / "alias", test=aliased))
    assert len(errors) == 1 and "test_bad" in errors[0], errors
    nested = ("import fdecloud\n\n\ndef test_live():\n    cloud = fdecloud.require_cloud('aws', cap_usd=5)\n\n"
              "    def step():\n        run(['aws', 's3', 'ls'])\n\n    retry = lambda: run(['aws', 'ec2'])\n"
              "    step()\n    retry()\n")
    assert check_cloud_lab(cloud_lab(tmp_path / "nested", test=nested)) == []
    scoped = ("class Helper:\n    run_live = staticmethod(lambda: boto3.client('ec2'))\n\n\n"
              "def test_x():\n    f = lambda: subprocess.run('aws s3 ls', shell=True)\n")
    errors = check_cloud_lab(cloud_lab(tmp_path / "scoped", test=scoped))
    assert any("lambda" in e for e in errors) and len(errors) == 2, errors


def test_cloud_lab_check_default_credentials(tmp_path):
    for i, line in enumerate(["os.environ['AWS_ACCESS_KEY_ID']", "Path.home() / '.aws' / 'credentials'",
                              "open(os.path.expanduser('~/.aws/config'))", "os.getenv('GOOGLE_APPLICATION_CREDENTIALS')"]):
        module = cloud_lab(tmp_path / str(i), test=LIVE_TEST + f"    x = {line}\n")
        assert any("credential mặc định" in e for e in check_cloud_lab(module)), line


def test_cloud_lab_check_cost_md(tmp_path):
    module = cloud_lab(tmp_path)
    (module / "exercises" / "intermediate" / "01-live" / "starter" / "COST.md").unlink()
    assert any("COST.md" in e for e in check_cloud_lab(module))


def test_secret_forms_catch_base64_of_a_larger_text(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "tracks" / "fde" / "capstone" / "tests"))
    from capstonekit import secret_forms

    secret = "q7-Fz_kP0sLm3Xw9"
    for offset in range(6):
        for tail in range(3):
            encoded = base64.b64encode(b"x" * offset + secret.encode() + b"y" * tail).decode()
            assert any(form in encoded for form in secret_forms(secret)), (offset, tail)
    assert not any(form in base64.b64encode(b"another harmless value").decode() for form in secret_forms(secret))
