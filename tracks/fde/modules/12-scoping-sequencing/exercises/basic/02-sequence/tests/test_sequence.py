import random

import pytest

from testkit import Exercise

ex = Exercise(__file__)


def seq():
    return ex.module("sequence.py")


def item(ident: str, risk: int, value: int, *deps: str) -> dict:
    return {"id": ident, "risk": risk, "value": value, "deps": list(deps)}


CASES = {
    "khong-phu-thuoc": (
        [item("a", 2, 5), item("b", 4, 1), item("c", 4, 3), item("d", 1, 5)],
        ["c", "b", "a", "d"],
    ),
    "phu-thuoc-ep-thu-tu": (
        [item("a", 1, 1), item("b", 5, 5, "a")],
        ["a", "b"],
    ),
    "hoa-rui-ro-xet-gia-tri": (
        [item("x", 3, 2), item("y", 3, 4), item("z", 3, 3)],
        ["y", "z", "x"],
    ),
    "hoa-ca-hai-xet-id": (
        [item("sso", 3, 3), item("acl", 3, 3), item("eval", 3, 3)],
        ["acl", "eval", "sso"],
    ),
    "chuoi": (
        [item("c", 5, 5, "b"), item("b", 1, 1, "a"), item("a", 2, 2)],
        ["a", "b", "c"],
    ),
    "kim-cuong": (
        [item("khao-sat", 2, 2), item("sso", 5, 2, "khao-sat"), item("nap", 3, 4, "khao-sat"),
         item("nghiem-thu", 1, 5, "sso", "nap")],
        ["khao-sat", "sso", "nap", "nghiem-thu"],
    ),
    "viec-chan-rui-ro-cao": (
        [item("chan", 1, 1), item("lon", 5, 5, "chan"), item("vua", 3, 3)],
        ["vua", "chan", "lon"],
    ),
    "id-so-sanh-chuoi": (
        [item("b2", 2, 2), item("b10", 2, 2), item("B3", 2, 2)],
        ["B3", "b10", "b2"],
    ),
    "mot-viec": (
        [item("cai-dat", 3, 3)],
        ["cai-dat"],
    ),
    "phu-thuoc-lap": (
        [item("a", 1, 1), item("b", 4, 4, "a", "a")],
        ["a", "b"],
    ),
    "mo-khoa-giua-chung": (
        [item("a", 2, 1), item("b", 4, 2, "a"), item("c", 3, 5)],
        ["c", "a", "b"],
    ),
    "pilot-ngan-hang": (
        [
            item("cai-dat", 2, 3),
            item("sso-ad", 5, 4, "cai-dat"),
            item("acl-mat", 4, 4, "sso-ad"),
            item("nap-quy-che", 2, 5, "cai-dat"),
            item("bo-eval", 4, 5, "nap-quy-che"),
            item("dashboard", 1, 2, "cai-dat"),
            item("backup", 3, 3, "cai-dat"),
            item("dao-tao", 1, 4, "acl-mat"),
            item("uat", 3, 5, "bo-eval", "dao-tao"),
        ],
        ["cai-dat", "sso-ad", "acl-mat", "backup", "nap-quy-che", "bo-eval", "dao-tao", "uat", "dashboard"],
    ),
}


@pytest.mark.parametrize("name", CASES)
def test_sequence_cases(name):
    items, want = CASES[name]
    assert seq().sequence(items) == want, f"{name}: thứ tự sai theo luật README"


def random_backlog(seed: int, size: int) -> list[dict]:
    rng = random.Random(seed)
    items = []
    for i in range(size):
        deps = [f"v{j:02d}" for j in range(i) if rng.random() < 0.25]
        items.append(item(f"v{i:02d}", rng.randint(1, 5), rng.randint(1, 5), *deps))
    rng.shuffle(items)
    return items


