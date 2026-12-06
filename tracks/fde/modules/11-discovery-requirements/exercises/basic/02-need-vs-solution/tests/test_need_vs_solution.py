import re
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
STATEMENTS = HERE / "fixtures" / "statements.md"
SOLUTION = HERE.parents[3] / "solutions" / "basic" / "02-need-vs-solution"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "needs-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
LABELS = {"need", "solution", "constraint"}
LINE = re.compile(r"^(C\d{2}) \| [^|]+ \| .+$")
MIN_NEED = 30
MIN_BODY = 400


def statement_ids() -> list[str]:
    return [m.group(1) for line in STATEMENTS.read_text(encoding="utf-8").splitlines() if (m := LINE.match(line))]


def key() -> dict:
    return yaml.safe_load(KEY.read_text(encoding="utf-8"))


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("needs.md"))


def labels(data: dict) -> dict:
    given = data.get("labels")
    assert isinstance(given, dict), "`labels` phải là mapping mã câu ⇒ nhãn"
    ids = statement_ids()
    assert sorted(given) == ids, f"`labels` phải có đúng {len(ids)} mã {ids[0]}…{ids[-1]}"
    for ident, label in given.items():
        assert label in LABELS, f"{ident}: nhãn {label!r} phải là một trong {sorted(LABELS)}"
    return given


def rewrites(data: dict) -> dict[str, str]:
    items = data.get("rewrites")
    assert isinstance(items, list), "`rewrites` phải là danh sách"
    result = {}
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict) and isinstance(item.get("id"), str), f"rewrites mục {n} cần `id`"
        assert item["id"] not in result, f"rewrites có hai mục cho {item['id']}"
        need = item.get("need")
        assert isinstance(need, str) and len(need.strip()) >= MIN_NEED, \
            f"{item['id']}: `need` cần ít nhất {MIN_NEED} ký tự"
        result[item["id"]] = need
    return result


def contains(text: str, word: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(fdesoft.fold(word))}(?!\w)", fdesoft.fold(text)) is not None


def test_labels_accepted():
    given, accepted = labels(doc()), key()["labels"]
    wrong = [ident for ident, label in given.items() if label not in accepted[ident]]
    assert not wrong, f"{len(wrong)} nhãn chưa bảo vệ được: {sorted(wrong)}. Đọc lại định nghĩa ba nhãn trong README."


def test_rewrites_for_every_solution():
    data = doc()
    given, written = labels(data), rewrites(data)
    solutions = sorted(ident for ident, label in given.items() if label == "solution")
    assert sorted(written) == solutions, \
        f"`rewrites` phải có đúng một mục cho mỗi câu bạn gắn nhãn solution: {solutions}, đang có {sorted(written)}"
    words = key()["solution_words"]
    for ident, need in written.items():
        echoed = [w for w in words.get(ident, []) if contains(need, w)]
        assert not echoed, f"{ident}: nhu cầu viết lại vẫn nhắc giải pháp của câu gốc ({echoed[0]!r})"


def test_needs_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("needs.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân needs.md dưới {MIN_BODY} ký tự: chưa viết")
    need = rubric.pass_score + 2 if use_solution() else None
    outcome = fdesoft.judge_until(text, rubric, model=model, need=need)
    print(outcome.report())
    assert outcome.passed, f"Judge chưa cho đạt (luật chấm lại: đạt ngay lần đầu, hoặc 2 trên 3 lần):\n{outcome.report()}"


def test_needs_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    outcome = fdesoft.judge_until(fdesoft.body(CONTROL), rubric, model=model)
    print(outcome.report())
    assert not outcome.exhausted, f"Hết ngân sách thời gian, chưa kết luận được đối chứng:\n{outcome.report()}"
    assert not outcome.passed, f"Bản mơ hồ vẫn đạt theo luật chấm lại:\n{outcome.report()}"
