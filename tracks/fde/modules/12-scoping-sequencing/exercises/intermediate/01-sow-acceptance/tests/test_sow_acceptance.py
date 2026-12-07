import datetime as dt
import math
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "01-sow-acceptance"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "sow-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
MIN_BODY = 400
MIN_ACCEPTANCE = 5
MIN_TEXT = 10
PILOT_FIRST = dt.date(2026, 12, 15)
PILOT_LAST = dt.date(2027, 1, 29)
METHODS = {
    "eval": {"citation_precision", "clause_recall", "correct_refusal_rate", "false_refusal_rate"},
    "scrape": {"quillo_ask_seconds", "quillo_requests_total", "quillo_model_up", "quillo_documents", "quillo_chunks"},
    "probe": {"/healthz"},
    "drill": {"ops/restore.sh", "ops/backup.sh"},
}
RATIO = {"citation_precision", "clause_recall", "correct_refusal_rate", "false_refusal_rate", "quillo_requests_total",
         "quillo_model_up", "/healthz"}
COUNT = {"quillo_documents", "quillo_chunks"}
DIRECTION = {
    "citation_precision": {">="}, "clause_recall": {">="}, "correct_refusal_rate": {">="},
    "false_refusal_rate": {"<="}, "quillo_ask_seconds": {"<="}, "quillo_requests_total": {">=", "<="},
    "quillo_model_up": {">="}, "quillo_documents": {">="}, "quillo_chunks": {">="}, "/healthz": {">="},
    "ops/restore.sh": {"<="}, "ops/backup.sh": {"<="},
}


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("sow.md"))


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def acceptance() -> list[dict]:
    items = doc().get("acceptance")
    assert isinstance(items, list) and len(items) >= MIN_ACCEPTANCE, \
        f"`acceptance` cần ít nhất {MIN_ACCEPTANCE} tiêu chí nghiệm thu"
    ids = []
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"acceptance mục {n} phải là mapping"
        ident = item.get("id")
        assert isinstance(ident, str) and ident, f"acceptance mục {n} thiếu `id`"
        ids.append(ident)
        assert isinstance(item.get("metric"), str) and len(item["metric"].strip()) >= MIN_TEXT, \
            f"{ident}: `metric` cần ít nhất {MIN_TEXT} ký tự"
    assert len(set(ids)) == len(ids), "id tiêu chí nghiệm thu bị trùng"
    return items


def test_scope_lists():
    data = doc()
    for key, least in (("in_scope", 3), ("out_of_scope", 2)):
        items = data.get(key)
        assert isinstance(items, list) and len(items) >= least, f"`{key}` cần ít nhất {least} mục"
        assert all(isinstance(i, str) and len(i.strip()) >= MIN_TEXT for i in items), \
            f"mỗi mục `{key}` là chuỗi ≥{MIN_TEXT} ký tự"


def test_customer_provides():
    items = doc().get("customer_provides")
    assert isinstance(items, list) and len(items) >= 2, "`customer_provides` cần ít nhất 2 mục {item, owner, due}"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"customer_provides mục {n} phải là mapping"
        for key in ("item", "owner"):
            assert isinstance(item.get(key), str) and len(item[key].strip()) >= 3, f"customer_provides mục {n}: thiếu `{key}`"
        due = item.get("due")
        if isinstance(due, str):
            try:
                due = dt.date.fromisoformat(due)
            except ValueError:
                pytest.fail(f"customer_provides mục {n}: `due` phải là ngày YYYY-MM-DD")
        assert isinstance(due, dt.date), f"customer_provides mục {n}: `due` phải là ngày YYYY-MM-DD"
        assert PILOT_FIRST <= due <= PILOT_LAST, \
            f"customer_provides mục {n}: `due` phải nằm trong {PILOT_FIRST:%d/%m/%Y}–{PILOT_LAST:%d/%m/%Y}"


def test_acceptance_fields():
    for item in acceptance():
        ident, method, signal = item["id"], item.get("method"), item.get("signal")
        assert method in METHODS, f"{ident}: `method` {method!r} phải thuộc {sorted(METHODS)}"
        assert signal in METHODS[method], \
            f"{ident}: `signal` {signal!r} không đo được bằng method {method} (cho phép {sorted(METHODS[method])})"
        assert item.get("comparator") in DIRECTION[signal], \
            f"{ident}: với {signal}, `comparator` phải là {' hoặc '.join(sorted(DIRECTION[signal]))}"
        threshold = item.get("threshold")
        assert number(threshold), f"{ident}: `threshold` phải là số"
        if signal in RATIO:
            assert 0 < threshold <= 1, f"{ident}: {signal} là tỉ lệ, `threshold` phải trong (0, 1]"
        elif signal in COUNT:
            assert threshold >= 1, f"{ident}: {signal} là số đếm, `threshold` ≥ 1"
        else:
            assert threshold > 0, f"{ident}: {signal} là thời gian, `threshold` > 0"


def test_commitments_covered():
    items = acceptance()
    missing = 0
    for want in yaml.safe_load(KEY.read_text(encoding="utf-8"))["commitments"]:
        bound, comparator = want["bound"], want["comparator"]
        ok = any(
            i.get("signal") in want["signals"] and i.get("comparator") == comparator and number(i.get("threshold"))
            and (i["threshold"] >= bound if comparator == ">=" else i["threshold"] <= bound)
            for i in items
        )
        missing += not ok
    assert not missing, (f"{missing} cam kết khách đã nói trong brief chưa có tiêu chí nghiệm thu tương ứng, hoặc "
                         f"ngưỡng lỏng hơn điều khách nói")


def test_sow_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("sow.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân sow.md dưới {MIN_BODY} ký tự: chưa viết")
    need = rubric.pass_score + 2 if use_solution() else None
    outcome = fdesoft.judge_until(text, rubric, model=model, need=need)
    print(outcome.report())
    assert outcome.passed, f"Judge chưa cho đạt (luật chấm lại: đạt ngay lần đầu, hoặc 2 trên 3 lần):\n{outcome.report()}"


def test_sow_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    outcome = fdesoft.judge_until(fdesoft.body(CONTROL), rubric, model=model)
    print(outcome.report())
    assert not outcome.exhausted, f"Hết ngân sách thời gian, chưa kết luận được đối chứng:\n{outcome.report()}"
    assert not outcome.passed, f"Bản mơ hồ vẫn đạt theo luật chấm lại:\n{outcome.report()}"
