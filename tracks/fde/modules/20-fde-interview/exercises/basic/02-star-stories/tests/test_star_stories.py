import re
from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
EXERCISE = HERE.parent
MODULE = HERE.parents[3]
RUBRIC = EXERCISE / "rubric.yaml"
CONTROL = MODULE / "solutions" / "basic" / "02-star-stories" / "controls" / "stories-vague.md"
COMPETENCIES = {"customer-obsession", "ownership", "ambiguity", "conflict", "delivery-under-pressure", "learning"}
STORIES = 4
MIN_STORY = 300
MAX_STORY = 900
SAMPLE_NEED = 3


def squash(text: str) -> str:
    return " ".join(text.split())


def stories() -> list[dict]:
    items = fdesoft.frontmatter(ex.path("stories.md")).get("stories")
    assert isinstance(items, list) and len(items) == STORIES, f"`stories` cần đúng {STORIES} câu chuyện"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"stories mục {n} phải là mapping {{title, competency, result}}"
        for key in ("title", "competency", "result"):
            assert isinstance(item.get(key), str) and item[key].strip(), f"stories mục {n}: thiếu `{key}`"
    return items


def sections(path: Path) -> dict[str, str]:
    text = fdesoft.normalize_document(fdesoft.body(path))
    parts = re.split(r"(?m)^## ", text)[1:]
    return {squash(p.split("\n", 1)[0]): squash(p.split("\n", 1)[1] if "\n" in p else "") for p in parts}


def test_competencies():
    got = [item["competency"] for item in stories()]
    unknown = [c for c in got if c not in COMPETENCIES]
    assert not unknown, f"`competency` phải thuộc {sorted(COMPETENCIES)}, đang có {unknown}"
    assert len(set(got)) == STORIES, f"mỗi câu chuyện một competency khác nhau, đang là {got}"


def test_results_have_numbers():
    missing = [item["title"] for item in stories() if not re.search(r"\d", item["result"])]
    assert not missing, f"`result` phải có con số: {missing}"


def test_sections_match_stories():
    found = sections(ex.path("stories.md"))
    titles = [squash(item["title"]) for item in stories()]
    assert list(found) == titles, f"phần thân cần đúng các mục `## <title>` theo thứ tự frontmatter: {titles}, đang là {list(found)}"
    for title, text in found.items():
        assert MIN_STORY <= len(text) <= MAX_STORY, \
            f"`{title}`: {len(text)} ký tự, cần {MIN_STORY}–{MAX_STORY} (khoảng hai phút nói)"


@pytest.mark.parametrize("n", range(STORIES), ids=[f"cau-{n + 1}" for n in range(STORIES)])
def test_story_judge(n):
    found = list(sections(ex.path("stories.md")).items())
    if len(found) <= n or len(found[n][1]) < MIN_STORY:
        pytest.fail(f"Câu chuyện {n + 1} chưa viết (cần mục `## ` thứ {n + 1} dài ≥ {MIN_STORY} ký tự)")
    title, text = found[n]
    fdesoft.advise(f"## {title}\n\n{text}", fdesoft.Rubric.load(RUBRIC), need=SAMPLE_NEED if use_solution() else None)


def test_story_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    title, text = next(iter(sections(CONTROL).items()))
    fdesoft.advise(f"## {title}\n\n{text}", fdesoft.Rubric.load(RUBRIC), expect="fail")
