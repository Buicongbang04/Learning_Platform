import random
import sys

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
RECURSION_LIMIT = 1000
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


class Step:
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def sol():
    return ex.module("solution.py")


def refuse_recursion_limit(limit):
    raise RuntimeError("Bộ chấm khoá giới hạn đệ quy ở 1.000 tầng; không đổi được trong lúc chấm")


def lock_recursion():
    if sys.setrecursionlimit is not refuse_recursion_limit:
        sys.setrecursionlimit(RECURSION_LIMIT)
        sys.setrecursionlimit = refuse_recursion_limit


def build(values):
    head = None
    for value in reversed(values):
        head = Step(value, head)
    return head


def walk(head, limit):
    out = []
    while head is not None and len(out) <= limit:
        out.append(head)
        head = head.next
    return out


def runner(reverse_chain, head, n):
    lock_recursion()
    before = walk(head, n)
    after = walk(reverse_chain(head), n)
    same = len(after) == len(before) and all(x is y for x, y in zip(after, reversed(before)))
    return [node.value for node in after], same


def runner_many(reverse_chain, cases):
    lock_recursion()
    return [runner(reverse_chain, build(values), len(values)) for values in cases]


@pytest.mark.parametrize("values", [
    pytest.param([], id="rong"),
    pytest.param([1], id="mot-node"),
    pytest.param([1, 2], id="hai-node"),
    pytest.param([7, 7, 3, 7], id="gia-tri-trung"),
    pytest.param(["cài gói", "mở cổng", "khởi động"], id="unicode"),
])
def test_cases(values):
    got, same = fdedsa.call(runner, sol().reverse_chain, build(values), len(values))
    assert got == values[::-1]
    assert same, "phải dùng lại đúng các node cũ, không tạo node mới"


def test_random_against_brute_force():
    rng = random.Random(1508)
    cases = [[rng.randint(-5, 5) for _ in range(rng.choice([rng.randint(0, 10), rng.randint(1000, 3000)]))]
             for _ in range(200)]
    got = fdedsa.call(runner_many, sol().reverse_chain, cases)
    for values, (answer, same) in zip(cases, got):
        assert answer == values[::-1], f"chuỗi dài {len(values)} đảo sai"
        assert same, f"chuỗi dài {len(values)}: không dùng lại đúng các node cũ"


def runner_perf(reverse_chain, head):
    lock_recursion()
    node = reverse_chain(head)
    values = []
    while node is not None:
        values.append(node.value)
        node = node.next
    return len(values), values[:3]


def make_input(n):
    return (build(list(range(n))),)


def test_perf():
    p = PERF["reverse_chain"]
    n = p["n"]
    fdedsa.check_perf(runner_perf, lambda n: (sol().reverse_chain, *make_input(n)), units=p["units"], n=n,
                      complexity=p["complexity"], verify=lambda got: got == (n, [n - 1, n - 2, n - 3]))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["reverse_chain"]
    fdedsa.expect_rejected(runner_perf, lambda n: (ex.module("naive.py").reverse_chain, *make_input(n)),
                           units=p["units"], n=p["n"])
