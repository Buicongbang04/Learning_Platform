from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
BACKLOG = yaml.safe_load((HERE / "fixtures" / "backlog.yaml").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "basic" / "03-moscow-scope"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "scope-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
BUCKETS = ("must", "should", "could")
MIN_REASON = 40
MIN_BODY = 400


def items() -> dict[str, dict]:
    return {item["id"]: item for item in BACKLOG["items"]}


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("scope.md"))


def buckets(data: dict) -> dict[str, list[str]]:
    result = {}
    for name in BUCKETS:
        ids = data.get(name)
        assert isinstance(ids, list) and all(isinstance(i, str) for i in ids), f"`{name}` phải là danh sách id"
        result[name] = ids
    wont = data.get("wont")
    assert isinstance(wont, list) and wont, "`wont` phải là danh sách không rỗng các mục {id, reason}"
    for n, entry in enumerate(wont, 1):
        assert isinstance(entry, dict) and isinstance(entry.get("id"), str), f"wont mục {n} cần `id`"
    result["wont"] = [entry["id"] for entry in wont]
    return result


def test_every_item_once():
    placed = buckets(doc())
    seen: dict[str, str] = {}
    for name, ids in placed.items():
        for ident in ids:
            assert ident in items(), f"`{name}` có {ident} không có trong backlog"
            assert ident not in seen, f"{ident} nằm ở cả `{seen[ident]}` và `{name}`"
            seen[ident] = name
    missing = sorted(set(items()) - set(seen))
    assert not missing, f"Chưa xếp: {missing}. Mỗi hạng mục phải nằm đúng một nhóm"


def test_must_fits_capacity():
    data = doc()
    must = buckets(data)["must"]
    assert data.get("capacity_days") == BACKLOG["capacity_days"], \
        f"`capacity_days` phải bằng năng lực sprint trong backlog ({BACKLOG['capacity_days']})"
    total = sum(items()[i]["estimate"] for i in must)
    assert data.get("must_days") == total, f"`must_days` phải bằng tổng ước lượng của `must` ({total})"
    assert total <= BACKLOG["capacity_days"], \
        f"Nhóm must cần {total} ngày công, vượt năng lực {BACKLOG['capacity_days']} ngày công của sprint"


def test_must_dependencies_closed():
    must = set(buckets(doc())["must"])
    gaps = sorted(f"{i} cần {d}" for i in must for d in items()[i]["deps"] if d not in must)
    assert not gaps, f"Hạng mục must phụ thuộc hạng mục ngoài must: {gaps}"


def test_required_must_present():
    required = yaml.safe_load(KEY.read_text(encoding="utf-8"))["required_must"]
    missing = [i for i in required if i not in buckets(doc())["must"]]
    assert not missing, (f"{len(missing)} hạng mục mà quy định hay hợp đồng trong `context` bắt buộc cho pilot chưa "
                         f"nằm trong must")


def test_wont_reasons():
    data = doc()
    buckets(data)
    reasons = []
    for entry in data["wont"]:
        reason = entry.get("reason")
        assert isinstance(reason, str) and len(reason.strip()) >= MIN_REASON, \
            f"{entry['id']}: `reason` cần ít nhất {MIN_REASON} ký tự"
        reasons.append(" ".join(reason.lower().split()))
    assert len(set(reasons)) == len(reasons), "Mỗi hạng mục won't cần lý do riêng, không chép một câu cho nhiều mục"


def test_scope_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("scope.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân scope.md dưới {MIN_BODY} ký tự: chưa viết")
    need = rubric.pass_score + 2 if use_solution() else None
    outcome = fdesoft.judge_until(text, rubric, model=model, need=need)
    print(outcome.report())
    assert outcome.passed, f"Judge chưa cho đạt (luật chấm lại: đạt ngay lần đầu, hoặc 2 trên 3 lần):\n{outcome.report()}"


def test_scope_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    outcome = fdesoft.judge_until(fdesoft.body(CONTROL), rubric, model=model)
    print(outcome.report())
    assert not outcome.exhausted, f"Hết ngân sách thời gian, chưa kết luận được đối chứng:\n{outcome.report()}"
    assert not outcome.passed, f"Bản mơ hồ vẫn đạt theo luật chấm lại:\n{outcome.report()}"
