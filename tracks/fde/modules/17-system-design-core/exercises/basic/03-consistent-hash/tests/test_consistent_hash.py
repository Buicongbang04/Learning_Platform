import subprocess
import sys
from collections import Counter

import pytest

from testkit import Exercise

ex = Exercise(__file__)
KEYS = [f"tenant-{i}/doc-{i * 7919 % 100003}" for i in range(20000)]
NODES = [f"node-{i}" for i in range(10)]


def ring(nodes=NODES, vnodes=200):
    r = ex.module("consistent_hash.py").HashRing(vnodes)
    for node in nodes:
        r.add(node)
    return r


def owners(r, keys=KEYS):
    return {key: r.lookup(key) for key in keys}


def test_empty_ring_and_bad_calls():
    module = ex.module("consistent_hash.py")
    r = module.HashRing(10)
    with pytest.raises(LookupError):
        r.lookup("x")
    r.add("a")
    with pytest.raises(ValueError):
        r.add("a")
    with pytest.raises(ValueError):
        r.remove("b")
    for bad in (0, -1, 2.5, True):
        with pytest.raises(ValueError):
            module.HashRing(bad)


def test_single_node_owns_everything():
    assert set(owners(ring(["solo"]), KEYS[:500]).values()) == {"solo"}


def test_adding_node_moves_only_to_new_node():
    before = owners(ring())
    after = owners(ring(NODES + ["node-new"]))
    moved = [k for k in KEYS if before[k] != after[k]]
    assert all(after[k] == "node-new" for k in moved), "khoá chỉ được chuyển sang node mới"
    share = len(moved) / len(KEYS)
    assert share <= 1 / 11 + 0.05, f"{share:.1%} khoá di chuyển, trần 1/11 + 5%"
    assert share > 0, "node mới không nhận khoá nào"


def test_removing_node_moves_only_its_keys():
    before = owners(ring())
    smaller = ring()
    smaller.remove("node-3")
    after = owners(smaller)
    moved = [k for k in KEYS if before[k] != after[k]]
    assert all(before[k] == "node-3" for k in moved), "chỉ khoá của node bị bỏ được di chuyển"
    assert "node-3" not in after.values()
    assert len(moved) / len(KEYS) <= 1 / 10 + 0.05


def test_balanced_load():
    load = Counter(owners(ring()).values())
    mean = len(KEYS) / len(NODES)
    assert set(load) == set(NODES)
    assert max(load.values()) <= 1.3 * mean, f"node nặng nhất {max(load.values())} khoá, trần 1,3 × {mean:.0f}"


def test_order_independent():
    assert owners(ring(NODES)) == owners(ring(list(reversed(NODES))))


def test_stable_across_processes():
    path = ex.path("consistent_hash.py")
    code = ("import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('ch', {str(path)!r})\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "r = m.HashRing(50)\n"
            "[r.add(f'node-{i}') for i in range(5)]\n"
            "print(','.join(r.lookup(f'k{i}') for i in range(300)))\n")
    outputs = set()
    for seed in ("1", "2", "3"):
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60,
                              env={"PYTHONHASHSEED": seed, "PATH": "/usr/bin:/bin"})
        assert done.returncode == 0, done.stderr[-500:]
        outputs.add(done.stdout)
    assert len(outputs) == 1, "kết quả lookup đổi theo PYTHONHASHSEED: đừng dùng hash() có sẵn của Python"
