import datetime as dt
import math
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
MODULE = HERE.parents[3]
PLAN = yaml.safe_load((HERE / "fixtures" / "plan.yaml").read_text(encoding="utf-8"))
SOLUTION = MODULE / "solutions" / "intermediate" / "02-change-request"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "change-request-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
TOL = 0.05
KEYS = ("p50", "p80", "p90")
MIN_BODY = 400
MAX_DECISION_DAYS = 7
FULL_OCR, OCR_CHECK, TRIAL = "ocr-nap", "ocr-eval", "dung-thu"


def estimate(tasks, where: str) -> dict:
    try:
        return fdesoft.three_point_estimate(tasks, seed=PLAN["seed"], n=PLAN["n"])
    except fdesoft.EstimateError as error:
        problem = str(error)
    pytest.fail(f"{where}: danh sách việc không ước lượng được theo quy tắc của bài basic 01: {problem}", pytrace=False)


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("change-request.md"))


def as_date(value, where: str) -> dt.date:
    if isinstance(value, str):
        try:
            value = dt.date.fromisoformat(value)
        except ValueError:
            pytest.fail(f"{where} phải là ngày YYYY-MM-DD")
    assert isinstance(value, dt.date), f"{where} phải là ngày YYYY-MM-DD"
    return value


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def close(given: dict, want: dict, where: str) -> None:
    assert isinstance(given, dict), f"{where} phải là mapping {{p50, p80, p90}}"
    for key in KEYS:
        assert number(given.get(key)), f"{where}.{key} phải là số"
        gap = abs(given[key] - want[key])
        assert gap <= TOL, (f"{where}.{key} lệch {gap:.2f} ngày so với số bộ chấm tính lại bằng quy tắc của bài basic 01 "
                            f"(cho phép ≤{TOL}); chạy lại estimate.py trên đúng danh sách `tasks` này, đúng thứ tự")


def options() -> list[dict]:
    items = doc().get("options")
    assert isinstance(items, list) and len(items) >= 2, "`options` cần ít nhất 2 phương án"
    names = []
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"].strip(), \
            f"options mục {n} cần `name`"
        assert isinstance(item.get("tasks"), list) and item["tasks"], f"{item['name']}: cần `tasks`"
        names.append(item["name"])
    assert len(set(names)) == len(names), "Tên phương án bị trùng"
    return items


def reachable(tasks: list[dict], start: str, goal: str) -> bool:
    deps = {t["id"]: t.get("deps") or [] for t in tasks}
    seen, stack = set(), [start]
    while stack:
        node = stack.pop()
        for dep in deps.get(node, []):
            if dep == goal:
                return True
            if dep not in seen:
                seen.add(dep)
                stack.append(dep)
    return False


def test_request_and_deadline():
    data = doc()
    request = data.get("request")
    assert isinstance(request, dict), "`request` phải là mapping {by, date, summary}"
    assert isinstance(request.get("by"), str) and request["by"].strip(), "`request.by` là người yêu cầu"
    assert isinstance(request.get("summary"), str) and len(request["summary"].strip()) >= 20, \
        "`request.summary` cần ít nhất 20 ký tự"
    assert as_date(request.get("date"), "`request.date`") == PLAN["as_of"], \
        f"`request.date` là ngày khách gửi yêu cầu ({PLAN['as_of']:%d/%m/%Y})"
    assert data.get("deadline_days") == PLAN["deadline_days"], \
        f"`deadline_days` là số ngày làm việc còn lại tới mốc ({PLAN['deadline_days']})"


def test_baseline_recomputed():
    close(doc().get("baseline"), estimate(PLAN["tasks"], "plan.yaml"), "baseline")


