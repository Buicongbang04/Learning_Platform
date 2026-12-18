import datetime as dt
import re
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
FACTS = yaml.safe_load((HERE / "fixtures" / "facts.yaml").read_text(encoding="utf-8"))
OPTIONS = {o["id"]: o for o in FACTS["options"]}
SOLUTION = HERE.parents[3] / "solutions" / "basic" / "03-bad-news"
KEY = SOLUTION / "key.yaml"
CONTROL = SOLUTION / "controls" / "email-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
MIN_BODY = 400


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("email.md"))


def as_date(value, field: str) -> dt.date:
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            pass
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    pytest.fail(f"`{field}` phải là ngày YYYY-MM-DD", pytrace=False)


def options() -> list[dict]:
    items = doc().get("options")
    assert isinstance(items, list) and len(items) >= 2, "`options` cần ít nhất 2 phương án"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"options mục {n} phải là mapping {{id, go_live, extra_cost}}"
    return items


def recommended() -> dict:
    data = doc()
    listed = {o.get("id") for o in options()}
    assert data.get("recommended") in listed, "`recommended` phải là `id` của một phương án trong `options`"
    assert data["recommended"] in OPTIONS, "`recommended` phải là id của một phương án trong tình huống"
    return OPTIONS[data["recommended"]]


def test_options_match_situation():
    ids = [o.get("id") for o in options()]
    assert len(ids) == len(set(map(str, ids))), "`options` có phương án lặp"
    for option in options():
        want = OPTIONS.get(option.get("id"))
        assert want, f"`options`: id {option.get('id')!r} không có trong tình huống"
        assert as_date(option.get("go_live"), f"options.{option['id']}.go_live") == want["go_live"], \
            f"options {option['id']}: `go_live` khác tình huống"
        assert option.get("extra_cost") == want["extra_cost"], f"options {option['id']}: `extra_cost` khác tình huống"


def test_new_date_and_impact():
    data = doc()
    chosen = recommended()
    new_date = as_date(data.get("new_date"), "new_date")
    assert new_date == chosen["go_live"], "`new_date` là ngày go-live của phương án đề xuất"
    impact = data.get("impact")
    assert isinstance(impact, dict), "`impact` phải là mapping {delay_days, extra_cost, users}"
    assert impact.get("delay_days") == (new_date - FACTS["original_go_live"]).days, \
        "`impact.delay_days` là số ngày lịch từ go-live cũ tới `new_date`"
    assert impact.get("extra_cost") == chosen["extra_cost"], \
        "`impact.extra_cost` là chi phí phát sinh của phương án đề xuất"
    assert impact.get("users") == FACTS["users"], "`impact.users` là số người dùng phải chờ"


def test_ask():
    ask = doc().get("ask")
    assert isinstance(ask, dict), "`ask` phải là mapping {owner, by}"
    owners = yaml.safe_load(KEY.read_text(encoding="utf-8"))["owners"]
    owner = ask.get("owner")
    assert isinstance(owner, str) and any(fdesoft.fold(o) in fdesoft.fold(owner) for o in owners), \
        "`ask.owner` phải là người có quyền chốt việc này theo tình huống"
    by = as_date(ask.get("by"), "ask.by")
    assert FACTS["as_of"] < by <= FACTS["decision_deadline"], \
        "`ask.by` phải sau hôm nay và không muộn hơn hạn giữ lịch kiểm lại"


def test_body_states_date_and_delay():
    data = doc()
    flat = " ".join(fdesoft.normalize_document(fdesoft.body(ex.path("email.md"))).split())
    new_date = as_date(data.get("new_date"), "new_date")
    delay = (data.get("impact") or {}).get("delay_days")
    missing = [form for form in (new_date.strftime("%d/%m/%Y"), f"{delay} ngày")
               if not re.search(rf"(?<![\d.,]){re.escape(form)}", flat)]
    assert not missing, f"Phần thân chưa nêu theo đúng cách viết README: {missing}"


def test_email_judge():
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("email.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân email.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, rubric)


def test_email_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