@pytest.mark.parametrize("seed", range(15))
def test_properties_on_random_backlogs(seed):
    items = random_backlog(seed, 4 + seed)
    order = seq().sequence(items)
    by_id = {i["id"]: i for i in items}
    assert sorted(order) == sorted(by_id), "kết quả phải chứa mỗi việc đúng một lần"
    position = {ident: n for n, ident in enumerate(order)}
    for ident, it in by_id.items():
        for dep in it["deps"]:
            assert position[dep] < position[ident], f"{ident} đứng trước phụ thuộc {dep}"
    done: set[str] = set()
    for ident in order:
        ready = [i for i in by_id if i not in done and all(d in done for d in by_id[i]["deps"])]
        best = min(ready, key=lambda i: (-by_id[i]["risk"], -by_id[i]["value"], i))
        assert ident == best, f"bước {len(done) + 1}: chọn {ident}, theo luật phải là {best}"
        done.add(ident)
    shuffled = items[:]
    random.Random(seed + 1000).shuffle(shuffled)
    assert seq().sequence(shuffled) == order, "đổi thứ tự backlog đầu vào không được đổi kết quả"


def test_input_not_modified():
    items, _ = CASES["pilot-ngan-hang"]
    before = [dict(i, deps=list(i["deps"])) for i in items]
    seq().sequence(items)
    assert items == before, "sequence không được sửa danh sách đầu vào"


CYCLES = {
    "tu-phu-thuoc": [item("a", 1, 1, "a")],
    "hai-viec": [item("a", 1, 1, "b"), item("b", 1, 1, "a")],
    "chu-trinh-sau-viec-hop-le": [
        item("khao-sat", 3, 3), item("sso", 5, 3, "khao-sat", "nghiem-thu"), item("acl", 4, 3, "sso"),
        item("nghiem-thu", 2, 5, "acl"), item("dao-tao", 1, 2, "khao-sat"),
    ],
    "hai-chu-trinh": [item("a", 1, 1, "b"), item("b", 1, 1, "a"), item("c", 1, 1, "d"), item("d", 1, 1, "c")],
}


@pytest.mark.parametrize("name", CYCLES)
def test_cycle_named(name):
    module, items = seq(), CYCLES[name]
    with pytest.raises(module.CycleError) as info:
        module.sequence(items)
    cycle = list(info.value.cycle)
    deps = {i["id"]: set(i["deps"]) for i in items}
    assert cycle and len(set(cycle)) == len(cycle), f"`cycle` phải là danh sách id không lặp, đang là {cycle}"
    for n, ident in enumerate(cycle):
        nxt = cycle[(n + 1) % len(cycle)]
        assert nxt in deps[ident], f"`cycle` sai: {ident} không phụ thuộc {nxt} ({cycle})"
    assert all(ident in str(info.value) for ident in cycle), "thông báo lỗi phải nêu mọi việc trong chu trình"
    assert isinstance(info.value, ValueError)


def test_unknown_dependency_named():
    module = seq()
    with pytest.raises(module.UnknownDependencyError) as info:
        module.sequence([item("uat", 3, 3, "bo-eval")])
    assert info.value.item == "uat" and info.value.dep == "bo-eval"
    assert "uat" in str(info.value) and "bo-eval" in str(info.value)


@pytest.mark.parametrize("bad", [
    [],
    [item("a", 0, 3)],
    [item("a", 3, 6)],
    [{"id": "a", "risk": True, "value": 3, "deps": []}],
    [{"id": "a", "risk": 2.5, "value": 3, "deps": []}],
    [item("a", 3, 3), item("a", 2, 2)],
    [{"risk": 3, "value": 3}],
    [{"id": "a", "risk": 3, "value": 3, "deps": "b"}],
], ids=["rong", "risk-0", "value-6", "bool", "so-thuc", "id-trung", "thieu-id", "deps-chuoi"])
def test_invalid_input_rejected(bad):
    with pytest.raises(ValueError):
        seq().sequence(bad)
