import random
import sys
from itertools import combinations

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
FUNC = "slot_combos"


def brute(slots, target):
    return sorted({tuple(sorted(c)) for r in range(len(slots) + 1) for c in combinations(slots, r) if sum(c) == target})


@pytest.mark.parametrize(("slots", "target", "want"), [
    pytest.param([], 0, [()], id="target-0"),
    pytest.param([30], -5, [], id="target-am"),
    pytest.param([], 30, [], id="khong-khung"),
    pytest.param([30, 60, 90, 120], 120, [(30, 90), (120,)], id="vi-du-de-bai"),
    pytest.param([30, 30, 60], 60, [(30, 30), (60,)], id="khung-trung-gia-tri"),
    pytest.param([30, 30, 30], 60, [(30, 30)], id="khu-trung-to-hop"),
    pytest.param([45, 50], 60, [], id="khong-to-hop"),
])
def test_cases(slots, target, want):
    assert [tuple(c) for c in fdedsa.call(runner, sol().slot_combos, slots, target)] == want


def test_invalid_slot():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().slot_combos, [30, 0], 30)


def test_random_against_brute_force():
    rng = random.Random(1618)
    cases = [([rng.randint(1, 12) for _ in range(rng.randint(0, 11))], rng.randint(0, 30)) for _ in range(300)]
    got = fdedsa.call(each, sol().slot_combos, cases)
    for (slots, target), answer in zip(cases, got):
        assert [tuple(c) for c in answer] == brute(slots, target), (slots, target)


def make_input(n):
    rng = random.Random(n)
    return [rng.randint(60, 240) for _ in range(n)], 480


def check_big(n, got):
    slots, target = make_input(n)
    return all(sum(c) == target for c in got) and len({tuple(c) for c in got}) == len(got) > 100


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
