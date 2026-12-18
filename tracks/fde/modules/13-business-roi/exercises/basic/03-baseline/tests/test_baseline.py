import random
from pathlib import Path

import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
LOG = HERE / "fixtures" / "review-log.csv"
CASES = yaml.safe_load((HERE / "fixtures" / "cases.yaml").read_text(encoding="utf-8"))
KEYS = {"n_raw", "invalid", "outliers", "n_used", "mean", "median", "sd", "ci_low", "ci_high", "required_n", "by_type"}
TOL = 1e-6


def mod():
    return ex.module("baseline.py")


def row(ident: str, kind: str, minutes) -> dict:
    return {"contract_id": ident, "reviewer": "x", "contract_type": kind, "pages": "5", "minutes": str(minutes),
            "week": "1"}


def test_log_summary():
    module = mod()
    got = module.summarize(module.read_log(LOG))
    want = CASES["log"]
    assert set(got) == KEYS, f"summarize phải trả đúng các khoá {sorted(KEYS)}, đang có {sorted(got)}"
    assert got["n_raw"] == want["n_raw"], "n_raw là số dòng của log"
    assert got["invalid"] == want["invalid"], "`invalid`: dòng ghi dưới 10 phút, theo thứ tự trong CSV"
    assert got["outliers"] == want["outliers"], "`outliers`: theo quy tắc Tukey từng loại hợp đồng, thứ tự trong CSV"
    assert got["n_used"] == want["n_used"]
    for key in ("mean", "median", "sd"):
        assert got[key] == pytest.approx(want[key], abs=TOL), f"{key} chưa đúng quy tắc README"
    for key in ("ci_low", "ci_high"):
        assert got[key] == pytest.approx(want[key], abs=TOL), f"{key}: bootstrap chưa đúng quy tắc README (seed, thứ tự)"
    assert got["required_n"] == want["required_n"], "required_n chưa đúng công thức README"
    assert set(got["by_type"]) == set(want["by_type"]), "by_type có đúng các loại hợp đồng còn lại"
    for kind, stats in want["by_type"].items():
        assert got["by_type"][kind]["n"] == stats["n"], f"by_type.{kind}.n"
        assert got["by_type"][kind]["mean"] == pytest.approx(stats["mean"], abs=TOL), f"by_type.{kind}.mean"


@pytest.mark.parametrize("case", CASES["tukey"], ids=[c["name"] for c in CASES["tukey"]])
def test_tukey_outliers(case):
    args = (case["values"], case["k"]) if "k" in case else (case["values"],)
    assert list(mod().tukey_outliers(*args)) == case["expected"], f"{case['name']}: chỉ số ngoại lai chưa đúng quy tắc"


@pytest.mark.parametrize("case", CASES["bootstrap"], ids=[c["name"] for c in CASES["bootstrap"]])
def test_bootstrap_ci(case):
    low, high = mod().bootstrap_ci(case["values"], seed=case["seed"], n_boot=case["n_boot"], level=case["level"])
    assert low == pytest.approx(case["expected"][0], abs=TOL) and high == pytest.approx(case["expected"][1], abs=TOL), \
        f"{case['name']}: khoảng bootstrap chưa đúng quy tắc README"


@pytest.mark.parametrize("seed", range(10))
def test_bootstrap_properties(seed):
    rng = random.Random(seed)
    values = [rng.uniform(20, 200) for _ in range(rng.randint(8, 40))]
    module = mod()
    a = module.bootstrap_ci(values, seed=seed, n_boot=2000)
    assert a == module.bootstrap_ci(values, seed=seed, n_boot=2000), "cùng seed phải ra cùng khoảng"
    assert a[0] <= sum(values) / len(values) <= a[1], "khoảng bootstrap của trung bình phải chứa trung bình mẫu"
    wide = module.bootstrap_ci(values, seed=seed, n_boot=2000, level=0.99)
    narrow = module.bootstrap_ci(values, seed=seed, n_boot=2000, level=0.8)
    assert wide[0] <= a[0] <= narrow[0] and narrow[1] <= a[1] <= wide[1], "mức tin cậy cao hơn thì khoảng rộng hơn"
    assert module.bootstrap_ci([42.0] * 5, seed=seed, n_boot=100) == (42.0, 42.0), "giá trị bằng nhau thì khoảng là một điểm"


