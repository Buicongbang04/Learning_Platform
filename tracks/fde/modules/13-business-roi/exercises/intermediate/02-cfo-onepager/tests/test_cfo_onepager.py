import datetime as dt
import math
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
FACTS = yaml.safe_load((HERE / "fixtures" / "facts.yaml").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "02-cfo-onepager"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "cfo-onepager-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
FIXED = ("hourly_cost", "cost_per_error", "hardware_cost", "hardware_life_years", "operations_per_year",
         "support_per_year", "discount_rate", "years")
REL = 0.005
MIN_BODY = 400


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("cfo-onepager.md"))


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def near(value, want: float) -> bool:
    return number(value) and abs(value - want) <= max(REL * abs(want), 1.0)


def hours(minutes: float) -> float:
    return FACTS["contracts_per_year"] * minutes / 60


def recompute(inputs, where: str) -> dict:
    try:
        return fdesoft.roi(inputs)
    except fdesoft.ROIError as error:
        problem = str(error)
    pytest.fail(f"{where}: không tính được theo công thức của bài basic 01: {problem}", pytrace=False)


def inputs() -> dict:
    data = doc().get("inputs")
    assert isinstance(data, dict), "`inputs` phải là mapping 10 khoá của bài basic 01"
    return data


def compare(given, want: dict, keys, where: str) -> None:
    assert isinstance(given, dict), f"`{where}` phải là mapping"
    for key in keys:
        value = given.get(key)
        if want[key] is None:
            assert value is None, f"`{where}.{key}`: theo công thức thì không hoàn vốn, ghi null"
            continue
        assert number(value), f"`{where}.{key}` phải là số"
        assert near(value, want[key]), (f"`{where}.{key}` lệch quá 0,5% so với số bộ chấm tính lại bằng công thức của "
                                        f"bài basic 01")


def test_inputs_from_facts():
    data = inputs()
    for key in FIXED:
        assert data.get(key) == FACTS[key], f"`inputs.{key}` phải lấy đúng số trong facts.yaml"
    low, high = hours(FACTS["minutes_saved_per_contract"]["ci_low"]), hours(FACTS["minutes_saved_per_contract"]["ci_high"])
    value = data.get("hours_saved_per_year")
    assert number(value) and low * (1 - REL) <= value <= high * (1 + REL), \
        "`inputs.hours_saved_per_year` phải là số hợp đồng mỗi năm × phút tiết kiệm (trong khoảng đo được) / 60"
    errors = FACTS["errors_avoided_per_year"]
    value = data.get("errors_avoided_per_year")
    assert number(value) and errors["low"] <= value <= errors["high"], \
        "`inputs.errors_avoided_per_year` phải nằm trong khoảng lỗi tránh được của facts.yaml"


def test_outputs_recomputed():
    want = recompute(inputs(), "inputs")
    compare(doc().get("outputs"), want, fdesoft.ROI_OUTPUTS, "outputs")


def test_downside_recomputed():
    data = doc()
    down = data.get("downside")
    assert isinstance(down, dict), "`downside` phải là mapping {hours_saved_per_year, errors_avoided_per_year, npv, payback_months}"
    assert near(down.get("hours_saved_per_year"), hours(FACTS["minutes_saved_per_contract"]["ci_low"])), \
        "`downside.hours_saved_per_year` dùng cận dưới của phút tiết kiệm"
    assert down.get("errors_avoided_per_year") == FACTS["errors_avoided_per_year"]["low"], \
        "`downside.errors_avoided_per_year` dùng cận dưới của lỗi tránh được"
    case = dict(inputs(), hours_saved_per_year=down["hours_saved_per_year"],
                errors_avoided_per_year=down["errors_avoided_per_year"])
    compare(down, recompute(case, "downside"), ("npv", "payback_months"), "downside")


def test_decision():
    decision = doc().get("decision")
    assert isinstance(decision, dict), "`decision` phải là mapping {owner, due, amount}"
    owners = yaml.safe_load(KEY.read_text(encoding="utf-8"))["owners"]
    owner = decision.get("owner")
    assert isinstance(owner, str) and any(fdesoft.fold(o) in fdesoft.fold(owner) for o in owners), \
        "`decision.owner` phải là người có quyền duyệt khoản chi này theo quy định trong situation.md"
    due = decision.get("due")
    if isinstance(due, str):
        try:
            due = dt.date.fromisoformat(due)
        except ValueError:
            pytest.fail("`decision.due` phải là ngày YYYY-MM-DD")
    assert isinstance(due, dt.date), "`decision.due` phải là ngày YYYY-MM-DD"
    assert FACTS["as_of"] < due <= FACTS["approval_meeting"], \
        "`decision.due` phải sau ngày nhận lời nhắn và không muộn hơn buổi duyệt gần nhất"
    assert decision.get("amount") == inputs().get("hardware_cost"), "`decision.amount` là khoản chi đầu tư xin duyệt"


def as_due(value) -> dt.date | None:
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return value if isinstance(value, dt.date) else None


def millions(value: float) -> str:
    return f"{round(abs(value) / 1_000_000):,}".replace(",", ".") + " triệu"


def missing_numbers(text: str, data: dict) -> list[str]:
    flat = " ".join(fdesoft.normalize_document(text).split())
    outputs, decision = data.get("outputs") or {}, data.get("decision") or {}
    wanted = {
        "tiền đầu tư (`inputs.hardware_cost`)": millions((data.get("inputs") or {}).get("hardware_cost") or 0),
        "NPV (`outputs.npv`)": millions(outputs.get("npv") or 0),
    }
    payback = outputs.get("payback_months")
    wanted["hoàn vốn (`outputs.payback_months`)"] = (
        "không hoàn vốn" if payback is None else f"{payback:.1f}".replace(".", ",") + " tháng")
    due = as_due(decision.get("due"))
    wanted["hạn duyệt (`decision.due`)"] = due.strftime("%d/%m/%Y") if due else "<ngày YYYY-MM-DD>"
    return [name for name, form in wanted.items() if form not in flat]


def test_body_states_key_numbers():
    data = doc()
    missing = missing_numbers(fdesoft.body(ex.path("cfo-onepager.md")), data)
    assert not missing, ("Phần thân chưa nêu các con số chính theo cách viết README quy định: " + ", ".join(missing))


def test_body_check_rejects_vague_control():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm trên bản đối chứng, chỉ chạy với SOLUTION=1")
    data = fdesoft.frontmatter(SOLUTION / "cfo-onepager.md")
    assert len(missing_numbers(fdesoft.body(CONTROL), data)) == 4


def test_cfo_onepager_judge():
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("cfo-onepager.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân cfo-onepager.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, rubric)


def test_cfo_onepager_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
