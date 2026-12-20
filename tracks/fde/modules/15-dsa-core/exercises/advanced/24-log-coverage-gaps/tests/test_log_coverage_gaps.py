import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
SHARDS = 100


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def brute(shards, lo, hi):
    gaps = []
    for t in range(lo, hi):
        if not any(s <= t < e for shard in shards for s, e in shard):
            if gaps and gaps[-1][1] == t:
                gaps[-1] = (gaps[-1][0], t + 1)
            else:
                gaps.append((t, t + 1))
    return gaps


def reference(shards, lo, hi):
    spans = sorted((max(s, lo), min(e, hi)) for shard in shards for s, e in shard if max(s, lo) < min(e, hi))
    gaps, covered = [], lo
    for s, e in spans:
        if s > covered:
            gaps.append((covered, s))
        covered = max(covered, e)
    return gaps + ([(covered, hi)] if covered < hi else [])


@pytest.mark.parametrize(("shards", "lo", "hi", "want"), [
    pytest.param([], 0, 10, [(0, 10)], id="khong-shard"),
    pytest.param([[], [(2, 4)]], 0, 6, [(0, 2), (4, 6)], id="shard-rong"),
    pytest.param([[(0, 10)]], 0, 10, [], id="phu-kin"),
    pytest.param([[(20, 30)]], 0, 10, [(0, 10)], id="trong-hoan-toan"),
    pytest.param([[(0, 5)], [(5, 10)]], 0, 10, [], id="cham-nhau"),
    pytest.param([[(-9, -5), (50, 60)]], 0, 10, [(0, 10)], id="ngoai-ky"),
    pytest.param([[(-5, 3), (8, 15)]], 0, 10, [(3, 8)], id="cat-qua-bien"),
    pytest.param([[(0, 10), (30, 40)], [(5, 20)]], 0, 50, [(20, 30), (40, 50)], id="vi-du-de-bai"),
    pytest.param([[(1, 2)]], 5, 5, [], id="lo-bang-hi"),
    pytest.param([[(-20, -15)], [(-12, -10)]], -20, -8, [(-15, -12), (-10, -8)], id="so-am"),
])
def test_cases(shards, lo, hi, want):
    assert fdedsa.call(sol().coverage_gaps, shards, lo, hi) == want


@pytest.mark.parametrize(("shards", "lo", "hi"), [([[(3, 3)]], 0, 10), ([[(5, 2)]], 0, 10), ([[(1, 2)]], 9, 3)])
def test_invalid_input(shards, lo, hi):
    with pytest.raises(ValueError):
        fdedsa.call(sol().coverage_gaps, shards, lo, hi)


def test_random_against_brute_force():
    rng = random.Random(1524)
    cases = []
    for _ in range(300):
        shards = []
        for _ in range(rng.randint(0, 4)):
            shard = []
            for _ in range(rng.randint(0, 4)):
                start = rng.randint(-10, 40)
                shard.append((start, start + rng.randint(1, 10)))
            shards.append(shard)
        lo = rng.randint(-5, 20)
        cases.append((shards, lo, lo + rng.randint(0, 25)))
    got = fdedsa.call(each, sol().coverage_gaps, cases)
    for (shards, lo, hi), answer in zip(cases, got):
        assert answer == brute(shards, lo, hi), f"shards={shards}, lo={lo}, hi={hi}"


def make_input(n):
    rng = random.Random(n)
    shards = [[] for _ in range(SHARDS)]
    for i in range(n):
        start = 10 * i + rng.randrange(6)
        shards[rng.randrange(SHARDS)].append((start, start + rng.randint(3, 8)))
    for shard in shards:
        rng.shuffle(shard)
    return shards, 0, 10 * n


def test_perf():
    p = PERF["coverage_gaps"]
    want = reference(*make_input(p["n"]))
    fdedsa.check_perf(sol().coverage_gaps, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["coverage_gaps"]
    fdedsa.expect_rejected(ex.module("naive.py").coverage_gaps, make_input, units=p["units"], n=p["n"])
