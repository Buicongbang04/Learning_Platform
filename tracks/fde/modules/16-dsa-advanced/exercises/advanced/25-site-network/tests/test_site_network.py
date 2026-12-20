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
FUNC = "cheapest_network"


def connected(n, links, chosen):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in chosen:
        a, b, _c = links[i]
        parent[find(a)] = find(b)
    return len({find(x) for x in range(n)}) <= 1


def optimum(n, links, required):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    for i in required:
        a, b, c = links[i]
        parent[find(a)] = find(b)
        total += c
    for c, i in sorted((links[i][2], i) for i in range(len(links)) if i not in set(required)):
        a, b, _c = links[i]
        if find(a) != find(b):
            parent[find(a)] = find(b)
            total += c
    return total if len({find(x) for x in range(n)}) <= 1 else None


def valid(n, links, required, got):
    best = optimum(n, links, required)
    if best is None:
        return got is None
    if got is None:
        return False
    total, chosen = got[0], list(got[1])
    return (chosen == sorted(set(chosen)) and set(required) <= set(chosen) and all(0 <= i < len(links) for i in chosen)
            and total == sum(links[i][2] for i in chosen) == best and connected(n, links, chosen))


L4 = [(0, 1, 4), (1, 2, 1), (2, 3, 2), (0, 3, 3), (0, 2, 5)]


@pytest.mark.parametrize(("n", "links", "required"), [
    pytest.param(0, [], [], id="khong-site"),
    pytest.param(1, [], [], id="mot-site"),
    pytest.param(3, [(0, 1, 2)], [], id="khong-noi-duoc"),
    pytest.param(4, L4, [], id="vi-du-de-bai"),
    pytest.param(4, L4, [4], id="bat-buoc-link-dat"),
    pytest.param(4, L4, [0, 1, 4], id="bat-buoc-tao-vong"),
    pytest.param(3, [(0, 1, 0), (1, 2, 0), (0, 2, 0)], [], id="chi-phi-0"),
    pytest.param(2, [(0, 1, 5), (0, 1, 2), (1, 1, 1)], [2], id="link-song-song-va-tu-noi"),
])
def test_cases(n, links, required):
    assert valid(n, links, required, fdedsa.call(runner, sol().cheapest_network, n, links, required))


@pytest.mark.parametrize(("links", "required"), [([(0, 5, 1)], []), ([(0, 1, -1)], []), ([(0, 1, 1)], [3])])
def test_invalid_input(links, required):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().cheapest_network, 3, links, required)


def test_random_against_brute_force():
    rng = random.Random(1625)
    cases = []
    for _ in range(300):
        n = rng.randint(1, 7)
        links = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 9)) for _ in range(rng.randint(0, 10))]
        required = rng.sample(range(len(links)), rng.randint(0, min(2, len(links))))
        cases.append((n, links, required))
    got = fdedsa.call(each, sol().cheapest_network, cases)
    for (n, links, required), answer in zip(cases, got):
        assert valid(n, links, required, answer), (n, links, required)


def make_input(n):
    rng = random.Random(n)
    links = [(i, rng.randrange(i), rng.randint(100, 10_000)) for i in range(1, n)]
    links += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 10_000)) for _ in range(2 * n)]
    return n, links, rng.sample(range(len(links)), 50)


def check_big(n, got):
    return valid(*make_input(n), got)


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
