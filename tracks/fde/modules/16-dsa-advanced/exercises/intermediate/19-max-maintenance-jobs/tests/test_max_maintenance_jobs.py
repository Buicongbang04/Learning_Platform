import random
import sys

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
RECURSION_LIMIT = 1000


def sol():
    return ex.module("solution.py")


def refuse_recursion_limit(limit):
    raise RuntimeError("Bộ chấm khoá giới hạn đệ quy ở 1.000 tầng; không đổi được trong lúc chấm")


def lock_recursion():
    if sys.setrecursionlimit is not refuse_recursion_limit:
        sys.setrecursionlimit(RECURSION_LIMIT)
        sys.setrecursionlimit = refuse_recursion_limit


def runner(func, *args):
    lock_recursion()
    return func(*args)


def each(func, cases):
    lock_recursion()
    return [func(*case) for case in cases]
FUNC = "max_jobs"


def brute(jobs):
    best = 0
    for mask in range(1 << len(jobs)):
        chosen = sorted(j for i, j in enumerate(jobs) if mask >> i & 1)
        if all(a[1] <= b[0] for a, b in zip(chosen, chosen[1:])):
            best = max(best, len(chosen))
    return best


@pytest.mark.parametrize(("jobs", "want"), [
    pytest.param([], 0, id="rong"),
    pytest.param([(1, 3)], 1, id="mot-job"),
    pytest.param([(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11)], 3, id="vi-du-de-bai"),
    pytest.param([(0, 10), (1, 2), (2, 3), (3, 4)], 3, id="job-dai-che-nhieu-job-ngan"),
    pytest.param([(0, 2), (2, 4), (4, 6)], 3, id="noi-duoi"),
    pytest.param([(1, 5), (1, 5), (1, 5)], 1, id="trung-het"),
    pytest.param([(-10, -5), (-6, 0), (-5, 1)], 2, id="so-am"),
])
def test_cases(jobs, want):
    assert fdedsa.call(runner, sol().max_jobs, jobs) == want


@pytest.mark.parametrize("bad", [(3, 3), (5, 1)])
def test_invalid_job(bad):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().max_jobs, [(0, 1), bad])


def test_random_against_brute_force():
    rng = random.Random(1619)
    cases = []
    for _ in range(300):
        jobs = []
        for _ in range(rng.randint(0, 10)):
            start = rng.randint(0, 20)
            jobs.append((start, start + rng.randint(1, 8)))
        cases.append((jobs,))
    got = fdedsa.call(each, sol().max_jobs, cases)
    for (jobs,), answer in zip(cases, got):
        assert answer == brute(jobs), jobs


def make_input(n):
    rng = random.Random(n)
    jobs = [(3 * i, 3 * i + 5) for i in range(n // 2)] + [(-i - 1, 10**9 + i) for i in range(n // 2)]
    rng.shuffle(jobs)
    return (jobs,)


def check_big(n, got):
    return got == (n // 2 + 1) // 2


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
