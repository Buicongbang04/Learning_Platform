import importlib.util
import math
import random

import pytest

from testkit import Exercise, use_solution

ex = Exercise(__file__)
CONTROLS = ex.dir.parents[2] / "solutions" / "basic" / "03-acl-retrieval" / "controls"


def reference(docs, query, groups, k):
    qn = math.sqrt(sum(x * x for x in query))
    scored = []
    for doc in docs:
        if set(doc["acl"]) & set(groups):
            dn = math.sqrt(sum(x * x for x in doc["vector"]))
            scored.append((sum(a * b for a, b in zip(query, doc["vector"])) / (qn * dn), doc["id"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [(doc_id, score) for score, doc_id in scored[:k]]


def check(got, want):
    assert [d for d, _s in got] == [d for d, _s in want], "sai danh sách tài liệu hay thứ tự"
    assert all(s == pytest.approx(w, abs=1e-9) for (_d, s), (_x, w) in zip(got, want)), "sai điểm cosine"


def corpus(rng, n, dims=8):
    groups = ["legal", "finance", "hr", "it"]
    return [{"id": f"doc-{i:04d}", "vector": [rng.uniform(-1, 1) for _ in range(dims)],
             "acl": set(rng.sample(groups, rng.randint(1, 2)))} for i in range(n)]


def poisoned(dims=8, forbidden=250):
    target = [1.0] + [0.0] * (dims - 1)
    near = [{"id": f"secret-{i:03d}", "vector": [1.0, 0.0001 * (i + 1)] + [0.0] * (dims - 2), "acl": {"board"}}
            for i in range(forbidden)]
    far = [{"id": f"public-{i:02d}", "vector": [0.5, 0.5 + 0.01 * i] + [0.0] * (dims - 2), "acl": {"staff"}}
           for i in range(10)]
    return near + far, target


def test_simple_search():
    docs = [{"id": "a", "vector": [1, 0], "acl": {"legal"}}, {"id": "b", "vector": [0, 1], "acl": {"legal"}},
            {"id": "c", "vector": [1, 1], "acl": {"hr"}}]
    got = ex.module("acl_retrieval.py").Index(docs).search([1, 0.1], {"legal"}, 2)
    check(got, reference(docs, [1, 0.1], {"legal"}, 2))


def test_recall_when_nearest_are_forbidden():
    docs, query = poisoned()
    got = ex.module("acl_retrieval.py").Index(docs).search(query, {"staff"}, 5)
    assert len(got) == 5, "250 tài liệu gần nhất bị cấm, vẫn phải trả đủ 5 tài liệu được phép"
    assert all(d.startswith("public-") for d, _s in got), "lộ tài liệu bị cấm"
    check(got, reference(docs, query, {"staff"}, 5))


def test_single_result_behind_many_forbidden():
    docs, query = poisoned(forbidden=500)
    got = ex.module("acl_retrieval.py").Index(docs).search(query, {"staff"}, 1)
    check(got, reference(docs, query, {"staff"}, 1))


def test_no_forbidden_citation():
    docs, query = poisoned()
    for groups in ({"staff"}, {"intern"}, set()):
        got = ex.module("acl_retrieval.py").Index(docs).search(query, groups, 10)
        assert not [d for d, _s in got if d.startswith("secret-")], "trả về tài liệu nhóm board cho người ngoài board"
    assert ex.module("acl_retrieval.py").Index(docs).search(query, set(), 3) == []


def test_fewer_allowed_than_k():
    docs, query = poisoned()
    assert len(ex.module("acl_retrieval.py").Index(docs).search(query, {"staff"}, 50)) == 10


@pytest.mark.parametrize("seed", range(30))
def test_random_against_reference(seed):
    rng = random.Random(1800 + seed)
    docs = corpus(rng, rng.randint(1, 200))
    index = ex.module("acl_retrieval.py").Index(docs)
    for _ in range(5):
        query = [rng.uniform(-1, 1) for _ in range(8)]
        groups = set(rng.sample(["legal", "finance", "hr", "it", "other"], rng.randint(0, 3)))
        k = rng.randint(1, 15)
        check(index.search(query, groups, k), reference(docs, query, groups, k))


def test_ties_broken_by_id():
    docs = [{"id": i, "vector": [1, 0], "acl": {"g"}} for i in ("c", "a", "b")]
    assert [d for d, _s in ex.module("acl_retrieval.py").Index(docs).search([1, 0], {"g"}, 2)] == ["a", "b"]


def test_invalid_input():
    module = ex.module("acl_retrieval.py")
    with pytest.raises(ValueError):
        module.Index([{"id": "a", "vector": [0, 0], "acl": {"g"}}])
    with pytest.raises(ValueError):
        module.Index([{"id": "a", "vector": [1, 0], "acl": {"g"}}, {"id": "a", "vector": [0, 1], "acl": {"g"}}])
    index = module.Index([{"id": "a", "vector": [1, 0], "acl": {"g"}}])
    with pytest.raises(ValueError):
        index.search([1, 0], {"g"}, 0)
    with pytest.raises(ValueError):
        index.search([0, 0], {"g"}, 1)


@pytest.mark.parametrize("name", ["post_filter", "over_fetch"])
def test_filter_after_fetch_controls_are_caught(name):
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    spec = importlib.util.spec_from_file_location(f"{name}_control", CONTROLS / f"{name}.py")
    control = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(control)
    docs, query = poisoned()
    assert len(control.Index(docs).search(query, {"staff"}, 5)) < 5, f"bản {name} phải bị test recall bắt"