@pytest.mark.parametrize("sd, margin, want", [(10, 2, 97), (0, 5, 0), (44.5, 5, 305), (30, 10, 35), (7, 7, 4)])
def test_required_n(sd, margin, want):
    assert mod().required_n(sd, margin) == want, f"required_n(sd={sd}, margin={margin}) chưa đúng công thức README"


def test_required_n_z():
    assert mod().required_n(10, 2, z=2.576) == 166, "z truyền vào phải được dùng"
    with pytest.raises(ValueError):
        mod().required_n(10, 0)


def test_outliers_are_per_type():
    rows = [row(f"A{i}", "tai-bao-hiem", m) for i, m in enumerate([150, 200, 260, 330, 400])]
    rows += [row(f"B{i}", "lao-dong", m) for i, m in enumerate([40, 41, 42, 43, 44, 45, 46])]
    got = mod().summarize(rows, n_boot=200)
    assert got["outliers"] == [], "400 phút là bình thường với loại tai-bao-hiem; fences tính riêng từng loại"
    rows.append(row("B9", "lao-dong", 150))
    assert mod().summarize(rows, n_boot=200)["outliers"] == ["B9"], "150 phút là ngoại lai với loại lao-dong"


def test_small_group_not_fenced():
    rows = [row("C1", "mua-sam", 20), row("C2", "mua-sam", 900), row("C3", "mua-sam", 25)]
    rows += [row(f"D{i}", "dai-ly", 60 + i) for i in range(5)]
    got = mod().summarize(rows, n_boot=200)
    assert got["outliers"] == [], "loại có dưới 4 dòng thì không tính hàng rào"
    assert got["n_used"] == 8


def test_invalid_before_fences():
    rows = [row(f"E{i}", "dai-ly", m) for i, m in enumerate([70, 72, 9.5, 75, 71, 74, 10])]
    got = mod().summarize(rows, n_boot=200)
    assert got["invalid"] == ["E2"], "dưới 10 phút là ghi lỗi; đúng 10 phút thì không phải ghi lỗi"
    assert got["n_raw"] == 7 and got["n_used"] + len(got["invalid"]) + len(got["outliers"]) == 7


def test_order_matters_for_bootstrap():
    module = mod()
    rows = module.read_log(LOG)
    a = module.summarize(rows)
    b = module.summarize(list(reversed(rows)))
    assert a["mean"] == pytest.approx(b["mean"], abs=TOL), "trung bình không phụ thuộc thứ tự"
    assert (a["ci_low"], a["ci_high"]) != (b["ci_low"], b["ci_high"]), \
        "bootstrap lấy giá trị theo thứ tự CSV; đảo thứ tự dòng phải đổi khoảng (seed gắn với vị trí)"


@pytest.mark.parametrize("bad", [
    [row("F1", "dai-ly", "abc"), row("F2", "dai-ly", 60)],
    [row("F1", "dai-ly", ""), row("F2", "dai-ly", 60)],
    [row("F1", "", 60), row("F2", "dai-ly", 60)],
    [row("", "dai-ly", 60), row("F2", "dai-ly", 60)],
    [row("F1", "dai-ly", "nan"), row("F2", "dai-ly", 60)],
    [row("F1", "dai-ly", 60)],
], ids=["chu", "rong", "thieu-loai", "thieu-id", "nan", "mot-dong"])
def test_invalid_rows_rejected(bad):
    with pytest.raises(ValueError) as info:
        mod().summarize(bad, n_boot=50)
    if bad[0]["contract_id"] and bad[0]["contract_type"] and len(bad) > 1:
        assert "F1" in str(info.value), "thông báo lỗi nêu contract_id của dòng sai"
