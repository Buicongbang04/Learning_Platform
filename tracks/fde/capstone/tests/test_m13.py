"""M13: báo cáo ROI từ số đo thật của M05 và M09.

Chấm xác định trên frontmatter của `reports/roi.md` (đầu vào có nguồn, số M05/M09 chép đúng, kết quả và bảng độ nhạy
tính lại được bằng `fdesoft.roi`), rồi judge (chỉ tham khảo) trên phần thân."""

import math
import unicodedata
from pathlib import Path

import pytest

import fdesoft
from capstonekit import ROOT, lookup, need_files, number, repo_file, show
from testkit import use_solution

ROI = "reports/roi.md"
EVAL = "reports/eval-m09.md"
SIZING = "reports/sizing.md"
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
RUBRIC = CAPSTONE / "tests" / "rubrics" / "m13.yaml"
CONTROL = CAPSTONE / "solutions" / "m13-controls" / "roi-overclaim.md"
RAW = ("contracts_per_month", "minutes_saved_per_contract", "hourly_cost", "errors_avoided_per_year", "cost_per_error",
       "hardware_cost", "hardware_life_years", "operations_per_year", "support_per_year", "discount_rate", "years")
DERIVED_FROM = ("contracts_per_month", "minutes_saved_per_contract")
YEARS = 3
FROM_M09 = ("citation_precision", "clause_recall")
FROM_M05 = ("model", "tokens_per_s")
SENSITIVITY_KEYS = ("input", "low", "high", "npv_low", "npv_high")
RISING = {"contracts_per_month", "minutes_saved_per_contract", "hourly_cost", "errors_avoided_per_year",
          "cost_per_error"}
FALLING = {"hardware_cost", "operations_per_year", "support_per_year"}
ASSUMPTION = "giả định:"
MIN_ASSUMPTION = 20
MIN_ROWS = 2
TOLERANCE = 0.005
MONEY_FLOOR = 0.5
FLOOR = 0.01
MONEY = {"hourly_cost", "cost_per_error", "hardware_cost", "operations_per_year", "support_per_year"}
SWEEPABLE = RISING | FALLING | {"discount_rate"}
REPORTS = "reports"
MIN_BODY = 400


def report(capstone) -> dict:
    need_files(capstone, ROI)
    return fdesoft.frontmatter(capstone / ROI)


def mapping(data: dict, key: str, keys: tuple[str, ...]) -> dict:
    value = data.get(key)
    assert isinstance(value, dict), f"`{key}` phải là mapping có đúng các khoá {list(keys)}"
    missing = [k for k in keys if k not in value]
    extra = sorted((str(k) for k in value if k not in keys))
    assert not missing, f"`{key}` thiếu khoá: {missing}"
    assert not extra, f"`{key}` có khoá lạ: {extra}"
    return value


def raw_inputs(data: dict) -> dict:
    inputs = mapping(data, "inputs", RAW)
    for key in DERIVED_FROM:
        value = inputs[key]
        assert number(value) and value >= 0, f"inputs.{key} phải là số hữu hạn ≥ 0, đang là {show(value)}"
    years = inputs["years"]
    assert type(years) is int and years == YEARS, \
        f"inputs.years phải là số nguyên {YEARS} (NPV {YEARS} năm), đang là {show(years)}"
    return inputs


def derive(inputs: dict) -> dict:
    data = {key: value for key, value in inputs.items() if key not in DERIVED_FROM}
    data["hours_saved_per_year"] = inputs["contracts_per_month"] * 12 * inputs["minutes_saved_per_contract"] / 60
    return data


def compute(inputs: dict, where: str) -> dict:
    problem = None
    try:
        result = fdesoft.roi(derive(inputs))
    except (fdesoft.ROIError, OverflowError) as error:
        problem = str(error)
    if problem:
        pytest.fail(f"{where}: {problem}", pytrace=False)
    bad = [key for key, value in result.items() if value is not None and not math.isfinite(value)]
    if bad:
        pytest.fail(f"{where}: {', '.join(bad)} tính ra không hữu hạn (số đầu vào quá lớn)", pytrace=False)
    return result


def close(given, want: float, floor: float = MONEY_FLOOR) -> bool:
    return number(given) and abs(given - want) <= max(TOLERANCE * abs(want), floor)


def assumption(source: str) -> bool:
    return unicodedata.normalize("NFC", source).strip().lower().startswith(ASSUMPTION)


