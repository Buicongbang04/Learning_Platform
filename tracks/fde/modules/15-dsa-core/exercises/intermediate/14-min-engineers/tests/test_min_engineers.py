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


def brute(visits):
    hours = {h for s, e in visits for h in range(s, e)}
    return max((sum(1 for s, e in visits if s <= h < e) for h in hours), default=0)


@pytest.mark.parametrize(("visits", "want"), [
    pytest.param([], 0, id="rong"),
    pytest.param([(1, 4)], 1, id="mot-lich"),
    pytest.param([(1, 4), (4, 6), (6, 9)], 1, id="noi-duoi"),
    pytest.param([(2, 5), (2, 5), (2, 5)], 3, id="trung-het"),
    pytest.param([(0, 10), (2, 3), (4, 5)], 2, id="long-nhau"),
    pytest.param([(9, 12), (10, 11), (12, 15), (11, 13)], 2, id="vi-du-de-bai"),
    pytest.param([(0, 9), (1, 8), (2, 7), (3, 6)], 4, id="tat-ca-chong"),
    pytest.param([(-5, -1), (-2, 3), (-1, 0)], 2, id="so-am"),
])
def test_cases(visits, want):
    assert fdedsa.call(sol().min_engineers, visits) == want


@pytest.mark.parametrize("bad", [(5, 5), (9, 2)])
def test_invalid_visit(bad):
    with pytest.raises(ValueError):
        fdedsa.call(sol().min_engineers, [(0, 3), bad])


def test_random_against_brute_force():
    rng = random.Random(1514)
    cases = []
    for _ in range(300):
        visits = []
        for _ in range(rng.randint(0, 10)):
            start = rng.randint(-10, 30)
            visits.append((start, start + rng.randint(1, 10)))
        cases.append((visits,))
    got = fdedsa.call(each, sol().min_engineers, cases)
    for (visits,), answer in zip(cases, got):
        assert answer == brute(visits), f"visits={visits}"


def make_input(n):
    rng = random.Random(n)
    visits = [(3 * i, 3 * i + 4) for i in range(n)]
    rng.shuffle(visits)
    return (visits,)


def test_perf():
    p = PERF["min_engineers"]
    fdedsa.check_perf(sol().min_engineers, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == 2)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["min_engineers"]
    fdedsa.expect_rejected(ex.module("naive.py").min_engineers, make_input, units=p["units"], n=p["n"])
