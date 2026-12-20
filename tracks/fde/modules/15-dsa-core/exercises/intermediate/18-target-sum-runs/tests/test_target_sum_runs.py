import random
from collections import Counter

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


def brute(deltas, k):
    return sum(1 for i in range(len(deltas)) for j in range(i, len(deltas)) if sum(deltas[i:j + 1]) == k)


def reference(deltas, k):
    seen, total, count = Counter({0: 1}), 0, 0
    for delta in deltas:
        total += delta
        count += seen[total - k]
        seen[total] += 1
    return count


@pytest.mark.parametrize(("deltas", "k", "want"), [
    pytest.param([], 0, 0, id="rong"),
    pytest.param([5], 5, 1, id="mot-phan-tu-bang-k"),
    pytest.param([5], 4, 0, id="mot-phan-tu-khac-k"),
    pytest.param([0, 0, 0], 0, 6, id="k-0-nhieu-so-0"),
    pytest.param([1, -1, 1, -1], 0, 4, id="so-am"),
    pytest.param([3, 4, 7, 2, -3, 1, 4, 2], 7, 4, id="vi-du-de-bai"),
    pytest.param([-2, -3, 5, -5], -5, 3, id="k-am"),
    pytest.param([1, 2, 3], 10, 0, id="khong-co-doan"),
])
def test_cases(deltas, k, want):
    assert fdedsa.call(sol().count_runs, deltas, k) == want


def test_random_against_brute_force():
    rng = random.Random(1518)
    cases = [([rng.randint(-4, 4) for _ in range(rng.randint(0, 25))], rng.randint(-5, 5)) for _ in range(300)]
    got = fdedsa.call(each, sol().count_runs, cases)
    for (deltas, k), answer in zip(cases, got):
        assert answer == brute(deltas, k), f"deltas={deltas}, k={k}"


def make_input(n):
    rng = random.Random(n)
    return [rng.randint(-3, 3) for _ in range(n)], 2


def test_perf():
    p = PERF["count_runs"]
    want = reference(*make_input(p["n"]))
    fdedsa.check_perf(sol().count_runs, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["count_runs"]
    fdedsa.expect_rejected(ex.module("naive.py").count_runs, make_input, units=p["units"], n=p["n"])
