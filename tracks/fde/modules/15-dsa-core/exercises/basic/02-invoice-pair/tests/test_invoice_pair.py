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


def brute(amounts, target):
    for j in range(len(amounts)):
        for i in range(j):
            if amounts[i] + amounts[j] == target:
                return i, j
    return None


@pytest.mark.parametrize(("amounts", "target", "want"), [
    pytest.param([], 0, None, id="rong"),
    pytest.param([500], 1000, None, id="mot-phan-tu"),
    pytest.param([500, 500], 1000, (0, 1), id="cap-trung-gia-tri"),
    pytest.param([300, 700, 500, 500], 1000, (0, 1), id="cap-dau-tien"),
    pytest.param([500, 200, 500], 1000, (0, 2), id="j-nho-nhat"),
    pytest.param([400, 400, 600], 1000, (0, 2), id="i-nho-nhat-khi-trung"),
    pytest.param([-200, 1200, 50], 1000, (0, 1), id="so-am"),
    pytest.param([0, 7, 0], 0, (0, 2), id="so-khong"),
    pytest.param([100, 200, 300], 1000, None, id="khong-co-cap"),
    pytest.param([1000, 0], 1000, (0, 1), id="mot-ve-bang-target"),
])
def test_cases(amounts, target, want):
    assert fdedsa.call(sol().find_pair, amounts, target) == want


def test_random_against_brute_force():
    rng = random.Random(1502)
    cases = [([rng.randint(-20, 20) for _ in range(rng.randint(0, 30))], rng.randint(-25, 25)) for _ in range(300)]
    got = fdedsa.call(each, sol().find_pair, cases)
    for (amounts, target), answer in zip(cases, got):
        assert answer == brute(amounts, target), f"amounts={amounts}, target={target}"


def make_input(n):
    rng = random.Random(n)
    return [2 * rng.randrange(5, 10**9) for _ in range(n - 2)] + [1, 3], 4


def test_perf():
    p = PERF["find_pair"]
    fdedsa.check_perf(sol().find_pair, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == (p["n"] - 2, p["n"] - 1))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["find_pair"]
    fdedsa.expect_rejected(ex.module("naive.py").find_pair, make_input, units=p["units"], n=p["n"])
