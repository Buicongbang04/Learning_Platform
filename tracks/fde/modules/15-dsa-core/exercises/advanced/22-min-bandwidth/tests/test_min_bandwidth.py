import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def days_needed(sizes, quota):
    days, used = 1, 0
    for size in sizes:
        if used + size > quota:
            days, used = days + 1, 0
        used += size
    return days


def brute(sizes, days):
    if not sizes:
        return 0
    return next(q for q in range(max(sizes), sum(sizes) + 1) if days_needed(sizes, q) <= days)


@pytest.mark.parametrize(("sizes", "days", "want"), [
    pytest.param([], 3, 0, id="rong"),
    pytest.param([7], 1, 7, id="mot-bundle"),
    pytest.param([3, 9, 4], 5, 9, id="days-lon-hon-so-bundle"),
    pytest.param([3, 9, 4], 1, 16, id="days-1"),
    pytest.param([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5, 15, id="vi-du-de-bai"),
    pytest.param([1, 1, 50, 1, 1], 3, 50, id="bundle-lon-nhat-quyet-dinh"),
    pytest.param([4, 4, 4, 4], 3, 8, id="bang-nhau"),
    pytest.param([3, 2, 2, 4, 1, 4], 3, 6, id="dap-an-giua"),
])
def test_cases(sizes, days, want):
    assert fdedsa.call(sol().min_daily_quota, sizes, days) == want


@pytest.mark.parametrize(("sizes", "days"), [([3, 4], 0), ([3, 0, 4], 2), ([3, -1], 2)])
def test_invalid_input(sizes, days):
    with pytest.raises(ValueError):
        fdedsa.call(sol().min_daily_quota, sizes, days)


def test_random_against_brute_force():
    rng = random.Random(1522)
    cases = [([rng.randint(1, 30) for _ in range(rng.randint(0, 15))], rng.randint(1, 8)) for _ in range(300)]
    got = fdedsa.call(each, sol().min_daily_quota, cases)
    for (sizes, days), answer in zip(cases, got):
        assert answer == brute(sizes, days), f"sizes={sizes}, days={days}"


def make_input(n):
    rng = random.Random(n)
    return [rng.randint(1, 10**6) for _ in range(n)], 1000


def test_perf():
    p = PERF["min_daily_quota"]
    sizes, days = make_input(p["n"])

    def correct(quota):
        return days_needed(sizes, quota) <= days < days_needed(sizes, quota - 1)

    fdedsa.check_perf(sol().min_daily_quota, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=correct)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["min_daily_quota"]
    fdedsa.expect_rejected(ex.module("naive.py").min_daily_quota, make_input, units=p["units"], n=p["n"])