def test_option_tasks_consistent():
    known = {t["id"]: t for t in PLAN["tasks"] + PLAN["ocr_tasks"]}
    for item in options():
        name, tasks = item["name"], item["tasks"]
        ids = [t.get("id") if isinstance(t, dict) else None for t in tasks]
        removed = item.get("removed") or []
        assert isinstance(removed, list), f"{name}: `removed` phải là danh sách {{id, reason}}"
        dropped = set()
        plan_ids = {t["id"] for t in PLAN["tasks"]}
        for entry in removed:
            assert isinstance(entry, dict) and isinstance(entry.get("reason"), str) and \
                len(entry["reason"].strip()) >= 20, f"{name}: mỗi mục `removed` cần `id` và `reason` ≥20 ký tự"
            assert entry.get("id") in plan_ids, f"{name}: `removed` có {entry.get('id')!r} không phải việc của plan.yaml"
            assert entry["id"] not in ids, f"{name}: {entry['id']} vừa nằm trong `removed` vừa nằm trong `tasks`"
            dropped.add(entry["id"])
        missing = [t["id"] for t in PLAN["tasks"] if t["id"] not in ids and t["id"] not in dropped]
        assert not missing, f"{name}: thiếu việc của kế hoạch {missing} mà không ghi trong `removed`"
        for task in tasks:
            assert isinstance(task, dict), f"{name}: mỗi việc là mapping {{id, o, m, p, deps}}"
            assert isinstance(task.get("id"), str) and task["id"], f"{name}: một việc thiếu `id`"
            for key in ("o", "m", "p"):
                assert number(task.get(key)), f"{name}: {task['id']}.{key} phải là số"
            ref = known.get(task.get("id"))
            if ref is None:
                continue
            for key in ("o", "m", "p"):
                assert task.get(key) == ref[key], \
                    f"{name}: {ref['id']}.{key} phải giữ ước lượng của nhóm ({ref[key]}), đang là {task.get(key)}"
            kept = set(ref.get("deps") or [])
            assert kept <= set(task.get("deps") or []), f"{name}: {ref['id']} bỏ mất phụ thuộc {sorted(kept)}"
        if FULL_OCR in ids:
            assert OCR_CHECK in ids, f"{name}: có {FULL_OCR} thì phải có {OCR_CHECK}"
            assert reachable(tasks, TRIAL, OCR_CHECK), f"{name}: {TRIAL} phải chờ {OCR_CHECK} khi nạp văn bản scan"
    assert any(FULL_OCR in [t.get("id") for t in item["tasks"]] for item in options()), \
        f"Cần ít nhất một phương án làm OCR đầy đủ (có {FULL_OCR})"


def test_option_estimates_recomputed():
    for item in options():
        want = estimate(item["tasks"], item["name"])
        close({k: item.get(k) for k in KEYS}, want, item["name"])
        assert item.get("meets_deadline") is (want["p80"] <= PLAN["deadline_days"]), \
            f"{item['name']}: `meets_deadline` là P80 ≤ {PLAN['deadline_days']} ngày"


def test_decision_request():
    data = doc()
    names = [item["name"] for item in options()]
    assert data.get("recommended") in names, "`recommended` phải là tên một phương án trong `options`"
    decision = data.get("decision")
    assert isinstance(decision, dict), "`decision` phải là mapping {owner, due}"
    owners = yaml.safe_load(KEY.read_text(encoding="utf-8"))["owners"]
    owner = decision.get("owner")
    assert isinstance(owner, str) and any(fdesoft.fold(o) in fdesoft.fold(owner) for o in owners), \
        "`decision.owner` phải là người có quyền duyệt thay đổi phạm vi theo hợp đồng pilot"
    due = as_date(decision.get("due"), "`decision.due`")
    first = PLAN["as_of"]
    assert first < due <= first + dt.timedelta(days=MAX_DECISION_DAYS), \
        f"`decision.due` phải sau {first:%d/%m/%Y} và không quá {MAX_DECISION_DAYS} ngày"


def test_change_request_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("change-request.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân change-request.md dưới {MIN_BODY} ký tự: chưa viết")
    need = rubric.pass_score + 2 if use_solution() else None
    outcome = fdesoft.judge_until(text, rubric, model=model, need=need)
    print(outcome.report())
    assert outcome.passed, f"Judge chưa cho đạt (luật chấm lại: đạt ngay lần đầu, hoặc 2 trên 3 lần):\n{outcome.report()}"


def test_change_request_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    outcome = fdesoft.judge_until(fdesoft.body(CONTROL), rubric, model=model)
    print(outcome.report())
    assert not outcome.exhausted, f"Hết ngân sách thời gian, chưa kết luận được đối chứng:\n{outcome.report()}"
    assert not outcome.passed, f"Bản mơ hồ vẫn đạt theo luật chấm lại:\n{outcome.report()}"
