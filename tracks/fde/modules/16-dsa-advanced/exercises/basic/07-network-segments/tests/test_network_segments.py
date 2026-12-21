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
FUNC = "count_segments"


def reference(n, links):
    adjacent = [[] for _ in range(n)]
    for a, b in links:
        adjacent[a].append(b)
        adjacent[b].append(a)
    seen, count = [False] * n, 0
    for start in range(n):
        if seen[start]:
            continue
        count += 1
        seen[start] = True
        stack = [start]
        while stack:
            for nxt in adjacent[stack.pop()]:
                if not seen[nxt]:
                    seen[nxt] = True
                    stack.append(nxt)
    return count


@pytest.mark.parametrize(("n", "links", "want"), [
    pytest.param(0, [], 0, id="khong-node"),
    pytest.param(4, [], 4, id="khong-link"),
    pytest.param(5, [(0, 1), (1, 2), (3, 4)], 2, id="vi-du-de-bai"),
    pytest.param(3, [(1, 1)], 3, id="tu-noi"),
    pytest.param(3, [(0, 1), (1, 0), (0, 1)], 2, id="link-trung"),
    pytest.param(4, [(0, 1), (1, 2), (2, 0), (2, 3)], 1, id="co-vong"),
])
def test_cases(n, links, want):
    assert fdedsa.call(runner, sol().count_segments, n, links) == want


@pytest.mark.parametrize("links", [[(0, 3)], [(-1, 0)]])
def test_invalid_link(links):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().count_segments, 3, links)


def test_random_against_brute_force():
    rng = random.Random(1607)
    cases = []
    for _ in range(300):
        n = rng.randint(1, 20)
        cases.append((n, [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 25))]))
    got = fdedsa.call(each, sol().count_segments, cases)
    for (n, links), answer in zip(cases, got):
        assert answer == reference(n, links), (n, links)


def make_input(n):
    rng = random.Random(n)
    links = [(0, i) if rng.random() < 0.5 else (i, 0) for i in range(1, n // 2)]
    links += [(rng.randrange(n // 2, n), rng.randrange(n // 2, n)) for _ in range(n // 4)]
    return n, links


def check_big(n, got):
    return got == reference(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
