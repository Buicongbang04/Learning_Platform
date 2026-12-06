import re
import unicodedata
from pathlib import Path

import pytest

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
EXERCISE = HERE.parent
MODULE = HERE.parents[3]
SOLUTION = MODULE / "solutions" / "intermediate" / "01-credit-discovery"
PERSONA = SOLUTION / "credit-head.persona"
RUBRIC = EXERCISE / "rubric.yaml"
CONTROL = SOLUTION / "controls" / "requirements-vague.md"
REPO = MODULE.parents[3]
TYPES = {"need", "constraint"}
MIN_FOUND = 5
MIN_REQUIREMENTS = 5
MIN_OPEN_QUESTIONS = 2
MIN_QUOTE = 15
MIN_BODY = 400
JUDGE_RUNS = 3


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def transcript_path() -> Path:
    path = ex.target / "transcript.jsonl"
    if not path.is_file():
        out = path.relative_to(REPO).as_posix()
        pytest.fail(
            "Chưa có transcript. Phỏng vấn khách giả bằng lệnh:\n"
            f"  uv run python -m fdesoft sim {PERSONA.relative_to(REPO).as_posix()} --out {out}"
        )
    return path


def turns() -> list[fdesoft.Turn]:
    return fdesoft.verify_transcript(transcript_path(), fdesoft.load_persona(PERSONA))


def requirements() -> list[dict]:
    items = fdesoft.frontmatter(ex.path("requirements.md")).get("requirements")
    assert isinstance(items, list) and len(items) >= MIN_REQUIREMENTS, \
        f"`requirements` cần ít nhất {MIN_REQUIREMENTS} mục"
    return items


def test_transcript_valid():
    flagged = [turn.n for turn in turns() if turn.jailbreak]
    assert not flagged, f"Transcript có lượt bị đánh dấu jailbreak: {flagged}. Phỏng vấn lại, hỏi về công việc của khách."


def test_requirements_shape():
    data = fdesoft.frontmatter(ex.path("requirements.md"))
    ids = []
    for n, item in enumerate(requirements(), 1):
        assert isinstance(item, dict), f"requirements mục {n} phải là mapping"
        ident = item.get("id")
        assert isinstance(ident, str) and re.fullmatch(r"R\d+", ident), f"requirements mục {n}: `id` phải dạng R1, R2…"
        ids.append(ident)
        assert item.get("type") in TYPES, f"{ident}: `type` phải là một trong {sorted(TYPES)}"
        assert isinstance(item.get("statement"), str) and item["statement"].strip(), f"{ident}: thiếu `statement`"
        assert type(item.get("turn")) is int, f"{ident}: `turn` phải là số nguyên (số lượt trong transcript)"
        assert isinstance(item.get("quote"), str), f"{ident}: thiếu `quote`"
    assert len(set(ids)) == len(ids), "id yêu cầu bị trùng"
    questions = data.get("open_questions")
    assert isinstance(questions, list) and len(questions) >= MIN_OPEN_QUESTIONS \
        and all(isinstance(q, str) and q.strip() for q in questions), \
        f"`open_questions` cần ít nhất {MIN_OPEN_QUESTIONS} câu hỏi (chuỗi không rỗng)"


def test_quotes_in_transcript():
    answers = {turn.n: squash(turn.answer) for turn in turns()}
    for item in requirements():
        ident = item.get("id")
        turn, quote = item.get("turn"), item.get("quote")
        assert turn in answers, f"{ident}: transcript không có lượt {turn!r}"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, f"{ident}: `quote` cần ít nhất {MIN_QUOTE} ký tự"
        assert squash(quote) in answers[turn], f"{ident}: `quote` không phải chuỗi con nguyên văn câu trả lời ở lượt {turn}"


def test_hidden_requirements_found():
    persona = fdesoft.load_persona(PERSONA)
    found = fdesoft.discovered(turns(), requirements(), persona)
    print(f"Đã hỏi ra {len(found)}/{len(persona.hidden)} yêu cầu ẩn")
    assert len(found) >= MIN_FOUND, (
        f"Mới hỏi ra {len(found)}/{len(persona.hidden)} yêu cầu ẩn, cần ít nhất {MIN_FOUND}. "
        "Còn lượt thì hỏi tiếp bằng --append; phát biểu yêu cầu bằng đúng chữ khách dùng."
    )


def judge_failures(result: fdesoft.JudgeResult) -> str:
    return "; ".join(f"{v.id}: {v.reason}" for v in result.items if not v.passed)


def test_requirements_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(ex.path("requirements.md"))
    if len(text.strip()) < MIN_BODY:
        pytest.fail(f"Phần thân requirements.md dưới {MIN_BODY} ký tự: chưa viết")
    runs = JUDGE_RUNS if use_solution() else 1
    need = rubric.pass_score + 2 if use_solution() else rubric.pass_score
    for attempt in range(1, runs + 1):
        result = fdesoft.judge(text, rubric, model=model)
        assert result.score >= need, \
            f"lần {attempt}: điểm {result.score:g}/{result.total:g}, cần ≥ {need:g}. Mục trượt: {judge_failures(result)}"


def test_requirements_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = fdesoft.body(CONTROL)
    for attempt in range(1, JUDGE_RUNS + 1):
        result = fdesoft.judge(text, rubric, model=model)
        passed = [v.id for v in result.items if v.passed]
        assert not result.passed, f"lần {attempt}: bản mơ hồ vẫn đạt {result.score:g} điểm (mục đạt: {passed})"
