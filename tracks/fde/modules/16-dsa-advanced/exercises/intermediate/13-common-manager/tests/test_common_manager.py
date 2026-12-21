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
FUNC = "common_manager"


def brute(manager, queries):
    out = []
    for a, b in queries:
        chain = []
        while a is not None:
            chain.append(a)
            a = manager[a]
        mark = set(chain)
        while b not in mark:
            b = manager[b]
        out.append(b)
    return out


ORG = {"ceo": None, "cto": "ceo", "cfo": "ceo", "dev-lead": "cto", "ops-lead": "cto", "dev-1": "dev-lead",
       "dev-2": "dev-lead", "acct": "cfo"}


@pytest.mark.parametrize(("queries", "want"), [
    pytest.param([], [], id="khong-cau-hoi"),
    pytest.param([("dev-1", "dev-2")], ["dev-lead"], id="cung-cap-tren"),
    pytest.param([("dev-1", "ops-lead")], ["cto"], id="vi-du-de-bai"),
    pytest.param([("dev-2", "acct")], ["ceo"], id="qua-goc"),
    pytest.param([("dev-1", "cto")], ["cto"], id="mot-nguoi-la-cap-tren"),
    pytest.param([("cfo", "cfo")], ["cfo"], id="cung-mot-nguoi"),
    pytest.param([("ceo", "acct")], ["ceo"], id="goc"),
])
def test_cases(queries, want):
    assert fdedsa.call(runner, sol().common_manager, ORG, queries) == want


def test_unicode_and_unknown():
    org = {"giám-đốc": None, "trưởng-phòng": "giám-đốc", "nhân-viên": "trưởng-phòng"}
    assert fdedsa.call(runner, sol().common_manager, org, [("nhân-viên", "giám-đốc")]) == ["giám-đốc"]
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().common_manager, org, [("nhân-viên", "khách")])


def test_random_against_brute_force():
    rng = random.Random(1613)
    cases = []
    for _ in range(200):
        names = [f"e{i}" for i in range(rng.randint(1, 30))]
        manager = {names[0]: None} | {names[i]: names[rng.randrange(i)] for i in range(1, len(names))}
        cases.append((manager, [(rng.choice(names), rng.choice(names)) for _ in range(10)]))
    got = fdedsa.call(each, sol().common_manager, cases)
    for (manager, queries), answer in zip(cases, got):
        assert answer == brute(manager, queries)


def make_input(n):
    rng = random.Random(n)
    names = [f"emp-{i:06d}" for i in range(n)]
    manager = {names[0]: None}
    for i in range(1, n):
        manager[names[i]] = names[i - 1] if i < n // 2 else names[rng.randrange(n // 4, n // 2)]
    queries = [(names[rng.randrange(n // 2, n)], names[rng.randrange(n // 2, n)]) for _ in range(n)]
    return manager, queries


def check_big(n, got):
    manager, queries = make_input(n)
    return len(got) == n and got[:300] == brute(manager, queries[:300])


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
