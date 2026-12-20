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
FUNC = "count_clusters"


def brute(grid):
    seen, count = set(), 0
    cells = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"}
    for start in sorted(cells):
        if start in seen:
            continue
        count += 1
        todo = [start]
        while todo:
            r, c = todo.pop()
            if (r, c) in seen or (r, c) not in cells:
                continue
            seen.add((r, c))
            todo += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return count


def snake(side):
    rows = []
    for r in range(side):
        if r % 2 == 0:
            rows.append("#" * side)
        else:
            rows.append(("." * (side - 1) + "#") if r % 4 == 1 else ("#" + "." * (side - 1)))
    return rows


@pytest.mark.parametrize(("grid", "want"), [
    pytest.param([], 0, id="rong"),
    pytest.param(["...", "..."], 0, id="khong-hong"),
    pytest.param(["#"], 1, id="mot-o"),
    pytest.param(["#.#", ".#.", "#.#"], 5, id="cheo-khong-noi"),
    pytest.param(["##.", "#..", "..#"], 2, id="hai-cum"),
    pytest.param(["###", "#.#", "###"], 1, id="vong-kin"),
    pytest.param(["#..#", "#..#", "####"], 1, id="chu-u"),
    pytest.param(snake(81), 1, id="ran-sau"),
])
def test_cases(grid, want):
    assert fdedsa.call(runner, sol().count_clusters, grid) == want


def test_random_against_brute_force():
    rng = random.Random(1605)
    cases = []
    for _ in range(300):
        rows, cols = rng.randint(1, 9), rng.randint(1, 9)
        cases.append((["".join(rng.choice("#..") for _ in range(cols)) for _ in range(rows)],))
    got = fdedsa.call(each, sol().count_clusters, cases)
    for (grid,), answer in zip(cases, got):
        assert answer == brute(grid), grid


def make_input(n):
    return (snake(int(n ** 0.5)),)


def check_big(n, got):
    return got == 1


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
