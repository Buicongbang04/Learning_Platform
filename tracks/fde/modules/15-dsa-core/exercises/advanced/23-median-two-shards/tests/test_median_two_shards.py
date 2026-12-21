import random
from collections.abc import Sequence

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


class Shard(Sequence):
    def __init__(self, values=None, n=0, step=1, offset=0):
        self._values, self._step, self._offset = values, step, offset
        self._n = len(values) if values is not None else n
        self._reads = 0

    def __len__(self):
        return self._n

    def __getitem__(self, i):
        if not isinstance(i, int) or isinstance(i, bool):
            raise TypeError("shard chỉ cho đọc từng phần tử bằng chỉ số nguyên")
        if not 0 <= i < self._n:
            raise IndexError(f"shard[{i}] ngoài 0 … {self._n - 1}")
        self._reads += 1
        return self._values[i] if self._values is not None else self._step * i + self._offset


def sol():
    return ex.module("solution.py")


def cap(total):
    return 4 * total.bit_length() + 8


def runner(merged_median, a, b):
    got = merged_median(a, b)
    return got, a._reads + b._reads


def runner_many(merged_median, cases):
    return [runner(merged_median, Shard(a), Shard(b)) for a, b in cases]


def brute(a, b):
    merged = sorted(a + b)
    mid = len(merged) // 2
    return float(merged[mid]) if len(merged) % 2 else (merged[mid - 1] + merged[mid]) / 2


@pytest.mark.parametrize(("a", "b"), [
    pytest.param([], [5], id="a-rong"),
    pytest.param([4, 8], [], id="b-rong"),
    pytest.param([1], [2], id="mot-phan-tu-moi-ben"),
    pytest.param([1, 3], [2], id="tong-le"),
    pytest.param([1, 2], [3, 4], id="tong-chan"),
    pytest.param([1, 2, 3], [10, 20, 30, 40], id="mot-day-nam-truoc"),
    pytest.param([5, 5, 5], [5, 5], id="trung-gia-tri"),
    pytest.param([100], list(range(50)), id="lech-do-dai"),
    pytest.param([-9, -3, 0], [-7, -1], id="so-am"),
])
def test_cases(a, b):
    got, reads = fdedsa.call(runner, sol().merged_median, Shard(a), Shard(b))
    assert got == brute(a, b), f"a={a}, b={b}: trả {got}"
    assert reads <= cap(len(a) + len(b)), f"{reads} lần đọc, trần {cap(len(a) + len(b))}"


def test_both_empty():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().merged_median, Shard([]), Shard([]))


def test_random_against_brute_force():
    rng = random.Random(1523)
    cases = []
    for _ in range(300):
        m, n = rng.choice([(rng.randint(0, 8), rng.randint(0, 8)), (rng.randint(0, 10**4), rng.randint(0, 10**4))])
        if m + n == 0:
            n = 1
        spread = rng.choice([3, 10**6])
        cases.append((sorted(rng.randint(-spread, spread) for _ in range(m)), sorted(rng.randint(-spread, spread) for _ in range(n))))
    got = fdedsa.call(runner_many, sol().merged_median, cases)
    for (a, b), (answer, reads) in zip(cases, got):
        assert answer == brute(a, b), f"len(a)={len(a)}, len(b)={len(b)}: trả {answer}"
        assert reads <= cap(len(a) + len(b)), f"len(a)={len(a)}, len(b)={len(b)}: {reads} lần đọc"


def make_input(n):
    return Shard(n=n, step=2, offset=0), Shard(n=n, step=2, offset=1)


def test_perf():
    p = PERF["merged_median"]
    fdedsa.check_perf(runner, lambda n: (sol().merged_median, *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: got[0] == p["n"] - 0.5)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["merged_median"]
    fdedsa.expect_rejected(runner, lambda n: (ex.module("naive.py").merged_median, *make_input(n)),
                           units=p["units"], n=p["n"])
