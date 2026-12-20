import bisect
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
FUNC = "suggest"
LIMIT = 5


def brute(commands, queries, limit):
    unique = sorted(set(commands))
    return [[c for c in unique if c.startswith(q)][:limit] for q in queries]


CMDS = ["kubectl get pods", "kubectl get svc", "kubectl logs", "kill", "ls", "kubectl get pods"]


@pytest.mark.parametrize(("commands", "queries", "limit", "want"), [
    pytest.param([], ["k"], 3, [[]], id="khong-lenh"),
    pytest.param(CMDS, [], 3, [], id="khong-cau-hoi"),
    pytest.param(CMDS, ["kubectl get"], 5, [["kubectl get pods", "kubectl get svc"]], id="vi-du-de-bai"),
    pytest.param(CMDS, ["k"], 2, [["kill", "kubectl get pods"]], id="cat-theo-limit"),
    pytest.param(CMDS, [""], 2, [["kill", "kubectl get pods"]], id="tien-to-rong"),
    pytest.param(CMDS, ["z", "ls", "ls -la"], 3, [[], ["ls"], []], id="khong-khop-va-trung-ca-lenh"),
    pytest.param(CMDS, ["k"], 0, [[]], id="limit-0"),
    pytest.param(["sửa cấu hình", "sửa quyền", "xem"], ["sửa"], 5, [["sửa cấu hình", "sửa quyền"]], id="unicode"),
])
def test_cases(commands, queries, limit, want):
    assert fdedsa.call(runner, sol().suggest, commands, queries, limit) == want


def test_random_against_brute_force():
    rng = random.Random(1608)
    cases = []
    for _ in range(300):
        commands = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 5))) for _ in range(rng.randint(0, 15))]
        queries = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(0, 6))]
        cases.append((commands, queries, rng.randint(0, 4)))
    got = fdedsa.call(each, sol().suggest, cases)
    for (commands, queries, limit), answer in zip(cases, got):
        assert answer == brute(commands, queries, limit), (commands, queries, limit)


def make_input(n):
    rng = random.Random(n)
    letters = "abcdefghijklmnopqrstuvwxyz"
    commands = ["".join(rng.choice(letters) for _ in range(rng.randint(6, 14))) for _ in range(n)]
    queries = [rng.choice(commands)[:rng.randint(1, 8)] for _ in range(n)]
    return commands, queries, LIMIT


def check_big(n, got):
    commands, queries, limit = make_input(n)
    unique = sorted(set(commands))
    want = []
    for q in queries[:2000]:
        i = bisect.bisect_left(unique, q)
        want.append([c for c in unique[i:i + limit] if c.startswith(q)])
    return len(got) == n and got[:2000] == want


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
