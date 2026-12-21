import random
from itertools import combinations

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


def brute(values):
    return sorted({tuple(sorted(c)) for c in combinations(values, 3) if sum(c) == 0})


@pytest.mark.parametrize(("values", "want"), [
    pytest.param([], [], id="rong"),
    pytest.param([0, 0], [], id="it-hon-ba"),
    pytest.param([0, 0, 1], [], id="hai-so-0"),
    pytest.param([0, 0, 0, 0], [(0, 0, 0)], id="ba-so-0"),
    pytest.param([1, 2, 3], [], id="toan-duong"),
    pytest.param([-1, 0, 1, 2, -1, -4], [(-1, -1, 2), (-1, 0, 1)], id="vi-du-de-bai"),
    pytest.param([-2, -2, 1, 1, 1, 4, 4], [(-2, -2, 4), (-2, 1, 1)], id="trung-nhieu"),
    pytest.param([-5, 3, 3, 2, -1], [(-5, 2, 3)], id="mot-bo"),
])
def test_cases(values, want):
    assert fdedsa.call(sol().zero_triples, values) == want


def test_random_against_brute_force():
    rng = random.Random(1515)
    cases = [([rng.randint(-8, 8) for _ in range(rng.randint(0, 25))],) for _ in range(200)]
    got = fdedsa.call(each, sol().zero_triples, cases)
    for (values,), answer in zip(cases, got):
        assert [tuple(t) for t in answer] == brute(values), f"values={values}"


def make_input(n):
    rng = random.Random(n)
    return ([6 * rng.randrange(-10**6, 10**6) + 1 for _ in range(n - 3)] + [-4, 2, 2],)


def test_perf():
    p = PERF["zero_triples"]
    fdedsa.check_perf(sol().zero_triples, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: [tuple(t) for t in got] == [(-4, 2, 2)])


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["zero_triples"]
    fdedsa.expect_rejected(ex.module("naive.py").zero_triples, make_input, units=p["units"], n=p["n"])
