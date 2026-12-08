import copy
import random
from pathlib import Path

import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
PRICES = yaml.safe_load((HERE / "fixtures" / "prices.yaml").read_text(encoding="utf-8"))
CASES = yaml.safe_load((HERE / "fixtures" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
USAGE = {"hours_per_month": 220, "storage_gb": 500, "egress_gb_per_month": 200}
REL, ABS = 1e-9, 1e-6


def mod():
    return ex.module("tco.py")


def sheet(over: dict | None = None) -> dict:
    data = copy.deepcopy(PRICES)
    for key, value in (over or {}).items():
        if isinstance(value, dict):
            data[key].update(value)
        else:
            data[key] = value
    return data


def close(got, want) -> bool:
    return got == pytest.approx(want, rel=REL, abs=ABS)


def test_price_sheet_states_date_and_source():
    assert PRICES["as_of"] and "hư cấu" in PRICES["source"].lower(), "bảng giá ghi ngày lấy giá và nguồn"
    mod().validate(sheet(), USAGE, 3)


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_compare_follows_formula(case):
    got = mod().compare(sheet(case["prices"]), dict(case["usage"]), case["years"])
    want = case["expected"]
    assert close(got["onprem"], want["onprem"]), f"{case['name']}: TCO on-prem chưa đúng công thức README"
    assert close(got["cloud"], want["cloud"]), f"{case['name']}: TCO cloud chưa đúng công thức README"
    assert got["cheaper"] == want["cheaper"], f"{case['name']}: `cheaper` sai"
    assert close(got["saving"], abs(want["onprem"] - want["cloud"])), f"{case['name']}: `saving` = |on-prem − cloud|"
    if want["breakeven_hours"] is None:
        assert got["breakeven_hours"] is None, f"{case['name']}: giá giờ cloud bằng 0 thì `breakeven_hours` là None"
    else:
        assert got["breakeven_hours"] is not None and close(got["breakeven_hours"], want["breakeven_hours"]), \
            f"{case['name']}: `breakeven_hours` chưa đúng công thức README (không cắt về 0–730)"


@pytest.mark.parametrize("case", CASES[:3], ids=[c["name"] for c in CASES[:3]])
def test_parts(case):
    module = mod()
    prices, usage = sheet(case["prices"]), dict(case["usage"])
    a, b = module.onprem(prices, usage, case["years"]), module.cloud(prices, usage, case["years"])
    assert set(a) == set(b) == {"capex", "opex_per_year", "total"}, "onprem/cloud trả {capex, opex_per_year, total}"
    assert close(a["total"], a["capex"] + case["years"] * a["opex_per_year"]), "total = capex + years × opex_per_year"
    assert b["capex"] == 0 and close(b["total"], case["years"] * b["opex_per_year"]), "cloud không có capex"
    assert close(a["total"], case["expected"]["onprem"]) and close(b["total"], case["expected"]["cloud"])


@pytest.mark.parametrize("seed", range(20))
def test_usage_moves_only_cloud(seed):
    rng = random.Random(seed)
    usage = {"hours_per_month": rng.uniform(0, 600), "storage_gb": rng.uniform(0, 5000),
             "egress_gb_per_month": rng.uniform(0, 1000)}
    more = dict(usage, hours_per_month=usage["hours_per_month"] + 50)
    module = mod()
    assert close(module.onprem(sheet(), usage)["total"], module.onprem(sheet(), more)["total"]), \
        "TCO on-prem không đổi theo giờ chạy (máy chạy 24/7)"
    assert module.cloud(sheet(), more)["total"] > module.cloud(sheet(), usage)["total"], \
        "chạy nhiều giờ hơn thì TCO cloud tăng"


def test_breakeven_is_where_totals_meet():
    module = mod()
    checked = 0
    for years in range(1, 11):
        hours = module.compare(sheet(), USAGE, years)["breakeven_hours"]
        if not 0 <= hours <= 720:
            continue
        checked += 1
        at = module.compare(sheet(), dict(USAGE, hours_per_month=hours), years)
        assert at["onprem"] == pytest.approx(at["cloud"], rel=1e-9), f"{years} năm: ở `breakeven_hours`, hai TCO bằng nhau"
        above = module.compare(sheet(), dict(USAGE, hours_per_month=hours + 10), years)
        assert above["cheaper"] == "onprem", f"{years} năm: chạy nhiều giờ hơn điểm hoà vốn thì on-prem rẻ hơn"
        below = module.compare(sheet(), dict(USAGE, hours_per_month=max(0, hours - 10)), years)
        assert below["cheaper"] == "cloud", f"{years} năm: chạy ít giờ hơn điểm hoà vốn thì cloud rẻ hơn"
    assert checked >= 5, "breakeven_hours phải nằm trong 0–720 giờ với phần lớn số năm của bảng giá này"


def test_equal_is_reported():
    module = mod()
    hours = module.compare(sheet(), USAGE, 3)["breakeven_hours"]
    assert module.compare(sheet(), dict(USAGE, hours_per_month=hours), 3)["cheaper"] == "equal", \
        "lệch ≤ 1e-6 thì `cheaper` là \"equal\""


def test_more_years_favour_onprem():
    module = mod()
    usage = dict(USAGE, hours_per_month=400)
    gaps = [module.compare(sheet(), usage, y)["cloud"] - module.compare(sheet(), usage, y)["onprem"] for y in range(1, 11)]
    assert all(b > a for a, b in zip(gaps, gaps[1:])), \
        "với bảng giá này, mỗi năm thêm làm cloud đắt hơn on-prem thêm một khoản (capex chỉ trả một lần)"


BAD = {
    "thieu-ngay": ({"as_of": None}, USAGE, 3),
    "ngay-sai": ({"as_of": "30/11/2026"}, USAGE, 3),
    "thieu-nguon": ({"source": " "}, USAGE, 3),
    "gia-am": ({"onprem": {"server": -1}}, USAGE, 3),
    "gia-chuoi": ({"cloud": {"instance_per_hour": "2.4"}}, USAGE, 3),
    "gia-bool": ({"cloud": {"egress_per_gb": True}}, USAGE, 3),
    "gpu-thuc": ({"onprem": {"gpu_count": 1.5}}, USAGE, 3),
    "bao-tri-phan-tram": ({"onprem": {"maintenance_rate": 12}}, USAGE, 3),
    "pue-nho": ({"onprem": {"pue": 0.9}}, USAGE, 3),
    "gio-qua-thang": ({}, dict(USAGE, hours_per_month=731), 3),
    "usage-thieu": ({}, {"hours_per_month": 100, "storage_gb": 1}, 3),
    "usage-thua": ({}, dict(USAGE, users=300), 3),
    "nam-0": ({}, USAGE, 0),
    "nam-thuc": ({}, USAGE, 3.0),
}


@pytest.mark.parametrize("name", BAD)
def test_invalid_input_rejected(name):
    over, usage, years = BAD[name]
    module = mod()
    with pytest.raises(ValueError) as info:
        module.compare(sheet(over), dict(usage), years)
    assert isinstance(info.value, module.PriceError), "đầu vào sai phải là PriceError (lớp con của ValueError)"


def test_unknown_price_key_rejected():
    module = mod()
    bad = sheet()
    bad["cloud"]["gpu_per_hour"] = 1
    with pytest.raises(module.PriceError) as info:
        module.compare(bad, USAGE, 3)
    assert "gpu_per_hour" in str(info.value), "thông báo nêu khoá lạ"
    missing = sheet()
    del missing["onprem"]["pue"]
    with pytest.raises(module.PriceError) as info:
        module.compare(missing, USAGE, 3)
    assert "pue" in str(info.value), "thông báo nêu khoá thiếu"
