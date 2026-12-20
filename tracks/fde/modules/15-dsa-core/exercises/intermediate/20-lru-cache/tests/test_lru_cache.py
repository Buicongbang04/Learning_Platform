import random
from collections import OrderedDict

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
CAPACITY = 100_000


def sol():
    return ex.module("solution.py")


def runner(cache_class, capacity, ops):
    cache = cache_class(capacity)
    out = []
    for op in ops:
        if op[0] == "get":
            out.append(cache.get(op[1]))
        else:
            cache.put(op[1], op[2])
    return out


def replay_many(cache_class, cases):
    return [runner(cache_class, capacity, ops) for capacity, ops in cases]


def model(capacity, ops):
    cache, out = OrderedDict(), []
    for op in ops:
        if op[0] == "get":
            out.append(cache.get(op[1]))
            if op[1] in cache:
                cache.move_to_end(op[1])
        else:
            if op[1] not in cache and len(cache) == capacity:
                cache.popitem(last=False)
            cache[op[1]] = op[2]
            cache.move_to_end(op[1])
    return out


def put(key, value):
    return ("put", key, value)


def get(key):
    return ("get", key)


@pytest.mark.parametrize(("capacity", "ops", "want"), [
    pytest.param(2, [put("a", 1), put("b", 2), get("a"), put("c", 3), get("b"), get("c")], [1, None, 3], id="vi-du-de-bai"),
    pytest.param(1, [put("a", 1), put("b", 2), get("a"), get("b")], [None, 2], id="capacity-1"),
    pytest.param(2, [put("a", 1), put("b", 2), put("a", 9), put("c", 3), get("a"), get("b")], [9, None], id="ghi-de-lam-moi"),
    pytest.param(2, [put("a", 1), put("b", 2), put("b", 5), get("a"), get("b")], [1, 5], id="ghi-de-khong-bo-muc"),
    pytest.param(2, [get("x"), put("x", 1), get("x")], [None, 1], id="get-khoa-chua-co"),
    pytest.param(2, [put("máy-chủ", "ok"), put("サーバ", "ng"), get("máy-chủ")], ["ok"], id="khoa-unicode"),
    pytest.param(2, [put(1, "int"), put("1", "str"), get(1), get("1")], ["int", "str"], id="khoa-so-va-chuoi"),
])
def test_cases(capacity, ops, want):
    assert fdedsa.call(runner, sol().LRUCache, capacity, ops) == want


@pytest.mark.parametrize("capacity", [0, -1])
def test_invalid_capacity(capacity):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().LRUCache, capacity, [])


def random_ops(rng, count, keys):
    return [put(rng.randrange(keys), rng.randrange(1000)) if rng.random() < 0.5 else get(rng.randrange(keys))
            for _ in range(count)]


def test_random_against_brute_force():
    rng = random.Random(1520)
    cases = [(rng.randint(1, 5), random_ops(rng, rng.randint(0, 40), 8)) for _ in range(200)]
    got = fdedsa.call(replay_many, sol().LRUCache, cases)
    for (capacity, ops), answer in zip(cases, got):
        assert answer == model(capacity, ops), f"capacity={capacity}, ops={ops}"


def make_input(n):
    rng = random.Random(n)
    return CAPACITY, [put(i, i) for i in range(CAPACITY)] + random_ops(rng, n - CAPACITY, 3 * CAPACITY // 2)


def test_perf():
    p = PERF["LRUCache"]
    want = model(*make_input(p["n"]))
    fdedsa.check_perf(runner, lambda n: (sol().LRUCache, *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: got == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["LRUCache"]
    fdedsa.expect_rejected(runner, lambda n: (ex.module("naive.py").LRUCache, *make_input(n)), units=p["units"], n=p["n"])
