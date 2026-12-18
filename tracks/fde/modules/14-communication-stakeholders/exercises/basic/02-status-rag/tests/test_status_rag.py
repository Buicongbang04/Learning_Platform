import datetime as dt
import json
import re
from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
LOG = json.loads((HERE / "fixtures" / "events.json").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "basic" / "02-status-rag"
CONTROL = SOLUTION / "controls" / "status-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
ORDER = ("green", "amber", "red")
WORDS = {"green": "xanh", "amber": "vang", "red": "do"}
LATE_RED = 7
RISK_AGE = 14
OVER_RED = 1.10
MIN_BODY = 400
STATUS = re.compile(r"trang thai\s*:\s*(xanh|vang|do)\b")


def day(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def worst(colors) -> str:
    return max(colors, key=ORDER.index, default="green")


def expected() -> dict:
    as_of = day(LOG["as_of"])
    events = [e for e in LOG["events"] if day(e["date"]) <= as_of]
    due, done, blockers, risks, spent = {}, set(), {}, {}, 0
    for e in events:
        kind, ref = e["kind"], e.get("ref")
        if kind in ("milestone_planned", "milestone_moved"):
            due[ref] = day(e["due"])
        elif kind == "milestone_done":
            done.add(ref)
        elif kind == "blocker_opened":
            blockers[ref] = True
        elif kind == "blocker_resolved":
            blockers[ref] = False
        elif kind == "risk_opened":
            risks[ref] = {"opened": day(e["date"]), "severity": e["severity"], "owner": e.get("owner"), "open": True}
        elif kind == "risk_severity":
            risks[ref]["severity"] = e["severity"]
        elif kind == "risk_owner":
            risks[ref]["owner"] = e["owner"]
        elif kind == "risk_closed":
            risks[ref]["open"] = False
        elif kind == "cost":
            spent += e["amount"]
    schedule = {}
    for ref, when in due.items():
        late = (as_of - when).days
        if ref not in done and late > 0:
            schedule[ref] = "red" if late > LATE_RED else "amber"
    schedule.update({ref: "amber" for ref, is_open in blockers.items() if is_open})
    risk = {ref: "red" if not r["owner"] or (as_of - r["opened"]).days > RISK_AGE else "amber"
            for ref, r in risks.items() if r["open"] and r["severity"] == "high"}
    planned = max((p for p in LOG["budget_plan"] if day(p["date"]) <= as_of), key=lambda p: p["date"],
                  default={"cumulative": 0})["cumulative"]
    budget = "red" if spent > OVER_RED * planned else "amber" if spent > planned else "green"
    result = {"schedule": {"rag": worst(schedule.values()), "drivers": sorted(schedule)},
              "risk": {"rag": worst(risk.values()), "drivers": sorted(risk)},
              "budget": {"rag": budget, "spent": spent, "planned": planned}}
    result["overall"] = worst(result[k]["rag"] for k in ("schedule", "risk", "budget"))
    return result


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("status.md"))


def section(name: str) -> dict:
    value = doc().get(name)
    assert isinstance(value, dict), f"`{name}` phải là mapping"
    assert value.get("rag") in ORDER, f"`{name}.rag` phải là một trong {list(ORDER)}"
    return value


def test_as_of():
    value = doc().get("as_of")
    assert str(value) == LOG["as_of"], "`as_of` là ngày báo cáo ghi trong nhật ký"


@pytest.mark.parametrize("name", ["schedule", "risk"])
def test_dimension(name):
    want = expected()[name]
    got = section(name)
    assert got["rag"] == want["rag"], f"`{name}.rag` khác màu tính theo quy tắc README"
    drivers = got.get("drivers")
    assert isinstance(drivers, list) and all(isinstance(d, str) for d in drivers), \
        f"`{name}.drivers` phải là danh sách mã (M…, B…, R…)"
    assert sorted(drivers) == want["drivers"], \
        f"`{name}.drivers` phải gồm đúng các mã làm chiều này không xanh theo quy tắc README"


def test_budget():
    want = expected()["budget"]
    got = section("budget")
    for key in ("spent", "planned"):
        assert got.get(key) == want[key], f"`budget.{key}` khác số tính từ nhật ký theo quy tắc README"
    assert got["rag"] == want["rag"], "`budget.rag` khác màu tính theo quy tắc README"


def test_overall():
    assert doc().get("overall") == expected()["overall"], "`overall` phải là màu xấu nhất của ba chiều"


def test_body_states_overall():
    lines = fdesoft.normalize_document(fdesoft.body(ex.path("status.md"))).splitlines()
    found = [m.group(1) for line in lines if (m := STATUS.match(fdesoft.fold(re.sub(r"^[#>\-\s]+", "", line.replace("*", "").replace("_", "")))))]
    assert found, "Phần thân cần dòng `Trạng thái: <Xanh|Vàng|Đỏ>`"
    assert found[0] == WORDS.get(doc().get("overall")), "Màu ở dòng `Trạng thái:` khác `overall`"


def test_status_judge():
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("status.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân status.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, rubric)


def test_status_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
