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


@pytest.mark.parametrize(("daily", "queries", "want"), [
    pytest.param([1, 2], [], [], id="khong-cau-hoi"),
    pytest.param([9], [(0, 0)], [9], id="mot-ngay"),
    pytest.param([5, -2, 7, 1], [(0, 3), (1, 2), (3, 3)], [11, 5, 1], id="vi-du-de-bai"),
    pytest.param([4, 4, 4], [(0, 2)], [12], id="ca-day"),
    pytest.param([3, 1, 4, 1, 5], [(2, 2), (4, 4), (0, 0)], [4, 5, 3], id="lo-bang-hi"),
    pytest.param([-5, -5, 10], [(0, 1), (0, 2)], [-10, 0], id="so-am"),
    pytest.param([1, 2, 3], [(0, 1), (0, 1), (0, 1)], [3, 3, 3], id="cau-hoi-lap"),
])
def test_cases(daily, queries, want):
    assert fdedsa.call(sol().range_totals, daily, queries) == want


@pytest.mark.parametrize(("daily", "queries"), [
    pytest.param([1, 2, 3], [(-1, 1)], id="lo-am"),
    pytest.param([1, 2, 3], [(0, 3)], id="hi-qua-cuoi"),
    pytest.param([1, 2, 3], [(2, 1)], id="lo-lon-hon-hi"),
    pytest.param([], [(0, 0)], id="day-rong"),
])
def test_invalid_query(daily, queries):
    with pytest.raises(ValueError):
        fdedsa.call(sol().range_totals, daily, queries)


def test_random_against_brute_force():
    rng = random.Random(1507)
    cases = []
    for _ in range(300):
        daily = [rng.randint(-50, 50) for _ in range(rng.randint(1, 25))]
        queries = [tuple(sorted(rng.randrange(len(daily)) for _ in range(2))) for _ in range(rng.randint(0, 10))]
        cases.append((daily, queries))
    got = fdedsa.call(each, sol().range_totals, cases)
    for (daily, queries), answer in zip(cases, got):
        assert answer == [sum(daily[lo:hi + 1]) for lo, hi in queries], f"daily={daily}, queries={queries}"


def make_input(n):
    rng = random.Random(n)
    daily = [rng.randint(-1000, 50_000) for _ in range(n)]
    queries = [(rng.randrange(n // 3), rng.randrange(2 * n // 3, n)) for _ in range(n)]
    return daily, queries


def test_perf():
    p = PERF["range_totals"]
    daily, queries = make_input(p["n"])
    lo, hi = queries[-1]
    fdedsa.check_perf(sol().range_totals, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: len(got) == p["n"] and got[-1] == sum(daily[lo:hi + 1]))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["range_totals"]
    fdedsa.expect_rejected(ex.module("naive.py").range_totals, make_input, units=p["units"], n=p["n"])
