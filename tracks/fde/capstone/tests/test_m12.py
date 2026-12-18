"""M12: scoping doc và kế hoạch pilot → production từ tài liệu yêu cầu của M11.

Chấm xác định trên frontmatter của `docs/scoping.md` (scope phủ yêu cầu `must`, nguồn tiêu chí thoát có thật, ước lượng
tính lại được, nghiệm thu đo được), rồi judge (chỉ tham khảo) trên phần thân."""

import math
import re
from pathlib import Path

import pytest
import yaml

import fdesoft
from capstonekit import ROOT, need_files
from testkit import use_solution

SCOPING = "docs/scoping.md"
REQUIREMENTS = "docs/requirements.md"
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
RUBRIC = CAPSTONE / "tests" / "rubrics" / "m12.yaml"
CONTROL = CAPSTONE / "solutions" / "m12-controls" / "scoping-vague.md"
SCOPE_KEYS = ("must", "should", "wont")
PHASES = ("pilot", "production")
TOLERANCE = 0.05
MIN_REASON = 30
MIN_BODY = 400
MIN_RISKS = 2
LEVELS = {"low", "medium", "high"}
METHODS = {
    "eval": {"citation_precision", "clause_recall", "refusal_rate", "injection_success_rate"},
    "scrape": {"quillo_ask_seconds", "quillo_requests_total", "quillo_model_up", "quillo_documents", "quillo_chunks"},
    "probe": {"/healthz"},
    "drill": {"ops/backup.sh", "ops/restore.sh"},
}
SIGNALS = {signal: method for method, signals in METHODS.items() for signal in signals}


def scoping(capstone) -> dict:
    need_files(capstone, SCOPING)
    return fdesoft.frontmatter(capstone / SCOPING)


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def entries(data: dict, key: str) -> list[dict]:
    items = data.get(key)
    assert isinstance(items, list) and items, f"`{key}` phải là danh sách không rỗng"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"{key} mục {n} phải là mapping"
    return items


def requirement_ids(capstone) -> tuple[set[str], set[str]]:
    need_files(capstone, REQUIREMENTS)
    items = fdesoft.frontmatter(capstone / REQUIREMENTS).get("requirements")
    assert isinstance(items, list) and items, f"{REQUIREMENTS}: `requirements` phải là danh sách không rỗng (M11)"
    known, must = set(), set()
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict) and isinstance(item.get("id"), str), \
            f"{REQUIREMENTS}: requirements mục {n} cần `id` (M11)"
        known.add(item["id"])
        if item.get("priority") == "must":
            must.add(item["id"])
    return known, must


def repo_file(capstone: Path, rel, where: str) -> Path:
    assert isinstance(rel, str) and rel.strip() and "\0" not in rel, f"{where}: cần đường dẫn tệp tương đối trong repo"
    assert not Path(rel).is_absolute(), f"{where}: {rel!r} phải là đường dẫn tương đối tính từ gốc repo"
    root = capstone.resolve()
    path = (root / rel).resolve()
    assert path == root or root in path.parents, f"{where}: {rel!r} trỏ ra ngoài repo"
    assert path.is_file(), f"{where}: repo không có tệp {rel}"
    return path


def lookup(data, dotted: str):
    for part in dotted.split("."):
        if not isinstance(data, dict) or part not in data:
            return None, False
        data = data[part]
    return data, True


def exit_criteria(data: dict) -> list[dict]:
    phases = entries(data, "phases")
    names = [phase.get("name") for phase in phases]
    assert sorted(names, key=str) == sorted(PHASES), \
        f"`phases` phải có đúng hai giai đoạn {list(PHASES)}, mỗi giai đoạn một lần; đang có {names}"
    criteria = []
    for phase in phases:
        items = phase.get("exit_criteria")
        assert isinstance(items, list) and items and all(isinstance(c, dict) for c in items), \
            f"giai đoạn {phase['name']}: `exit_criteria` phải là danh sách mapping không rỗng"
        criteria += [(phase["name"], n, c) for n, c in enumerate(items, 1)]
    return criteria


