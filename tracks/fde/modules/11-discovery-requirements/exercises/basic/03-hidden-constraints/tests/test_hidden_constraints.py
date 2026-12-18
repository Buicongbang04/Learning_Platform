import re
import unicodedata
from pathlib import Path

import yaml

import fdesoft
from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
SOURCES = {"P": HERE / "fixtures" / "ho-so-khach.md", "E": HERE / "fixtures" / "email-it.md"}
KEY = HERE.parents[3] / "solutions" / "basic" / "03-hidden-constraints" / "key.yaml"
GROUPS = ("bao_mat", "mua_sam", "it", "phap_ly", "du_lieu")
LINE = re.compile(r"^([PE]\d{2}) \| (.+)$")
MIN_CONSTRAINTS = 8
MIN_QUOTE = 15
MIN_IMPACT = 20


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def source_lines() -> dict[str, str]:
    lines = {}
    for path in SOURCES.values():
        for raw in path.read_text(encoding="utf-8").splitlines():
            if match := LINE.match(raw):
                lines[match.group(1)] = squash(match.group(2))
    return lines


def accepted() -> dict[str, list[str]]:
    return yaml.safe_load(KEY.read_text(encoding="utf-8"))["lines"]


def constraints() -> list[dict]:
    items = fdesoft.frontmatter(ex.path("constraints.md")).get("constraints")
    assert isinstance(items, list) and len(items) >= MIN_CONSTRAINTS, \
        f"`constraints` cần ít nhất {MIN_CONSTRAINTS} mục"
    return items


def test_frontmatter_shape():
    for n, item in enumerate(constraints(), 1):
        assert isinstance(item, dict), f"constraints mục {n} phải là mapping"
        assert item.get("group") in GROUPS, f"constraints mục {n}: `group` phải là một trong {list(GROUPS)}"
        for field, least in (("statement", 1), ("impact", MIN_IMPACT)):
            value = item.get(field)
            assert isinstance(value, str) and len(value.strip()) >= least, \
                f"constraints mục {n}: `{field}` cần là chuỗi ít nhất {least} ký tự"


def test_quotes_anchored():
    lines = source_lines()
    for n, item in enumerate(constraints(), 1):
        line, quote = item.get("line"), item.get("quote")
        assert isinstance(line, str) and line in lines, \
            f"constraints mục {n}: `line` {line!r} không phải mã dòng có trong hồ sơ (P..) hay email (E..)"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, \
            f"constraints mục {n}: `quote` cần ít nhất {MIN_QUOTE} ký tự"
        assert squash(quote) in lines[line], f"constraints mục {n}: `quote` không phải chuỗi con nguyên văn của {line}"


def test_groups_accepted():
    answer = accepted()
    for n, item in enumerate(constraints(), 1):
        line, group = item.get("line"), item.get("group")
        assert line in answer, f"constraints mục {n}: dòng {line} không chứa ràng buộc nào ảnh hưởng tới dự án"
        assert group in answer[line], f"constraints mục {n}: ràng buộc ở {line} khó bảo vệ là nhóm `{group}`"


def test_every_group_covered():
    answer = accepted()
    items = [i for i in constraints() if isinstance(i, dict) and i.get("group") in answer.get(i.get("line"), [])]
    missing = [group for group in GROUPS if not any(i["group"] == group for i in items)]
    assert not missing, f"Chưa có ràng buộc hợp lệ nào cho nhóm: {missing}"
    distinct = {i["line"] for i in items}
    assert len(distinct) >= MIN_CONSTRAINTS, \
        f"Mới có {len(distinct)} dòng nguồn khác nhau chứa ràng buộc hợp lệ, cần ít nhất {MIN_CONSTRAINTS}"
