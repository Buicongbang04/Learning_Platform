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
FUNC = "schedule"


def brute(tasks, workers):
    level = {}
    for _ in tasks:
        for name, (duration, _deps) in tasks.items():
            level[name] = duration + max((level.get(u, 0) for u, (_d, ds) in tasks.items() if name in ds), default=0)
    starts, finish, now = {}, {}, 0
    while len(starts) < len(tasks):
        busy = sum(1 for n in starts if finish[n] > now)
        ready = sorted((n for n in tasks if n not in starts and all(d in finish and finish[d] <= now for d in tasks[n][1])),
                       key=lambda n: (-level[n], n))
        for name in ready[:workers - busy]:
            starts[name], finish[name] = now, now + tasks[name][0]
        now = min(f for f in finish.values() if f > now)
    top = min(tasks, key=lambda n: (-level[n], n)) if tasks else None
    path = []
    while top is not None:
        path.append(top)
        rest = level[top] - tasks[top][0]
        top = min((u for u, (_d, ds) in tasks.items() if top in ds and level[u] == rest), default=None) if rest else None
    return {"makespan": max(finish.values(), default=0), "starts": starts, "critical_path": path,
            "critical_length": level[path[0]] if path else 0}


T = {"fetch": (3, []), "verify": (1, ["fetch"]), "db": (5, []), "migrate": (2, ["db", "verify"]), "smoke": (1, ["migrate"])}


@pytest.mark.parametrize(("tasks", "workers"), [
    pytest.param({}, 2, id="rong"),
    pytest.param({"a": (4, [])}, 1, id="mot-viec"),
    pytest.param(T, 2, id="vi-du-de-bai"),
    pytest.param(T, 1, id="mot-worker"),
    pytest.param({"a": (2, []), "b": (2, []), "c": (2, [])}, 2, id="hoa-uu-tien-theo-ten"),
    pytest.param({"x": (1, []), "y": (5, []), "z": (1, ["x"])}, 1, id="uu-tien-duong-dai"),
    pytest.param({"tải": (2, []), "cài": (3, ["tải"])}, 3, id="unicode"),
])
def test_cases(tasks, workers):
    assert fdedsa.call(runner, sol().schedule, tasks, workers) == brute(tasks, workers)


@pytest.mark.parametrize(("tasks", "workers", "needle"), [
    pytest.param({"a": (1, ["b"]), "b": (1, ["a"])}, 1, "vòng", id="vong-hai-viec"),
    pytest.param({"a": (1, ["a"])}, 1, "vòng", id="tu-phu-thuoc"),
    pytest.param({"a": (1, ["zz"])}, 1, "zz", id="phu-thuoc-la"),
    pytest.param({"a": (0, [])}, 1, "duration", id="duration-0"),
    pytest.param({"a": (1, [])}, 0, "workers", id="workers-0"),
])
def test_invalid_input(tasks, workers, needle):
    with pytest.raises(ValueError, match=needle):
        fdedsa.call(runner, sol().schedule, tasks, workers)


def test_long_chain_needs_iteration():
    names = [f"step-{i:04d}" for i in range(2500)]
    tasks = {name: (1, [names[i - 1]] if i else []) for i, name in enumerate(names)}
    got = fdedsa.call(runner, sol().schedule, tasks, 2)
    assert got["makespan"] == 2500 and got["critical_length"] == 2500 and got["critical_path"] == names
    assert all(got["starts"][name] == i for i, name in enumerate(names))


def test_random_against_brute_force():
    rng = random.Random(1622)
    cases = []
    for _ in range(200):
        names = [f"t{i}" for i in range(rng.randint(0, 9))]
        tasks = {n: (rng.randint(1, 6), rng.sample(names[:i], rng.randint(0, min(i, 2)))) for i, n in enumerate(names)}
        cases.append((tasks, rng.randint(1, 3)))
    got = fdedsa.call(each, sol().schedule, cases)
    for (tasks, workers), answer in zip(cases, got):
        assert answer == brute(tasks, workers), (tasks, workers)


def make_input(n):
    rng = random.Random(n)
    names = [f"job-{i:06d}" for i in range(n)]
    return {names[i]: (rng.randint(1, 50), [names[rng.randrange(i)] for _ in range(min(i, 2))]) for i in range(n)}, 8


def check_big(n, got):
    tasks, workers = make_input(n)
    starts = got["starts"]
    finish = {name: starts[name] + tasks[name][0] for name in tasks}
    events = sorted([(t, 1) for t in starts.values()] + [(t, -1) for t in finish.values()], key=lambda e: (e[0], e[1]))
    running = peak = 0
    for _t, step in events:
        running += step
        peak = max(peak, running)
    path = got["critical_path"]
    return (len(starts) == n and peak <= workers and got["makespan"] == max(finish.values())
            and all(finish[d] <= starts[name] for name, (_dur, deps) in tasks.items() for d in deps)
            and got["critical_length"] == sum(tasks[p][0] for p in path)
            and all(a in tasks[b][1] for a, b in zip(path, path[1:])))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
