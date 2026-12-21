import heapq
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
FUNC = "min_latency"


def reference(n, links, src, dst):
    adjacent = [[] for _ in range(n)]
    for a, b, w in links:
        adjacent[a].append((b, w))
        adjacent[b].append((a, w))
    dist = {src: 0}
    heap = [(0, src)]
    while heap:
        d, node = heapq.heappop(heap)
        if node == dst:
            return d
        if d > dist[node]:
            continue
        for nxt, w in adjacent[node]:
            if d + w < dist.get(nxt, float("inf")):
                dist[nxt] = d + w
                heapq.heappush(heap, (d + w, nxt))
    return -1


def floyd(n, links, src, dst):
    inf = float("inf")
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for a, b, w in links:
        d[a][b] = d[b][a] = min(d[a][b], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return -1 if d[src][dst] == inf else d[src][dst]


@pytest.mark.parametrize(("n", "links", "src", "dst", "want"), [
    pytest.param(1, [], 0, 0, 0, id="cung-site"),
    pytest.param(2, [], 0, 1, -1, id="khong-noi"),
    pytest.param(4, [(0, 1, 5), (1, 3, 5), (0, 2, 1), (2, 3, 2)], 0, 3, 3, id="vi-du-de-bai"),
    pytest.param(3, [(0, 1, 9), (0, 1, 2), (1, 2, 1)], 0, 2, 3, id="link-song-song"),
    pytest.param(3, [(0, 1, 0), (1, 2, 0)], 0, 2, 0, id="trong-so-0"),
    pytest.param(4, [(0, 1, 1), (2, 3, 1)], 3, 0, -1, id="hai-phan-doan"),
    pytest.param(3, [(0, 1, 4), (1, 2, 4), (0, 2, 10)], 2, 0, 8, id="hai-chieu"),
])
def test_cases(n, links, src, dst, want):
    assert fdedsa.call(runner, sol().min_latency, n, links, src, dst) == want


@pytest.mark.parametrize(("links", "src", "dst"), [([(0, 5, 1)], 0, 1), ([(0, 1, -1)], 0, 1), ([], 0, 3)])
def test_invalid_input(links, src, dst):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().min_latency, 3, links, src, dst)


def test_random_against_brute_force():
    rng = random.Random(1610)
    cases = []
    for _ in range(300):
        n = rng.randint(1, 9)
        links = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20)) for _ in range(rng.randint(0, 14))]
        cases.append((n, links, rng.randrange(n), rng.randrange(n)))
    got = fdedsa.call(each, sol().min_latency, cases)
    for case, answer in zip(cases, got):
        assert answer == floyd(*case), case


def make_input(n):
    rng = random.Random(n)
    links = [(i, i + 1, 1) for i in range(n - 1)]
    links += [(rng.randrange(n), rng.randrange(n), rng.randint(n, 10 * n)) for _ in range(n)]
    rng.shuffle(links)
    return n, links, 0, n - 1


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