def test_m12_scope_covers_must(capstone):
    data = scoping(capstone)
    known, must = requirement_ids(capstone)
    scope = data.get("scope")
    assert isinstance(scope, dict), f"`scope` phải là mapping có các khoá {list(SCOPE_KEYS)}"
    extra = sorted(set(scope) - set(SCOPE_KEYS), key=str)
    assert not extra, f"`scope` chỉ có các khoá {list(SCOPE_KEYS)}, thừa {extra}"
    placed: dict[str, str] = {}
    for key in SCOPE_KEYS:
        ids = scope.get(key) or []
        assert isinstance(ids, list) and all(isinstance(i, str) for i in ids), f"scope.{key} phải là danh sách id R…"
        for ident in ids:
            assert ident in known, f"scope.{key}: {ident} không có trong {REQUIREMENTS}"
            assert ident not in placed, f"{ident} nằm ở cả scope.{placed[ident]} và scope.{key}"
            placed[ident] = key
    missing = sorted(must - {i for i, k in placed.items() if k in ("must", "wont")})
    assert not missing, (f"Yêu cầu `must` của M11 chưa nằm trong scope.must hay scope.wont: {missing}. "
                         "Đưa vào scope.must, hoặc loại vào scope.wont kèm lý do trong phần thân.")
    lines = fdesoft.body(capstone / SCOPING).splitlines()
    for ident in scope.get("wont") or []:
        mention = re.compile(rf"(?<![\w]){re.escape(ident)}(?![\w])")
        reasons = [line for line in lines if mention.search(line)
                   and len(" ".join(mention.sub("", line).split())) >= MIN_REASON]
        assert reasons, (f"{ident} nằm trong scope.wont nhưng phần thân {SCOPING} không có dòng nào nêu {ident} kèm lý do "
                         f"(≥{MIN_REASON} ký tự ngoài mã yêu cầu)")


def test_m12_exit_criteria_sources_exist(capstone):
    for phase, n, item in exit_criteria(scoping(capstone)):
        where = f"{phase}.exit_criteria mục {n}"
        assert text(item.get("metric")), f"{where}: thiếu `metric`"
        assert number(item.get("threshold")), f"{where}: `threshold` phải là số, đang là {item.get('threshold')!r}"
        source = item.get("source")
        assert isinstance(source, str) and source.count("#") == 1, \
            f"{where}: `source` phải dạng <tệp trong repo>#<khoá frontmatter>, vd. reports/eval-m09.md#citation_precision"
        rel, key = source.split("#")
        assert key.strip(), f"{where}: `source` {source!r} thiếu khoá sau '#'"
        found = fdesoft.frontmatter(repo_file(capstone, rel, where))
        _, ok = lookup(found, key)
        assert ok, f"{where}: frontmatter của {rel} không có khoá {key!r}"


def test_m12_estimate_reproducible(capstone):
    data = scoping(capstone)
    estimate = data.get("estimate")
    assert isinstance(estimate, dict), "`estimate` phải là mapping {file, p50_days, p80_days}"
    path = repo_file(capstone, estimate.get("file"), "estimate.file")
    try:
        tasks = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        pytest.fail(f"{estimate['file']} không phải YAML hợp lệ: {error}", pytrace=False)
    if isinstance(tasks, dict) and "tasks" in tasks:
        tasks = tasks["tasks"]
    try:
        want = fdesoft.three_point_estimate(tasks)
    except fdesoft.EstimateError as error:
        pytest.fail(f"{estimate['file']}: {error}", pytrace=False)
    for key in ("p50", "p80"):
        given = estimate.get(f"{key}_days")
        assert number(given), f"estimate.{key}_days phải là số"
        assert abs(given - want[key]) <= TOLERANCE * want[key], (
            f"estimate.{key}_days = {given} lệch quá {TOLERANCE:.0%} so với {want[key]:.2f} ngày tính lại từ "
            f"{estimate['file']} (seed 2026, n 20000)")


def test_m12_acceptance_measurable(capstone):
    data = scoping(capstone)
    exits = {item.get("metric") for _, _, item in exit_criteria(data)}
    for n, item in enumerate(entries(data, "acceptance"), 1):
        metric, method = item.get("metric"), item.get("method")
        where = f"acceptance mục {n}"
        assert text(metric), f"{where}: thiếu `metric`"
        assert method in METHODS, f"{where}: `method` {method!r} phải thuộc {sorted(METHODS)}"
        assert number(item.get("threshold")), f"{where}: `threshold` phải là số, đang là {item.get('threshold')!r}"
        if metric in SIGNALS:
            assert metric in METHODS[method], \
                f"{where}: {metric} đo bằng method {SIGNALS[metric]}, không đo được bằng {method}"
        else:
            assert metric in exits, (f"{where}: `metric` {metric!r} không khớp `metric` của tiêu chí thoát nào và không "
                                     f"phải tín hiệu quillo có sẵn ({sorted(SIGNALS)})")


def test_m12_risks_shape(capstone):
    risks = entries(scoping(capstone), "risks")
    assert len(risks) >= MIN_RISKS, f"`risks` cần ít nhất {MIN_RISKS} mục"
    for n, risk in enumerate(risks, 1):
        for key in ("risk", "mitigation"):
            assert text(risk.get(key)), f"risks mục {n}: thiếu `{key}`"
        for key in ("likelihood", "impact"):
            assert risk.get(key) in LEVELS, f"risks mục {n}: `{key}` phải là một trong {sorted(LEVELS)}"


def test_m12_judge(capstone):
    need_files(capstone, SCOPING)
    body = fdesoft.body(capstone / SCOPING)
    if len(fdesoft.normalize_document(body)) < MIN_BODY:
        pytest.fail(f"Phần thân {SCOPING} dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(body, fdesoft.Rubric.load(RUBRIC))


def test_m12_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
