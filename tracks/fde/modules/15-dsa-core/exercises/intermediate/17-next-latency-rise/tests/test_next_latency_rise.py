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


def brute(latencies):
    return [next((d for d in range(1, len(latencies) - i) if latencies[i + d] > v), 0) for i, v in enumerate(latencies)]


@pytest.mark.parametrize(("latencies", "want"), [
    pytest.param([], [], id="rong"),
    pytest.param([50], [0], id="mot-phan-tu"),
    pytest.param([1, 2, 3], [1, 1, 0], id="tang-dan"),
    pytest.param([3, 2, 1], [0, 0, 0], id="giam-dan"),
    pytest.param([5, 5, 5], [0, 0, 0], id="bang-nhau"),
    pytest.param([4, 4, 2, 4, 6], [4, 3, 1, 1, 0], id="bang-nhau-xen-giua"),
    pytest.param([73, 74, 75, 71, 69, 72, 76, 73], [1, 1, 4, 2, 1, 1, 0, 0], id="vi-du-de-bai"),
])
def test_cases(latencies, want):
    assert fdedsa.call(sol().next_rise, latencies) == want


def test_random_against_brute_force():
    rng = random.Random(1517)
    cases = [([rng.randint(0, 6) for _ in range(rng.randint(0, 30))],) for _ in range(300)]
    got = fdedsa.call(each, sol().next_rise, cases)
    for (latencies,), answer in zip(cases, got):
        assert answer == brute(latencies), f"latencies={latencies}"


def make_input(n):
    return (list(range(n - 1, 0, -1)) + [n],)


def test_perf():
    p = PERF["next_rise"]
    n = p["n"]
    fdedsa.check_perf(sol().next_rise, make_input, units=p["units"], n=n, complexity=p["complexity"],
                      verify=lambda got: got[0] == n - 1 and got[n // 2] == n - 1 - n // 2 and got[-1] == 0)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["next_rise"]
    fdedsa.expect_rejected(ex.module("naive.py").next_rise, make_input, units=p["units"], n=p["n"])
