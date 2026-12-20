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
FUNC = "install_order"


def brute(deps):
    done, order = set(), []
    while len(order) < len(deps):
        ready = [p for p in deps if p not in done and all(d in done for d in deps[p])]
        if not ready:
            return None
        order.append(min(ready))
        done.add(order[-1])
    return order


def valid_cycle(message, deps):
    if "chu trình: " not in message:
        return False
    path = message.split("chu trình: ", 1)[1].split("\n")[0].strip().split(" -> ")
    return len(path) >= 2 and path[0] == path[-1] and all(b in deps.get(a, ()) for a, b in zip(path, path[1:]))


@pytest.mark.parametrize(("deps", "want"), [
    pytest.param({}, [], id="rong"),
    pytest.param({"nginx": []}, ["nginx"], id="mot-goi"),
    pytest.param({"app": ["db", "cache"], "db": [], "cache": []}, ["cache", "db", "app"], id="vi-du-de-bai"),
    pytest.param({"b": [], "a": ["c"], "c": []}, ["b", "c", "a"], id="chon-ten-nho-nhat-khi-san-sang"),
    pytest.param({"x": ["y", "y"], "y": []}, ["y", "x"], id="phu-thuoc-lap"),
    pytest.param({"gói-ă": ["gói-a"], "gói-a": []}, ["gói-a", "gói-ă"], id="unicode"),
])
def test_cases(deps, want):
    assert fdedsa.call(runner, sol().install_order, deps) == want


@pytest.mark.parametrize("deps", [
    pytest.param({"a": ["a"]}, id="tu-phu-thuoc"),
    pytest.param({"a": ["b"], "b": ["c"], "c": ["a"], "d": []}, id="vong-ba"),
    pytest.param({"root": ["x"], "x": ["y"], "y": ["x"], "z": ["root"]}, id="vong-sau-nhanh"),
])
def test_cycle_reported(deps):
    with pytest.raises(ValueError) as excinfo:
        fdedsa.call(runner, sol().install_order, deps)
    assert valid_cycle(str(excinfo.value), deps), str(excinfo.value)


def test_unknown_dependency():
    with pytest.raises(ValueError, match="libssl"):
        fdedsa.call(runner, sol().install_order, {"app": ["libssl"]})


def outcome(func, deps):
    lock_recursion()
    try:
        return ("ok", func(deps))
    except ValueError as error:
        return ("cycle", str(error))


def outcomes(func, cases):
    return [outcome(func, deps) for deps in cases]


def test_random_against_brute_force():
    rng = random.Random(1609)
    cases = []
    for _ in range(300):
        names = [f"p{i}" for i in rng.sample(range(40), rng.randint(0, 9))]
        cases.append({n: rng.sample(names, rng.randint(0, min(2, len(names)))) for n in names})
    got = fdedsa.call(outcomes, sol().install_order, cases)
    for deps, (kind, value) in zip(cases, got):
        want = brute(deps)
        if want is None:
            assert kind == "cycle" and valid_cycle(value, deps), (deps, value)
        else:
            assert (kind, value) == ("ok", want), deps


def make_input(n):
    rng = random.Random(n)
    names = [f"pkg-{v:07d}" for v in rng.sample(range(10 * n), n)]
    return ({names[i]: [names[rng.randrange(i)] for _ in range(min(i, 3))] for i in range(n)},)


def check_big(n, got):
    deps = make_input(n)[0]
    place = {name: i for i, name in enumerate(got)}
    return len(got) == n and all(place[d] < place[p] for p, ds in deps.items() for d in ds)


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
