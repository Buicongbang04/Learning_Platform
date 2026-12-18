import ast
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
CASES = yaml.safe_load((HERE / "fixtures" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
TOL = 1e-6
KEYS = ("p50", "p80", "p90")


def est():
    return ex.module("estimate.py")


def random_tasks(seed: int, size: int, edge: float = 0.35) -> list[dict]:
    rng = random.Random(seed)
    tasks = []
    for i in range(size):
        o = rng.choice([0, 0.5, 1, 2, 3])
        m = o + rng.choice([0, 0.5, 1, 2, 4])
        p = m + rng.choice([0, 1, 3, 6])
        deps = [f"t{j}" for j in range(i) if rng.random() < edge]
        tasks.append({"id": f"t{i}", "o": o, "m": m, "p": p, "deps": deps})
    rng.shuffle(tasks)
    return tasks


def path_length(tasks: list[dict], key: str) -> float:
    by_id = {t["id"]: t for t in tasks}
    memo: dict[str, float] = {}

    def finish(ident: str) -> float:
        if ident not in memo:
            task = by_id[ident]
            memo[ident] = max((finish(d) for d in task.get("deps") or []), default=0.0) + float(task[key])
        return memo[ident]

    return max(finish(t["id"]) for t in tasks)


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_percentiles_follow_rule(case):
    got = est().percentiles(case["tasks"], seed=case["seed"], n=case["n"])
    assert set(got) == set(KEYS), f"percentiles phải trả đúng các khoá {KEYS}, đang có {sorted(got)}"
    for key in KEYS:
        assert got[key] == pytest.approx(case["expected"][key], abs=TOL), \
            f"{case['name']}: {key} = {got[key]}, theo quy tắc README phải là {case['expected'][key]}"


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_critical_path(case):
    days, path = est().critical_path(case["tasks"])
    assert days == pytest.approx(case["critical_path_days"], abs=TOL), f"{case['name']}: độ dài đường găng theo `m`"
    assert list(path) == case["critical_path"], f"{case['name']}: đường găng (kể cả luật hoà trong README)"


def test_durations_inverse_cdf():
    u = np.array([0.0, 0.25, 0.5, 0.999999])
    got = est().durations(1, 3, 9, u)
    want = [1.0, 1 + (0.25 * 8 * 2) ** 0.5, 9 - (0.5 * 8 * 6) ** 0.5, 9 - (0.000001 * 8 * 6) ** 0.5]
    assert np.allclose(got, want, atol=1e-12), "durations phải là hàm ngược CDF của phân phối tam giác như README"
    assert np.allclose(est().durations(4, 4, 4, u), [4.0] * 4), "o = p thì mọi mẫu bằng o"
    assert np.allclose(est().durations(2, 2, 6, np.array([0.0, 0.5])), [2.0, 6 - (0.5 * 4 * 4) ** 0.5])


def test_simulate_shape_and_seed():
    tasks = random_tasks(1, 6)
    first = est().simulate(tasks, seed=9, n=500)
    assert len(first) == 500, "simulate trả đúng n mẫu tổng thời gian"
    assert np.array_equal(first, est().simulate(tasks, seed=9, n=500)), "cùng seed phải ra cùng mẫu"
    assert not np.array_equal(first, est().simulate(tasks, seed=10, n=500)), "seed khác phải ra mẫu khác"


@pytest.mark.parametrize("seed", range(20))
def test_percentiles_ordered_and_bounded(seed):
    tasks = random_tasks(seed, 3 + seed % 7)
    got = est().percentiles(tasks, seed=seed, n=3000)
    assert got["p50"] <= got["p80"] <= got["p90"], f"cần P50 ≤ P80 ≤ P90, đang là {got}"
    low, high = path_length(tasks, "o"), path_length(tasks, "p")
    assert low - TOL <= got["p50"] and got["p90"] <= high + TOL, \
        f"mọi percentile phải nằm giữa đường găng theo o ({low}) và theo p ({high}), đang là {got}"


@pytest.mark.parametrize("seed", range(10))
def test_chain_not_faster_than_parallel(seed):
    parallel = [dict(t, deps=[]) for t in random_tasks(100 + seed, 5)]
    chain = [dict(t, deps=[parallel[i - 1]["id"]] if i else []) for i, t in enumerate(parallel)]
    p, c = est().percentiles(parallel, seed=seed, n=4000), est().percentiles(chain, seed=seed, n=4000)
    for key in KEYS:
        assert c[key] >= p[key] - TOL, f"chuỗi tuần tự phải không nhanh hơn song song ({key}: {c[key]} < {p[key]})"


def test_adding_dependency_never_shortens():
    base = [{"id": "a", "o": 1, "m": 2, "p": 5}, {"id": "b", "o": 1, "m": 3, "p": 4}, {"id": "c", "o": 0, "m": 1, "p": 2}]
    more = [base[0], dict(base[1], deps=["a"]), dict(base[2], deps=["b"])]
    s1, s2 = est().simulate(base, seed=4, n=2000), est().simulate(more, seed=4, n=2000)
    assert np.all(s2 >= s1 - TOL), "thêm phụ thuộc thì mẫu tổng thời gian không được ngắn đi (cùng seed, cùng thứ tự việc)"


def test_fixed_estimates_are_exact():
    tasks = [{"id": "a", "o": 2, "m": 2, "p": 2}, {"id": "b", "o": 3, "m": 3, "p": 3, "deps": ["a"]},
             {"id": "c", "o": 4, "m": 4, "p": 4}]
    got = est().percentiles(tasks, seed=1, n=100)
    assert all(got[k] == pytest.approx(5.0, abs=TOL) for k in KEYS), f"o = m = p thì mọi percentile là 5, đang là {got}"


def test_unknown_dependency_named():
    module = est()
    tasks = [{"id": "sso", "o": 1, "m": 2, "p": 3, "deps": ["ldap"]}]
    with pytest.raises(module.UnknownDependencyError) as info:
        module.percentiles(tasks)
    assert info.value.task == "sso" and info.value.dep == "ldap"
    assert "sso" in str(info.value) and "ldap" in str(info.value), "thông báo lỗi phải nêu tên việc và phụ thuộc lạ"
    assert isinstance(info.value, ValueError)


CYCLES = {
    "tu-phu-thuoc": [{"id": "a", "o": 1, "m": 1, "p": 1, "deps": ["a"]}],
    "hai-viec": [{"id": "a", "o": 1, "m": 1, "p": 1, "deps": ["b"]}, {"id": "b", "o": 1, "m": 1, "p": 1, "deps": ["a"]}],
    "vong-trong-do-thi": [
        {"id": "khao-sat", "o": 1, "m": 1, "p": 2},
        {"id": "sso", "o": 1, "m": 2, "p": 3, "deps": ["khao-sat", "acl"]},
        {"id": "acl", "o": 1, "m": 2, "p": 3, "deps": ["nghiem-thu"]},
        {"id": "nghiem-thu", "o": 1, "m": 2, "p": 3, "deps": ["sso"]},
        {"id": "dao-tao", "o": 1, "m": 1, "p": 1, "deps": ["khao-sat"]},
    ],
}


@pytest.mark.parametrize("name", CYCLES)
def test_cycle_named(name):
    module, tasks = est(), CYCLES[name]
    with pytest.raises(module.CycleError) as info:
        module.percentiles(tasks)
    cycle = list(info.value.cycle)
    deps = {t["id"]: set(t.get("deps") or []) for t in tasks}
    assert cycle and len(set(cycle)) == len(cycle), f"`cycle` phải là danh sách id không lặp, đang là {cycle}"
    for i, ident in enumerate(cycle):
        nxt = cycle[(i + 1) % len(cycle)]
        assert nxt in deps.get(ident, set()), f"`cycle` sai: {ident} không phụ thuộc {nxt} ({cycle})"
    assert all(ident in str(info.value) for ident in cycle), "thông báo lỗi phải nêu mọi việc trong chu trình"
    with pytest.raises(module.CycleError):
        module.critical_path(tasks)


@pytest.mark.parametrize("bad", [
    [],
    [{"id": "a", "o": 3, "m": 2, "p": 4}],
    [{"id": "a", "o": 1, "m": 5, "p": 4}],
    [{"id": "a", "o": -1, "m": 0, "p": 1}],
    [{"id": "a", "o": True, "m": 2, "p": 3}],
    [{"id": "a", "o": "1", "m": 2, "p": 3}],
    [{"id": "a", "o": 1, "m": 2, "p": 3}, {"id": "a", "o": 1, "m": 2, "p": 3}],
    [{"o": 1, "m": 2, "p": 3}],
], ids=["rong", "o>m", "m>p", "am", "bool", "chuoi", "id-trung", "thieu-id"])
def test_invalid_input_rejected(bad):
    with pytest.raises(ValueError):
        est().percentiles(bad, seed=1, n=10)


def test_cli_prints_json(tmp_path):
    case = next(c for c in CASES if c["name"] == "kim-cuong")
    source = tmp_path / "tasks.yaml"
    source.write_text(yaml.safe_dump({"tasks": case["tasks"]}, allow_unicode=True), encoding="utf-8")
    run = subprocess.run([sys.executable, str(ex.path("estimate.py")), str(source), "--seed", str(case["seed"]),
                          "--n", str(case["n"])], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, f"CLI thoát {run.returncode}: {run.stderr[-500:]}"
    out = json.loads(run.stdout)
    for key in KEYS:
        assert out[key] == pytest.approx(case["expected"][key], abs=0.006), f"CLI in {key} làm tròn 2 chữ số"
    assert out["critical_path"] == case["critical_path"]


def test_cli_reports_cycle(tmp_path):
    source = tmp_path / "tasks.yaml"
    source.write_text(yaml.safe_dump(CYCLES["hai-viec"]), encoding="utf-8")
    run = subprocess.run([sys.executable, str(ex.path("estimate.py")), str(source)], capture_output=True, text=True,
                         timeout=60)
    assert run.returncode == 1, "dữ liệu sai thì CLI thoát 1"
    assert "a" in run.stderr and "b" in run.stderr and "Traceback" not in run.stderr, \
        "CLI in lỗi một dòng nêu chu trình ra stderr, không in traceback"


@pytest.mark.parametrize("n", [0, -3, True, 2.5])
def test_invalid_n_rejected(n):
    tasks = [{"id": "a", "o": 1, "m": 2, "p": 3}]
    with pytest.raises(ValueError):
        est().simulate(tasks, seed=1, n=n)


@pytest.mark.parametrize("seed", range(10))
def test_validate_returns_topological_order(seed):
    tasks = random_tasks(200 + seed, 8, edge=0.4)
    order = est().validate(tasks)
    assert sorted(order) == list(range(len(tasks))), "validate trả mỗi chỉ số việc đúng một lần"
    position = {tasks[i]["id"]: k for k, i in enumerate(order)}
    for task in tasks:
        for dep in task["deps"]:
            assert position[dep] < position[task["id"]], f"{dep} phải đứng trước {task['id']} trong thứ tự topo"


def test_does_not_use_grader_helper():
    source = ex.path("estimate.py").read_text(encoding="utf-8")
    if "NotImplementedError" in source:
        pytest.skip("estimate.py còn TODO; kiểm này chạy khi bạn đã viết xong các hàm")
    tree = ast.parse(source)
    used = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            used += [a.name for a in node.names if a.name.split(".")[0] == "fdesoft"]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "fdesoft":
            used.append(node.module)
        elif isinstance(node, ast.Name) and node.id == "fdesoft":
            used.append(node.id)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and "fdesoft" in node.value:
            used.append(repr(node.value))
    assert not used, f"estimate.py không được dùng bộ chấm `fdesoft` (thấy {used[0]}); tự viết quy tắc"
