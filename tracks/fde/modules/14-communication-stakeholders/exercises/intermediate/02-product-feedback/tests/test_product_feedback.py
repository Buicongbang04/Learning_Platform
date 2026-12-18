import json
from collections import Counter
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
TICKETS = {t["id"]: t for t in json.loads((HERE / "fixtures" / "tickets.json").read_text(encoding="utf-8"))["tickets"]}
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "02-product-feedback"
LABELS = SOLUTION / "labels.yaml"
CONTROL = SOLUTION / "controls" / "feedback-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
MIN_ISSUES = 3
MIN_TICKETS = 2
MIN_COVERED = 18
MIN_PURITY = 0.8
MIN_PROPOSAL = 20
MIN_BODY = 400


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("feedback.md"))


def hidden() -> dict:
    return yaml.safe_load(LABELS.read_text(encoding="utf-8"))


def issues() -> list[dict]:
    items = doc().get("issues")
    assert isinstance(items, list) and len(items) >= MIN_ISSUES, f"`issues` cần ít nhất {MIN_ISSUES} vấn đề"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"issues mục {n} phải là mapping"
        tickets = item.get("tickets")
        assert isinstance(tickets, list) and len(tickets) >= MIN_TICKETS, \
            f"issues mục {n}: `tickets` cần ít nhất {MIN_TICKETS} mã ticket"
    return items


def topic(item: dict) -> tuple[str, float]:
    labels = hidden()["labels"]
    counts = Counter(labels[t] for t in item["tickets"])
    name, top = counts.most_common(1)[0]
    return name, top / len(item["tickets"])


def test_issue_shape():
    for n, item in enumerate(issues(), 1):
        assert isinstance(item.get("title"), str) and item["title"].strip(), f"issues mục {n}: thiếu `title`"
        proposal = item.get("proposal")
        assert isinstance(proposal, str) and len(proposal.strip()) >= MIN_PROPOSAL, \
            f"issues mục {n}: `proposal` cần ít nhất {MIN_PROPOSAL} ký tự"


def test_tickets_real_and_unique():
    seen = []
    for n, item in enumerate(issues(), 1):
        unknown = [t for t in item["tickets"] if t not in TICKETS]
        assert not unknown, f"issues mục {n}: mã ticket không có trong tickets.json: {unknown}"
        seen += item["tickets"]
    repeated = sorted(t for t, c in Counter(seen).items() if c > 1)
    assert not repeated, f"Một ticket chỉ thuộc một vấn đề; đang lặp: {repeated}"
    assert len(seen) >= MIN_COVERED, f"Các vấn đề mới phủ {len(seen)} ticket, cần ít nhất {MIN_COVERED}"


def test_sites_counted():
    for n, item in enumerate(issues(), 1):
        if all(t in TICKETS for t in item["tickets"]):
            want = len({TICKETS[t]["site"] for t in item["tickets"]})
            assert item.get("sites") == want, f"issues mục {n}: `sites` phải là số khách hàng khác nhau trong `tickets`"


def test_topic_purity():
    names = []
    for n, item in enumerate(issues(), 1):
        assert all(t in TICKETS for t in item["tickets"]), f"issues mục {n}: có mã ticket không có thật"
        name, purity = topic(item)
        assert purity >= MIN_PURITY, (f"issues mục {n}: chỉ {purity:.0%} ticket cùng một chủ đề gốc, cần ≥ "
                                      f"{MIN_PURITY:.0%}; tách hoặc bỏ ticket lạc chủ đề")
        names.append(name)
    assert len(names) == len(set(names)), "Hai vấn đề cùng một chủ đề gốc: gộp lại thành một"


def test_top_priority_defensible():
    first = issues()[0]
    assert all(t in TICKETS for t in first["tickets"]), "issues mục 1: có mã ticket không có thật"
    assert topic(first)[0] in hidden()["top_priority"], \
        "Vấn đề xếp số 1 khó bảo vệ theo cách xếp ưu tiên trong README (số khách, mức chặn việc, tín hiệu mất khách)"


def test_feedback_judge():
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("feedback.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân feedback.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, rubric)


def test_feedback_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
