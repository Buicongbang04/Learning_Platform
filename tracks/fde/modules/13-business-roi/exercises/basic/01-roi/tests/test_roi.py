import ast
import json
import random
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
CASES = yaml.safe_load((HERE / "fixtures" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
OUTPUTS = ("annual_benefit", "annual_cost", "annual_net", "payback_months", "npv")
REL, ABS = 1e-9, 1e-6
BASE = CASES[0]["inputs"]


def mod():
    return ex.module("roi.py")


def same(got, want) -> bool:
    if want is None or got is None:
        return got is None and want is None
    return got == pytest.approx(want, rel=REL, abs=ABS)


def random_inputs(seed: int) -> dict:
    rng = random.Random(seed)
    life = rng.randint(1, 10)
    return {
        "hours_saved_per_year": rng.choice([0, 150, 800, 2400.5, 6000]),
        "hourly_cost": rng.choice([0, 25, 180000, 420000]),
        "errors_avoided_per_year": rng.choice([0, 1, 4.5, 20]),
        "cost_per_error": rng.choice([0, 900, 15000000]),
        "hardware_cost": rng.choice([0, 12000, 350000000, 1.2e9]),
        "hardware_life_years": life,
        "operations_per_year": rng.choice([0, 3000, 45000000]),
        "support_per_year": rng.choice([0, 1500, 90000000]),
        "discount_rate": rng.choice([0, 0.05, 0.12, 0.3]),
        "years": rng.randint(1, life),
    }


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_roi_follows_formula(case):
    got = mod().roi(dict(case["inputs"]))
    assert set(got) == set(OUTPUTS), f"roi phải trả đúng các khoá {OUTPUTS}, đang có {sorted(got)}"
    for key in OUTPUTS:
        assert same(got[key], case["expected"][key]), \
            f"{case['name']}: {key} = {got[key]!r} chưa đúng công thức README"


@pytest.mark.parametrize("case", CASES[:4], ids=[c["name"] for c in CASES[:4]])
def test_parts_match_roi(case):
    module = mod()
    data = module.validate(dict(case["inputs"]))
    assert same(module.annual_benefit(data), case["expected"]["annual_benefit"]), "annual_benefit"
    assert same(module.annual_cost(data), case["expected"]["annual_cost"]), "annual_cost"
    assert same(module.payback_months(data), case["expected"]["payback_months"]), "payback_months"
    assert same(module.npv(data), case["expected"]["npv"]), "npv"


@pytest.mark.parametrize("seed", range(25))
def test_net_and_cost_identities(seed):
    inputs = random_inputs(seed)
    got = mod().roi(inputs)
    assert same(got["annual_net"], got["annual_benefit"] - got["annual_cost"]), "annual_net = annual_benefit − annual_cost"
    assert got["annual_cost"] >= inputs["operations_per_year"] + inputs["support_per_year"] - ABS


@pytest.mark.parametrize("seed", range(25))
@pytest.mark.parametrize("key", ["operations_per_year", "support_per_year", "hardware_cost"])
def test_higher_cost_lowers_npv(seed, key):
    inputs = random_inputs(seed)
    more = dict(inputs, **{key: inputs[key] + 1000})
    low, high = mod().roi(inputs), mod().roi(more)
    assert high["npv"] < low["npv"], f"tăng {key} thì NPV phải giảm"
    assert high["annual_cost"] > low["annual_cost"], f"tăng {key} thì annual_cost phải tăng"
    if low["payback_months"] is not None and high["payback_months"] is not None:
        assert high["payback_months"] >= low["payback_months"] - ABS, f"tăng {key} thì hoàn vốn không được sớm hơn"


@pytest.mark.parametrize("seed", range(25))
def test_more_hours_saved_raises_npv(seed):
    inputs = dict(random_inputs(seed), hourly_cost=200)
    more = dict(inputs, hours_saved_per_year=inputs["hours_saved_per_year"] + 10)
    assert mod().roi(more)["npv"] > mod().roi(inputs)["npv"], "tăng giờ tiết kiệm (giá giờ > 0) thì NPV phải tăng"


@pytest.mark.parametrize("seed", range(25))
def test_zero_benefit_never_pays_back(seed):
    inputs = dict(random_inputs(seed), hours_saved_per_year=0, errors_avoided_per_year=0)
    got = mod().roi(inputs)
    assert got["payback_months"] is None, "không có lợi ích thì không hoàn vốn: payback_months là None"
    rate = inputs["discount_rate"]
    running = inputs["operations_per_year"] + inputs["support_per_year"]
    want = -inputs["hardware_cost"] - sum(running / (1 + rate) ** t for t in range(1, inputs["years"] + 1))
    assert same(got["npv"], want), "không có lợi ích thì NPV là −(phần cứng + chi phí chạy đã chiết khấu)"
    assert got["annual_benefit"] == 0


@pytest.mark.parametrize("seed", range(25))
def test_zero_rate_npv_matches_payback(seed):
    inputs = dict(random_inputs(seed), discount_rate=0)
    got = mod().roi(inputs)
    payback = got["payback_months"]
    if got["npv"] > ABS:
        assert payback is not None and payback < 12 * inputs["years"], \
            "lãi suất 0 và NPV > 0 thì phải hoàn vốn trong thời gian mô hình"
    if payback is not None and payback < 12 * inputs["years"] - 1e-6:
        assert got["npv"] > 0, "lãi suất 0 và hoàn vốn trước khi hết thời gian mô hình thì NPV phải > 0"


@pytest.mark.parametrize("seed", range(25))
def test_higher_rate_lowers_positive_npv(seed):
    inputs = dict(random_inputs(seed), hours_saved_per_year=5000, hourly_cost=400, operations_per_year=100,
                  support_per_year=100, discount_rate=0.05)
    more = dict(inputs, discount_rate=0.2)
    assert mod().roi(more)["npv"] < mod().roi(inputs)["npv"], "dòng tiền dương thì lãi suất cao hơn làm NPV giảm"


def test_payback_edges():
    module = mod()
    even = dict(BASE, hours_saved_per_year=0, errors_avoided_per_year=0, operations_per_year=0, support_per_year=0)
    assert module.roi(even)["payback_months"] is None, "dòng tiền ròng bằng 0 thì payback_months là None"
    free = dict(BASE, hardware_cost=0)
    assert module.roi(free)["payback_months"] == 0, "không có tiền phần cứng và dòng tiền dương thì hoàn vốn ngay: 0"


def test_does_not_mutate_inputs():
    inputs = dict(BASE)
    mod().roi(inputs)
    assert inputs == BASE, "roi không được sửa mapping đầu vào"


BAD = {
    "khong-phai-mapping": [1, 2, 3],
    "thieu-khoa": {k: v for k, v in BASE.items() if k != "hourly_cost"},
    "khoa-la": dict(BASE, hourly_rate=1),
    "so-am": dict(BASE, support_per_year=-1),
    "bool": dict(BASE, hardware_cost=True),
    "chuoi": dict(BASE, hours_saved_per_year="2000"),
    "nan": dict(BASE, operations_per_year=float("nan")),
    "vo-cuc": dict(BASE, cost_per_error=float("inf")),
    "chiet-khau-1": dict(BASE, discount_rate=1),
    "chiet-khau-phan-tram": dict(BASE, discount_rate=12),
    "nam-0": dict(BASE, years=0),
    "nam-thuc": dict(BASE, years=3.0),
    "nam-qua-10": dict(BASE, years=11, hardware_life_years=11),
    "nam-qua-doi-may": dict(BASE, years=4, hardware_life_years=3),
    "doi-may-bool": dict(BASE, hardware_life_years=True),
}
NAMED = {"thieu-khoa": "hourly_cost", "khoa-la": "hourly_rate", "so-am": "support_per_year", "chuoi":
         "hours_saved_per_year", "chiet-khau-1": "discount_rate", "nam-0": "years"}


@pytest.mark.parametrize("name", BAD)
def test_invalid_input_rejected(name):
    module = mod()
    with pytest.raises(ValueError) as info:
        module.roi(BAD[name])
    assert isinstance(info.value, module.InputError), "đầu vào sai phải là InputError (lớp con của ValueError)"
    if name in NAMED:
        assert NAMED[name] in str(info.value), f"thông báo lỗi phải nêu tên khoá {NAMED[name]}"


def test_cli_prints_json(tmp_path):
    case = CASES[0]
    source = tmp_path / "inputs.yaml"
    source.write_text(yaml.safe_dump({"inputs": case["inputs"]}), encoding="utf-8")
    run = subprocess.run([sys.executable, str(ex.path("roi.py")), str(source)], capture_output=True, text=True,
                         timeout=60)
    assert run.returncode == 0, f"CLI thoát {run.returncode}: {run.stderr[-500:]}"
    out = json.loads(run.stdout)
    for key in OUTPUTS:
        assert out[key] == pytest.approx(case["expected"][key], abs=0.006), f"CLI in {key} làm tròn 2 chữ số"


def test_cli_reports_bad_input(tmp_path):
    source = tmp_path / "inputs.yaml"
    source.write_text(yaml.safe_dump(dict(BASE, years=0)), encoding="utf-8")
    run = subprocess.run([sys.executable, str(ex.path("roi.py")), str(source)], capture_output=True, text=True,
                         timeout=60)
    assert run.returncode == 1, "đầu vào sai thì CLI thoát 1"
    assert "years" in run.stderr and "Traceback" not in run.stderr, "CLI in một dòng lỗi nêu tên khoá, không traceback"


def test_does_not_use_grader_helper():
    source = ex.path("roi.py").read_text(encoding="utf-8")
    if "NotImplementedError" in source:
        pytest.skip("roi.py còn TODO; kiểm này chạy khi bạn đã viết xong các hàm")
    used = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            used += [a.name for a in node.names if a.name.split(".")[0] == "fdesoft"]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "fdesoft":
            used.append(node.module)
        elif isinstance(node, ast.Name) and node.id == "fdesoft":
            used.append(node.id)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and "fdesoft" in node.value:
            used.append(repr(node.value))
    assert not used, f"roi.py không được dùng bộ chấm `fdesoft` (thấy {used[0]}); tự viết công thức"
