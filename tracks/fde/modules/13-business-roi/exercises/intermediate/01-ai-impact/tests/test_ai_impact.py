import csv
import math
from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
LOG = HERE / "fixtures" / "impact-log.csv"
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "01-ai-impact"
CONTROL = SOLUTION / "controls" / "impact-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
TREATED, CONTROL_TEAM, START_WEEK = "ha-noi", "tp-hcm", 7
EARLY, LATE = {1, 2, 3}, {4, 5, 6}
CELLS = ("treated_before", "treated_after", "control_before", "control_after")
TOL, TOL_PCT = 0.05, 0.1
MIN_BODY = 400


def rows() -> list[dict]:
    with LOG.open(encoding="utf-8", newline="") as handle:
        return [dict(r, week=int(r["week"]), minutes=float(r["minutes"])) for r in csv.DictReader(handle)]


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def truth() -> dict:
    data = rows()
    team = {"treated": TREATED, "control": CONTROL_TEAM}
    cells = {f"{g}_{p}": [r["minutes"] for r in data if r["team"] == team[g] and r["period"] == p]
             for g in team for p in ("before", "after")}
    means = {k: mean(v) for k, v in cells.items()}
    naive = means["treated_after"] - means["treated_before"]
    change = means["control_after"] - means["control_before"]

    def gap(weeks: set[int]) -> float:
        pick = lambda name: [r["minutes"] for r in data if r["team"] == name and r["week"] in weeks]
        return mean(pick(TREATED)) - mean(pick(CONTROL_TEAM))

    return {"n": {k: len(v) for k, v in cells.items()}, "means": means, "naive_change": naive,
            "control_change": change, "did": naive - change, "did_pct": 100 * (naive - change) / means["treated_before"],
            "pre_gap": {"early": gap(EARLY), "late": gap(LATE)}}


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("impact.md"))


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def check(value, want: float, where: str, tol: float = TOL) -> None:
    assert number(value), f"`{where}` phải là số"
    assert abs(value - want) <= tol, f"`{where}` lệch {abs(value - want):.2f} so với số bộ chấm tính lại từ log " \
                                     f"(cho phép ≤{tol}); xem lại định nghĩa trong README"


def test_groups_and_counts():
    data = doc()
    assert data.get("treated") == TREATED, "`treated` là giá trị cột `team` của văn phòng dùng trợ lý"
    assert data.get("control") == CONTROL_TEAM, "`control` là giá trị cột `team` của văn phòng đối chứng"
    assert data.get("start_week") == START_WEEK, "`start_week` là tuần đầu tiên văn phòng dùng trợ lý có trợ lý"
    counts = data.get("n")
    assert isinstance(counts, dict), "`n` phải là mapping 4 ô"
    want = truth()["n"]
    for cell in CELLS:
        assert counts.get(cell) == want[cell], f"`n.{cell}` chưa đúng số dòng của ô đó trong log"


def test_means_recomputed():
    means = doc().get("means")
    assert isinstance(means, dict), "`means` phải là mapping 4 ô"
    want = truth()["means"]
    for cell in CELLS:
        check(means.get(cell), want[cell], f"means.{cell}")


def test_did_recomputed():
    data, want = doc(), truth()
    check(data.get("naive_change"), want["naive_change"], "naive_change")
    check(data.get("control_change"), want["control_change"], "control_change")
    check(data.get("did"), want["did"], "did")
    check(data.get("did_pct"), want["did_pct"], "did_pct", TOL_PCT)


def test_pre_gap_recomputed():
    gap = doc().get("pre_gap")
    assert isinstance(gap, dict), "`pre_gap` phải là mapping {early, late}"
    want = truth()["pre_gap"]
    check(gap.get("early"), want["early"], "pre_gap.early")
    check(gap.get("late"), want["late"], "pre_gap.late")


def test_naive_flag():
    flag = doc().get("naive_overstates")
    assert isinstance(flag, bool), "`naive_overstates` phải là true hoặc false"
    want = truth()
    assert flag is (want["naive_change"] < want["did"]), "`naive_overstates` chưa đúng định nghĩa trong README"


def test_impact_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("impact.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân impact.md dưới {MIN_BODY} ký tự: chưa viết")
    need = rubric.pass_score + 2 if use_solution() else None
    outcome = fdesoft.judge_until(text, rubric, model=model, need=need)
    print(outcome.report())
    assert outcome.passed, f"Judge chưa cho đạt (luật chấm lại: đạt ngay lần đầu, hoặc 2 trên 3 lần):\n{outcome.report()}"


def test_impact_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    outcome = fdesoft.judge_until(fdesoft.body(CONTROL), rubric, model=model)
    print(outcome.report())
    assert not outcome.exhausted, f"Hết ngân sách thời gian, chưa kết luận được đối chứng:\n{outcome.report()}"
    assert not outcome.passed, f"Bản mơ hồ vẫn đạt theo luật chấm lại:\n{outcome.report()}"
