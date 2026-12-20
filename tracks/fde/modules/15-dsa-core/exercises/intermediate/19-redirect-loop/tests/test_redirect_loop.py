import random
import tracemalloc

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
MEMORY_NODES = 50_000
MEMORY_LIMIT = 64 * 1024


class Key:
    __slots__ = ("value", "next")

    def __init__(self, value):
        self.value = value
        self.next = None


def sol():
    return ex.module("solution.py")


def build(n, entry):
    nodes = [Key(i) for i in range(n)]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if n and entry is not None:
        nodes[-1].next = nodes[entry]
    return (nodes[0] if nodes else None), nodes


def shape(nodes):
    return [(node.value, node.next.value if node.next is not None else None) for node in nodes]


def runner(loop_entry, n, entry):
    head, nodes = build(n, entry)
    before = shape(nodes)
    found = loop_entry(head)
    return (found.value if found is not None else None), shape(nodes) == before


def runner_many(loop_entry, cases):
    return [runner(loop_entry, n, entry) for n, entry in cases]


def runner_memory(loop_entry, n, entry):
    head, _ = build(n, entry)
    tracemalloc.start()
    found = loop_entry(head)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return (found.value if found is not None else None), peak


def runner_perf(loop_entry, head):
    found = loop_entry(head)
    return found.value if found is not None else None


@pytest.mark.parametrize(("n", "entry"), [
    pytest.param(0, None, id="rong"),
    pytest.param(1, None, id="mot-node-khong-vong"),
    pytest.param(1, 0, id="mot-node-tu-tro"),
    pytest.param(6, 0, id="vong-toan-chuoi"),
    pytest.param(2, 0, id="vong-hai-node"),
    pytest.param(4, 1, id="vi-du-de-bai"),
    pytest.param(1000, 990, id="vong-o-cuoi-duoi-dai"),
    pytest.param(1000, None, id="khong-vong"),
])
def test_cases(n, entry):
    got, untouched = fdedsa.call(runner, sol().loop_entry, n, entry)
    assert got == entry, f"{n} node, vòng vào ở {entry}: trả {got}"
    assert untouched, "loop_entry đã sửa chuỗi"


def test_random_against_brute_force():
    rng = random.Random(1519)
    cases = []
    for _ in range(200):
        n = rng.randint(1, 400)
        cases.append((n, rng.choice([None, rng.randrange(n)])))
    got = fdedsa.call(runner_many, sol().loop_entry, cases)
    for (n, entry), (answer, untouched) in zip(cases, got):
        assert answer == entry, f"{n} node, vòng vào ở {entry}: trả {answer}"
        assert untouched, f"{n} node: loop_entry đã sửa chuỗi"


def test_constant_memory():
    got, peak = fdedsa.call(runner_memory, sol().loop_entry, MEMORY_NODES, MEMORY_NODES // 3)
    assert got == MEMORY_NODES // 3
    assert peak <= MEMORY_LIMIT, f"đỉnh cấp phát {peak // 1024} KiB, giới hạn {MEMORY_LIMIT // 1024} KiB"


def make_input(n):
    return (build(n, n // 2)[0],)


def test_perf():
    p = PERF["loop_entry"]
    fdedsa.check_perf(runner_perf, lambda n: (sol().loop_entry, *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: got == p["n"] // 2)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["loop_entry"]
    fdedsa.expect_rejected(runner_perf, lambda n: (ex.module("naive.py").loop_entry, *make_input(n)),
                           units=p["units"], n=p["n"])
