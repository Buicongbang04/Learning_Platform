from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
EXERCISE = HERE.parent
MODULE = HERE.parents[3]
RUBRIC = EXERCISE / "rubric.yaml"
CONTROL = MODULE / "solutions" / "basic" / "01-decomposition" / "controls" / "decomposition-vague.md"
MAX_DEPTH = 3
MIN_LEAVES = 5
MIN_QUESTIONS = 3
MIN_BODY = 600


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("decomposition.md"))


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def tree_problems(tasks) -> list[str]:
    if not isinstance(tasks, list) or not tasks:
        return ["`tasks` phải là danh sách việc {id, parent, title}"]
    if not all(isinstance(t, dict) for t in tasks):
        return ["mỗi mục của `tasks` phải là mapping {id, parent, title}"]
    ids = [t.get("id") for t in tasks]
    problems = [f"id {i!r} phải là chuỗi khác rỗng" for i in ids if not isinstance(i, str) or not i.strip()]
    problems += [f"id `{i}` lặp" for i in sorted({i for i in ids if isinstance(i, str) and ids.count(i) > 1})]
    problems += [f"`{t.get('id')}`: thiếu `title`" for t in tasks if not isinstance(t.get("title"), str) or not t["title"].strip()]
    if problems:
        return problems
    parent = {t["id"]: t.get("parent") for t in tasks}
    roots = [i for i, p in parent.items() if p is None]
    if len(roots) != 1:
        problems.append(f"cây phải có đúng một gốc (parent: null), đang có {len(roots)}: {roots}")
    problems += [f"`{i}`: parent phải là id (chuỗi) hay null, đang là {p!r}" for i, p in parent.items()
                 if p is not None and not isinstance(p, str)]
    problems += [f"`{i}`: parent `{p}` không có trong `tasks`" for i, p in parent.items()
                 if isinstance(p, str) and p not in parent]
    if problems:
        return problems
    for start in parent:
        seen, node = [], start
        while node is not None:
            if node in seen:
                return [f"vòng cha con: {' -> '.join(seen + [node])}"]
            seen.append(node)
            node = parent[node]
        if len(seen) > MAX_DEPTH:
            problems.append(f"`{start}` ở tầng {len(seen)}, tối đa {MAX_DEPTH} tầng tính cả gốc")
    return problems


def leaves(tasks: list[dict]) -> list[dict]:
    parents = {t.get("parent") for t in tasks}
    return [t for t in tasks if t["id"] not in parents]


def estimate_problems(tasks: list[dict]) -> list[str]:
    problems, leaf_ids = [], {t["id"] for t in leaves(tasks)}
    for t in tasks:
        est = t.get("estimate")
        if t["id"] not in leaf_ids:
            if est is not None:
                problems.append(f"`{t['id']}` có việc con nên không ghi `estimate` (tránh đếm hai lần)")
            continue
        if not (isinstance(est, list) and len(est) == 2 and all(is_number(x) for x in est)):
            problems.append(f"lá `{t['id']}`: `estimate` phải là [min, max] số ngày")
        elif not 0 < est[0] <= est[1]:
            problems.append(f"lá `{t['id']}`: cần 0 < min ≤ max, đang là {est}")
    return problems


def valid_tasks() -> list[dict]:
    tasks = doc().get("tasks")
    problems = tree_problems(tasks)
    assert not problems, "Cây việc chưa hợp lệ:\n" + "\n".join(problems)
    return tasks


def test_tree_valid():
    valid_tasks()


def test_leaf_estimates():
    tasks = valid_tasks()
    assert len(leaves(tasks)) >= MIN_LEAVES, f"cần ít nhất {MIN_LEAVES} việc lá, đang có {len(leaves(tasks))}"
    problems = estimate_problems(tasks)
    assert not problems, "\n".join(problems)


def test_open_questions():
    items = doc().get("open_questions")
    assert isinstance(items, list) and len(items) >= MIN_QUESTIONS, f"`open_questions` cần ít nhất {MIN_QUESTIONS} câu"
    texts = [" ".join(q.split()) for q in items if isinstance(q, str)]
    assert len(texts) == len(items) and all(texts), "mỗi câu hỏi là một chuỗi khác rỗng"
    assert all(q.endswith("?") for q in texts), "mỗi mục của `open_questions` là một câu hỏi, kết thúc bằng dấu `?`"
    assert len({q.lower() for q in texts}) == len(texts), "`open_questions` có câu lặp"


def test_first_milestone_is_leaf():
    tasks = valid_tasks()
    first = doc().get("first_milestone")
    leaf = {t["id"]: t for t in leaves(tasks)}
    assert isinstance(first, str) and first in leaf, f"`first_milestone` phải là id của một việc lá, đang là {first!r}"
    text = " ".join(fdesoft.normalize_document(fdesoft.body(ex.path("decomposition.md"))).split())
    assert leaf[first]["title"] in text, f"phần thân phải nêu tên mốc đầu: \"{leaf[first]['title']}\""


@pytest.mark.parametrize(("tasks", "needle"), [
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "b", "parent": None, "title": "B"}], "một gốc", id="hai-goc"),
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "b", "parent": "c", "title": "B"},
                  {"id": "c", "parent": "b", "title": "C"}], "vòng", id="vong"),
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "b", "parent": "a", "title": "B"},
                  {"id": "c", "parent": "b", "title": "C"}, {"id": "d", "parent": "c", "title": "D"}], "tầng 4", id="sau-4-tang"),
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "b", "parent": "x", "title": "B"}], "không có", id="cha-thieu"),
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "a", "parent": "a", "title": "B"}], "lặp", id="id-lap"),
    pytest.param([{"id": "a", "parent": None, "title": "A"}, {"id": "b", "parent": ["a"], "title": "B"}], "chuỗi", id="cha-la-list"),
])
def test_tree_checker_catches(tasks, needle):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    assert any(needle in p for p in tree_problems(tasks)), tree_problems(tasks)


def test_estimate_checker_catches():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    tasks = [{"id": "a", "parent": None, "title": "A", "estimate": [1, 2]}, {"id": "b", "parent": "a", "title": "B",
             "estimate": [3, 1]}, {"id": "c", "parent": "a", "title": "C", "estimate": [0, 2]}]
    problems = estimate_problems(tasks)
    assert len(problems) == 3, problems


def test_decomposition_judge():
    text = fdesoft.body(ex.path("decomposition.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_decomposition_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