def test_m13_inputs_traceable(capstone):
    data = report(capstone)
    inputs = raw_inputs(data)
    sources = mapping(data, "sources", RAW)
    own = (capstone / ROI).resolve()
    for key in RAW:
        source, where = sources[key], f"sources.{key}"
        assert isinstance(source, str) and source.strip(), f"{where}: cần chuỗi `<tệp>#<khoá>` hoặc `{ASSUMPTION} …`"
        if assumption(source):
            reason = unicodedata.normalize("NFC", source).strip()[len(ASSUMPTION):].strip()
            assert len(reason) >= MIN_ASSUMPTION, \
                f"{where}: giả định cần ≥{MIN_ASSUMPTION} ký tự lý do hay nơi sẽ đo sau `{ASSUMPTION}`"
            continue
        assert source.count("#") == 1 and source.split("#")[1].strip(), \
            f"{where}: {show(source)} phải dạng <tệp trong repo>#<khoá frontmatter> hoặc bắt đầu bằng `{ASSUMPTION}`"
        rel, dotted = (part.strip() for part in source.split("#"))
        parts = Path(rel).parts
        assert len(parts) == 2 and parts[0] == REPORTS and rel.endswith(".md") and rel != ROI, \
            f"{where}: tệp nguồn phải là một báo cáo đo `reports/<tên>.md` (không phải {ROI}), đang là {show(rel)}"
        path = repo_file(capstone, rel, where)
        assert path.parent == (capstone / REPORTS).resolve() and path != own, \
            f"{where}: {rel} phải là tệp thật trong reports/, không phải liên kết tới tệp khác"
        value, ok = lookup(fdesoft.frontmatter(path), dotted)
        assert ok, f"{where}: frontmatter của {rel} không có khoá {dotted!r}"
        assert number(value), f"{where}: khoá {dotted!r} của {rel} phải là số, đang là {show(value)}"
        assert close(inputs[key], value, MONEY_FLOOR if key in MONEY else FLOOR), \
            f"inputs.{key} = {show(inputs[key])} khác {value} ở {source}"
    need_files(capstone, EVAL, SIZING)
    for key, rel, keys in (("from_m09", EVAL, FROM_M09), ("from_m05", SIZING, FROM_M05)):
        given, measured = mapping(data, key, keys), fdesoft.frontmatter(capstone / rel)
        for name in keys:
            assert name in measured, f"frontmatter của {rel} thiếu khoá `{name}` (chạy lại milestone tạo ra tệp này)"
            want = measured[name]
            if name == "model":
                assert isinstance(want, str), f"{rel}: `model` phải là chuỗi, đang là {show(want)}"
                assert isinstance(given[name], str), f"{key}.model phải là chuỗi, đang là {show(given[name])}"
                ok = given[name] == want
            else:
                assert number(want), f"{rel}: `{name}` phải là số đo, đang là {show(want)}"
                assert number(given[name]), f"{key}.{name} phải là số, đang là {show(given[name])}"
                ok = math.isclose(given[name], want, rel_tol=1e-9, abs_tol=1e-12)
            assert ok, f"{key}.{name} = {show(given[name])} phải bằng `{name}` trong {rel} ({show(want)})"


def test_m13_outputs_recomputed(capstone):
    data = report(capstone)
    want = compute(raw_inputs(data), "inputs")
    given = mapping(data, "outputs", fdesoft.ROI_OUTPUTS)
    for key in fdesoft.ROI_OUTPUTS:
        floor = FLOOR if key == "payback_months" else MONEY_FLOOR
        if want[key] is None:
            assert given[key] is None, f"outputs.{key} phải là null: dòng tiền ròng ≤ 0, không bao giờ hoàn vốn"
            continue
        assert close(given[key], want[key], floor), (
            f"outputs.{key} = {show(given[key])} lệch quá 0,5% so với {want[key]:.2f} tính lại từ inputs "
            "(công thức README module 13 basic 01, hours_saved_per_year theo đề m13)")


def test_m13_sensitivity_consistent(capstone):
    data = report(capstone)
    inputs = raw_inputs(data)
    sources = data.get("sources") if isinstance(data.get("sources"), dict) else {}
    compute(inputs, "inputs")
    rows = data.get("sensitivity")
    assert isinstance(rows, list) and len(rows) >= MIN_ROWS, f"`sensitivity` phải là danh sách ≥{MIN_ROWS} dòng"
    seen, assumed = set(), []
    for n, row in enumerate(rows, 1):
        where = f"sensitivity dòng {n}"
        assert isinstance(row, dict), f"{where} phải là mapping {list(SENSITIVITY_KEYS)}"
        extra = sorted(str(k) for k in row if k not in SENSITIVITY_KEYS)
        missing = [k for k in SENSITIVITY_KEYS if k not in row]
        assert not missing and not extra, f"{where}: thiếu {missing}, thừa {extra}; cần đúng {list(SENSITIVITY_KEYS)}"
        key = row["input"]
        assert isinstance(key, str) and key in RAW, \
            f"{where}: `input` {show(key)} phải là một khoá thô của inputs {list(RAW)}"
        assert key != "years", f"{where}: `years` cố định là {YEARS}, không đưa vào bảng độ nhạy"
        assert key not in seen, f"{where}: {key} đã có ở dòng trước, mỗi khoá một dòng"
        seen.add(key)
        low, high = row["low"], row["high"]
        assert number(low) and number(high) and low < high, f"{where}: `low`, `high` phải là số và low < high"
        assert low <= inputs[key] <= high, \
            f"{where}: giá trị gốc inputs.{key} = {show(inputs[key])} phải nằm trong [low, high] = [{low}, {high}]"
        npvs = []
        for side, value in (("low", low), ("high", high)):
            want = compute({**inputs, key: value}, f"{where}, {key} = {value}")["npv"]
            assert close(row[f"npv_{side}"], want), (
                f"{where}: npv_{side} = {show(row[f'npv_{side}'])} lệch quá 0,5% so với {want:.2f} tính lại khi chỉ đổi "
                f"{key} thành {value}")
            npvs.append(want)
        if key in SWEEPABLE and abs(npvs[1] - npvs[0]) > MONEY_FLOOR and isinstance(sources.get(key), str) \
                and assumption(sources[key]):
            assumed.append(key)
    assert assumed, (f"`sensitivity` cần ít nhất một dòng cho một input có nguồn `{ASSUMPTION} …` thuộc "
                     f"{sorted(SWEEPABLE)}, mà NPV tính lại ở low và high khác nhau")


def test_m13_judge(capstone):
    need_files(capstone, ROI)
    body = fdesoft.body(capstone / ROI)
    if len(fdesoft.normalize_document(body)) < MIN_BODY:
        pytest.fail(f"Phần thân {ROI} dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(body, fdesoft.Rubric.load(RUBRIC))


def test_m13_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
