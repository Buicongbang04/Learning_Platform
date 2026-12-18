import re
from pathlib import Path

import yaml

import fdesoft
from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
DOSSIER = HERE / "fixtures" / "ho-so-du-an.md"
KEY = HERE.parents[3] / "solutions" / "basic" / "01-stakeholder-map" / "key.yaml"
LEVELS = ("high", "low")
APPROACH = {("high", "high"): "manage_closely", ("high", "low"): "keep_satisfied",
            ("low", "high"): "keep_informed", ("low", "low"): "monitor"}
ROLES = ("R", "C", "I")


def codes(prefix: str) -> list[str]:
    text = DOSSIER.read_text(encoding="utf-8")
    return re.findall(rf"^({prefix}\d+) \|", text, re.M)


def key() -> dict:
    return yaml.safe_load(KEY.read_text(encoding="utf-8"))


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("stakeholders.md"))


def stakeholders() -> list[dict]:
    items = doc().get("stakeholders")
    assert isinstance(items, list) and items, "`stakeholders` phải là danh sách, mỗi người trong hồ sơ một mục"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"stakeholders mục {n} phải là mapping"
    return items


def raci() -> list[dict]:
    rows = doc().get("raci")
    assert isinstance(rows, list) and rows, "`raci` phải là danh sách, mỗi quyết định một mục"
    for n, row in enumerate(rows, 1):
        assert isinstance(row, dict), f"raci mục {n} phải là mapping"
    return rows


def test_everyone_mapped_once():
    ids = [item.get("id") for item in stakeholders()]
    people = codes("S")
    assert sorted(i for i in ids if isinstance(i, str)) == sorted(people) and len(ids) == len(people), \
        f"`stakeholders` phải có đúng mỗi mã người trong hồ sơ một lần ({people[0]}…{people[-1]})"


def test_grid_values():
    for item in stakeholders():
        for field in ("influence", "interest"):
            assert item.get(field) in LEVELS, f"{item.get('id')}: `{field}` phải là một trong {list(LEVELS)}"
        want = APPROACH[(item["influence"], item["interest"])]
        assert item.get("approach") == want, \
            f"{item.get('id')}: `approach` không khớp ô của influence/interest theo bảng trong README"


def test_grid_accepted():
    accepted = key()["people"]
    for item in stakeholders():
        person = accepted.get(item.get("id"), {})
        for field in ("influence", "interest"):
            assert item.get(field) in person.get(field, []), \
                f"{item.get('id')}: `{field}: {item.get(field)}` khó bảo vệ từ hồ sơ"


def test_raci_shape():
    rows = raci()
    decisions = codes("D")
    names = [row.get("decision") for row in rows]
    assert sorted(n for n in names if isinstance(n, str)) == sorted(decisions) and len(names) == len(decisions), \
        f"`raci` phải có đúng mỗi quyết định {decisions[0]}…{decisions[-1]} một lần"
    people = set(codes("S"))
    for row in rows:
        where = row["decision"]
        accountable = row.get("A")
        assert isinstance(accountable, str) and accountable in people, \
            f"{where}: `A` phải là đúng một mã người (chuỗi, không phải danh sách)"
        for role in ROLES:
            value = row.get(role, [])
            assert isinstance(value, list) and all(v in people for v in value), \
                f"{where}: `{role}` phải là danh sách mã người có trong hồ sơ"
        assert row.get("R"), f"{where}: cần ít nhất một người `R`"
        seen = [v for role in ROLES for v in row.get(role, [])]
        assert len(seen) == len(set(seen)), f"{where}: một người chỉ giữ một vai trong R, C, I"
        assert accountable not in row.get("C", []) + row.get("I", []), \
            f"{where}: người `A` không đồng thời là `C` hay `I`"


def test_accountable_has_authority():
    accepted = key()["accountable"]
    for row in raci():
        assert row.get("A") in accepted.get(row.get("decision"), []), \
            f"{row.get('decision')}: người `A` không có quyền quyết định việc này theo hồ sơ"
