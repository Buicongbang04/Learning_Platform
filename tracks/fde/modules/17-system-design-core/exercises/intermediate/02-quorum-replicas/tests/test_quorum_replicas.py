import random

import pytest

from testkit import Exercise

ex = Exercise(__file__)


class Model:
    def __init__(self, n):
        self.n, self.data, self.down, self.version = n, [{} for _ in range(n)], set(), 0

    def live(self, size, order):
        return [i for i in order if i not in self.down][:size]

    def write(self, key, value, w, order):
        targets = self.live(w, order)
        self.version += 1
        for i in targets:
            self.data[i][key] = (self.version, value)
        return len(targets) == w

    def read(self, key, r, order):
        targets = self.live(r, order)
        if len(targets) < r:
            return "QuorumError"
        found = [self.data[i][key] for i in targets if key in self.data[i]]
        return max(found)[1] if found else None


def cluster(n):
    return ex.module("quorum.py").Cluster(n)


def outcome(c, op, *args):
    module = ex.module("quorum.py")
    try:
        return getattr(c, op)(*args)
    except module.QuorumError:
        return "QuorumError"


def test_basic_write_read():
    c = cluster(3)
    assert c.write("cfg", "v1", 2, [0, 1, 2]) is True
    assert c.read("cfg", 2, [2, 1, 0]) == "v1"
    assert c.read("other", 1, [0]) is None


def test_stale_read_when_quorums_do_not_overlap():
    c = cluster(3)
    assert c.write("cfg", "v1", 1, [0, 1, 2])
    assert c.read("cfg", 1, [2, 1, 0]) is None, "R + W ≤ N: đọc có thể không thấy bản ghi mới nhất"
    assert c.read("cfg", 2, [2, 1, 0]) is None
    assert c.read("cfg", 3, [2, 1, 0]) == "v1"


def test_failed_replicas_are_skipped():
    c = cluster(5)
    c.fail(0)
    c.fail(1)
    assert c.write("k", "v1", 3, [0, 1, 2, 3, 4]) is True
    c.recover(0)
    assert c.read("k", 3, [0, 1, 2, 3, 4]) == "v1", "replica 0 sống lại vẫn cũ, nhưng quorum có replica 2"


def test_partial_write_returns_false_but_keeps_data():
    c = cluster(3)
    c.fail(1)
    c.fail(2)
    assert c.write("k", "v1", 2, [0, 1, 2]) is False
    c.recover(1)
    c.recover(2)
    assert c.read("k", 3, [0, 1, 2]) == "v1", "ghi thiếu quorum vẫn để lại dữ liệu trên replica đã nhận (không rollback)"


def test_read_without_quorum_raises():
    module = ex.module("quorum.py")
    c = cluster(3)
    c.fail(0)
    c.fail(1)
    with pytest.raises(module.QuorumError):
        c.read("k", 2, [0, 1, 2])
    assert issubclass(module.QuorumError, RuntimeError)


def test_newest_version_wins():
    c = cluster(3)
    c.write("k", "old", 3, [0, 1, 2])
    c.write("k", "new", 1, [2, 0, 1])
    assert c.read("k", 2, [1, 2, 0]) == "new"
    assert c.read("k", 1, [0]) == "old"


@pytest.mark.parametrize(("n", "call"), [
    (0, None), (3, ("write", "k", "v", 0, [0])), (3, ("write", "k", "v", 4, [0, 1, 2])),
    (3, ("read", "k", 1, [3])), (3, ("read", "k", 1, [0, 0])), (3, ("fail", -1)), (3, ("write", "k", "v", True, [0])),
])
def test_invalid_arguments(n, call):
    with pytest.raises(ValueError):
        c = cluster(n)
        getattr(c, call[0])(*call[1:])


@pytest.mark.parametrize("seed", range(40))
def test_random_operations_match_rules(seed):
    rng = random.Random(1717 + seed)
    n = rng.randint(1, 5)
    c, model = cluster(n), Model(n)
    for step in range(60):
        op = rng.random()
        if op < 0.15:
            i = rng.randrange(n)
            c.fail(i)
            model.down.add(i)
        elif op < 0.3:
            i = rng.randrange(n)
            c.recover(i)
            model.down.discard(i)
        else:
            key, order = rng.choice("ab"), rng.sample(range(n), rng.randint(1, n))
            size = rng.randint(1, n)
            if op < 0.65:
                args = (key, f"v{step}", size, order)
                assert outcome(c, "write", *args) == model.write(*args), (seed, step, "write", args)
            else:
                args = (key, size, order)
                assert outcome(c, "read", *args) == model.read(*args), (seed, step, "read", args)


@pytest.mark.parametrize("seed", range(40))
def test_overlapping_quorums_read_latest(seed):
    rng = random.Random(2717 + seed)
    n = rng.randint(1, 6)
    w = rng.randint(1, n)
    r = n - w + 1
    c, last = cluster(n), {}
    for step in range(80):
        key = rng.choice("ab")
        if rng.random() < 0.2:
            (c.fail if rng.random() < 0.5 else c.recover)(rng.randrange(n))
        if rng.random() < 0.5:
            if outcome(c, "write", key, f"v{step}", w, rng.sample(range(n), n)) is True:
                last[key] = step
        else:
            got = outcome(c, "read", key, r, rng.sample(range(n), n))
            if got == "QuorumError" or key not in last:
                continue
            assert got is not None and int(got[1:]) >= last[key], \
                f"R + W > N (n={n}, w={w}, r={r}) mà đọc được bản cũ hơn lần ghi thành công gần nhất"
