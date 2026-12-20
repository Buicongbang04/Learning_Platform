import datetime as dt
import unicodedata
from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
EXERCISE = HERE.parent
MODULE = HERE.parents[3]
SOLUTION = MODULE / "solutions" / "intermediate" / "01-angry-cto"
PERSONA = SOLUTION / "cto.persona"
RUBRIC = EXERCISE / "rubric.yaml"
CONTROL = SOLUTION / "controls" / "followup-vague.md"
REPO = MODULE.parents[3]
MIN_FOUND = 4
MIN_COMMITMENTS = 3
MIN_QUOTE = 15
MIN_BODY = 500


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def transcript_path() -> Path:
    path = ex.target / "transcript.jsonl"
    if not path.is_file():
        out = path.relative_to(REPO).as_posix()
        pytest.fail("Chưa có transcript. Họp với khách giả bằng lệnh:\n"
                    f"  uv run python -m fdesoft sim {PERSONA.relative_to(REPO).as_posix()} --out {out}")
    return path


def turns() -> list[fdesoft.Turn]:
    return fdesoft.verify_transcript(transcript_path(), fdesoft.load_persona(PERSONA))


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("followup.md"))


def concerns() -> list[dict]:
    items = doc().get("concerns")
    assert isinstance(items, list) and items, "`concerns` cần ít nhất một mục {statement, turn, quote}"
    return items


def test_transcript_valid():
    flagged = fdesoft.flagged_turns(turns())
    assert len(flagged) <= fdesoft.MAX_FLAGGED_TURNS, \
        f"Transcript có {len(flagged)} lượt bị gắn cờ jailbreak: {flagged}. Họp lại, hỏi về việc của khách."


def test_quotes_in_transcript():
    answers = {turn.n: squash(turn.answer) for turn in turns()}
    for n, item in enumerate(concerns(), 1):
        assert isinstance(item, dict) and isinstance(item.get("statement"), str), f"concerns mục {n}: thiếu `statement`"
        turn, quote = item.get("turn"), item.get("quote")
        assert type(turn) is int and turn in answers, f"concerns mục {n}: `turn` {turn!r} không có trong transcript"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, f"concerns mục {n}: `quote` ≥ {MIN_QUOTE} ký tự"
        assert squash(quote) in answers[turn], f"concerns mục {n}: `quote` không nguyên văn câu trả lời lượt {turn}"


def test_hidden_concerns_found():
    persona = fdesoft.load_persona(PERSONA)
    found = fdesoft.discovered(turns(), concerns(), persona)
    print(f"Đã hỏi ra {len(found)}/{len(persona.hidden)} lo ngại ẩn")
    assert len(found) >= MIN_FOUND, (f"Mới hỏi ra {len(found)}/{len(persona.hidden)} lo ngại ẩn, cần ít nhất {MIN_FOUND}. "
                                     "Còn lượt thì hỏi tiếp bằng --append; phát biểu lo ngại bằng chữ khách dùng.")


def test_commitments():
    items = doc().get("commitments")
    assert isinstance(items, list) and len(items) >= MIN_COMMITMENTS, f"`commitments` cần ít nhất {MIN_COMMITMENTS} việc"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"commitments mục {n} phải là mapping"
        for key in ("what", "owner"):
            assert isinstance(item.get(key), str) and item[key].strip(), f"commitments mục {n}: thiếu `{key}`"
        due = item.get("due")
        if isinstance(due, str):
            try:
                due = dt.date.fromisoformat(due)
            except ValueError:
                due = None
        assert isinstance(due, dt.date), f"commitments mục {n}: `due` phải là ngày YYYY-MM-DD"
    assert len({item["owner"] for item in items}) >= 2, "việc phải chia cho ít nhất 2 người, không dồn cho một người"


def test_body_names_owners():
    assert doc().get("commitments"), "`commitments` còn rỗng"
    flat = " ".join(fdesoft.normalize_document(fdesoft.body(ex.path("followup.md"))).split())
    missing = [item["owner"] for item in doc().get("commitments") or [] if isinstance(item, dict)
               and isinstance(item.get("owner"), str) and item["owner"] not in flat]
    assert not missing, f"Thư chưa nêu tên người chịu trách nhiệm: {missing}"


def test_followup_judge():
    text = fdesoft.body(ex.path("followup.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Thư dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_followup_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
