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
STEP = 1000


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


def brute_repeat(ids):
    for i, request in enumerate(ids):
        if request in ids[:i]:
            return request
    return None


def brute_window(values, tolerance):
    return max((j - i for i in range(len(values)) for j in range(i + 1, len(values) + 1)
                if max(values[i:j]) - min(values[i:j]) <= tolerance), default=0)


def brute_pairs(latencies, limit):
    return sum(latencies[i] + latencies[j] <= limit for i in range(len(latencies)) for j in range(i + 1, len(latencies)))


@pytest.mark.parametrize(("ids", "want"), [
    pytest.param([], None, id="rong"),
    pytest.param(["a"], None, id="mot-phan-tu"),
    pytest.param(["a", "b", "c"], None, id="khong-lap"),
    pytest.param(["a", "b", "a", "b"], "a", id="lap-dau"),
    pytest.param(["a", "b", "b", "a"], "b", id="lan-hai-som-nhat"),
    pytest.param(["x", "x"], "x", id="lien-nhau"),
    pytest.param(["mã-ă", "mã-a", "mã-ă"], "mã-ă", id="unicode"),
])
def test_first_repeat_cases(ids, want):
    assert fdedsa.call(runner, sol().first_repeat_request, ids) == want


@pytest.mark.parametrize(("values", "tolerance", "want"), [
    pytest.param([], 1.0, 0, id="rong"),
    pytest.param([5.0], 0.0, 1, id="mot-phan-tu"),
    pytest.param([1, 2, 3, 10, 11], 2, 3, id="vi-du-de-bai"),
    pytest.param([1, 1, 2, 2, 2], 0, 3, id="dung-sai-0"),
    pytest.param([0.0, 1.5], 1.5, 2, id="bang-dung-sai"),
    pytest.param([-3.0, -1.0, -2.0, 5.0], 2.0, 3, id="so-am"),
    pytest.param([4, 1, 4, 1, 9, 9, 9, 9], 3, 4, id="cuoi-day"),
])
def test_window_cases(values, tolerance, want):
    assert fdedsa.call(runner, sol().longest_stable_window, values, tolerance) == want


def test_window_negative_tolerance():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().longest_stable_window, [1.0, 2.0], -0.5)


@pytest.mark.parametrize(("latencies", "limit", "want"), [
    pytest.param([], 10, 0, id="rong"),
    pytest.param([1], 10, 0, id="mot-phan-tu"),
    pytest.param([1, 2, 3], 4, 2, id="vi-du-de-bai"),
    pytest.param([2, 2, 2], 4, 3, id="trung-nhau"),
    pytest.param([5, 6], 10, 0, id="khong-cap-nao"),
    pytest.param([3, 1, 2], -1, 0, id="gioi-han-am"),
    pytest.param([0, 0, 7], 7, 3, id="bien"),
])
def test_pairs_cases(latencies, limit, want):
    assert fdedsa.call(runner, sol().pair_count_within, latencies, limit) == want


def untouched(func, data, *rest):
    lock_recursion()
    before = list(data)
    func(data, *rest)
    return data == before


@pytest.mark.parametrize(("func", "args"), [
    pytest.param("longest_stable_window", ([3.0, 1.0, 2.0], 1.0), id="cua-so"),
    pytest.param("pair_count_within", ([5, 1, 4, 2], 6), id="cap"),
])
def test_input_not_modified(func, args):
    assert fdedsa.call(untouched, getattr(sol(), func), *args), f"{func} đã sửa list đầu vào"


def test_random_against_brute_force():
    rng = random.Random(2012)
    repeats = [[rng.choice("abcdefghij") for _ in range(rng.randint(0, 12))] for _ in range(200)]
    windows = [([rng.randint(-5, 5) for _ in range(rng.randint(0, 25))], rng.randint(0, 6)) for _ in range(200)]
    pairs = [([rng.randint(0, 30) for _ in range(rng.randint(0, 25))], rng.randint(-5, 60)) for _ in range(200)]
    assert fdedsa.call(each, sol().first_repeat_request, [(c,) for c in repeats]) == [brute_repeat(c) for c in repeats]
    assert fdedsa.call(each, sol().longest_stable_window, windows) == [brute_window(*c) for c in windows]
    assert fdedsa.call(each, sol().pair_count_within, pairs) == [brute_pairs(*c) for c in pairs]


def repeat_input(n):
    rng = random.Random(n)
    ids = [f"req-{v:08d}" for v in rng.sample(range(10 * n), n - 1)]
    return (ids + [ids[-1]],)


def window_input(n):
    return ([float(i // STEP * 10) for i in range(n)], 10.0)


def pairs_input(n):
    rng = random.Random(n)
    return ([rng.randint(1, 2000) for _ in range(n)], 1500)


def pairs_expected(n):
    latencies, limit = pairs_input(n)
    ordered = sorted(latencies)
    return sum(min(bisect.bisect_right(ordered, limit - x), i) for i, x in enumerate(ordered))


INPUTS = {"first_repeat_request": repeat_input, "longest_stable_window": window_input, "pair_count_within": pairs_input}
EXPECTED = {
    "first_repeat_request": lambda n: repeat_input(n)[0][-1],
    "longest_stable_window": lambda n: min(n, 2 * STEP),
    "pair_count_within": pairs_expected,
}


@pytest.mark.parametrize("func", list(INPUTS))
def test_perf(func):
    p = PERF[func]
    want = EXPECTED[func](p["n"])
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), func), *INPUTS[func](n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: got == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
@pytest.mark.parametrize("func", list(INPUTS))
def test_perf_naive_rejected(func):
    p = PERF[func]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), func), *INPUTS[func](n)),
                           units=p["units"], n=p["n"])
