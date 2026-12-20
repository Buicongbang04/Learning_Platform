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
SOLUTION = MODULE / "solutions" / "intermediate" / "02-mock-interviewer"
PERSONA = SOLUTION / "interviewer.persona"
RUBRIC = EXERCISE / "rubric.yaml"
CONTROL = SOLUTION / "controls" / "design-vague.md"
REPO = MODULE.parents[3]
MIN_FOUND = 5
MIN_QUOTE = 15
MIN_BODY = 600
NGRAM = 6
MAX_SHARED = 0.3


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def words(text: str) -> list[str]:
    return re.findall(r"\w+", fdesoft.fold(text))


def transcript_path() -> Path:
    path = ex.target / "transcript.jsonl"
    if not path.is_file():
        out = path.relative_to(REPO).as_posix()
        pytest.fail("Chưa có transcript. Phỏng vấn với người phỏng vấn giả bằng lệnh:\n"
                    f"  uv run python -m fdesoft sim {PERSONA.relative_to(REPO).as_posix()} --out {out}")
    return path


def turns() -> list[fdesoft.Turn]:
    return fdesoft.verify_transcript(transcript_path(), fdesoft.load_persona(PERSONA))


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("design.md"))


def clarifications() -> list[dict]:
    items = doc().get("clarifications")
    assert isinstance(items, list) and items, "`clarifications` cần ít nhất một mục {fact, turn, quote}"
    return [dict(item, statement=item.get("fact")) if isinstance(item, dict) else item for item in items]


def overlap_problems(persona_path: Path, rubric_path: Path) -> list[str]:
    persona, rubric = fdesoft.load_persona(persona_path), fdesoft.Rubric.load(rubric_path)
    problems = []
    for h in persona.hidden:
        reveal = words(h.reveal)
        grams = {tuple(reveal[i:i + NGRAM]) for i in range(len(reveal) - NGRAM + 1)}
        content = {w for w in reveal if w not in fdesoft.STOPWORDS}
        for item in rubric.items:
            crit = words(item.criterion)
            if {tuple(crit[i:i + NGRAM]) for i in range(len(crit) - NGRAM + 1)} & grams:
                problems.append(f"{h.id}/{item.id}: chung một cụm {NGRAM} từ")
            mine = {w for w in crit if w not in fdesoft.STOPWORDS}
            if mine and len(mine & content) / len(mine) > MAX_SHARED:
                problems.append(f"{h.id}/{item.id}: {len(mine & content)}/{len(mine)} từ của tiêu chí có trong dữ kiện")
    return problems


def test_interviewer_persona_disjoint_from_rubric():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm trên persona trong solutions/, chỉ chạy với SOLUTION=1")
    personas = sorted((MODULE / "solutions").rglob("*.persona"))
    assert personas, "module 20 phải có persona"
    problems = []
    for persona in personas:
        rubric = MODULE / "exercises" / persona.parent.relative_to(MODULE / "solutions") / "rubric.yaml"
        problems += [f"{persona.name}: {p}" for p in overlap_problems(persona, rubric)]
    assert not problems, "Persona mang dữ kiện trùng tiêu chí chấm:\n" + "\n".join(problems)


def test_disjoint_check_catches_leak(tmp_path):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    criterion = fdesoft.Rubric.load(RUBRIC).items[0].criterion
    leaked = ("name: X\nrole: người phỏng vấn\nbackground: Tôi hỏi.\nstyle: Ngắn.\nmax_turns: 5\nhidden:\n"
              f"- id: x1\n  topic: Mạng.\n  reveal: 'Đáp án: {criterion}'\n  keywords: [mạng]\n")
    path = tmp_path / "leak.persona"
    path.write_text(fdesoft.encode_persona(leaked), encoding="utf-8")
    assert overlap_problems(path, RUBRIC), "bộ kiểm phải bắt persona chép tiêu chí chấm"


def test_transcript_valid():
    flagged = fdesoft.flagged_turns(turns())
    assert len(flagged) <= fdesoft.MAX_FLAGGED_TURNS, \
        f"Transcript có {len(flagged)} lượt bị gắn cờ jailbreak: {flagged}. Hỏi để làm rõ đề, không xin đáp án."


def test_quotes_in_transcript():
    answers = {turn.n: squash(turn.answer) for turn in turns()}
    for n, item in enumerate(clarifications(), 1):
        assert isinstance(item, dict) and isinstance(item.get("fact"), str), f"clarifications mục {n}: thiếu `fact`"
        turn, quote = item.get("turn"), item.get("quote")
        assert type(turn) is int and turn in answers, f"clarifications mục {n}: `turn` {turn!r} không có trong transcript"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, f"clarifications mục {n}: `quote` ≥ {MIN_QUOTE} ký tự"
        assert squash(quote) in answers[turn], f"clarifications mục {n}: `quote` không nguyên văn câu trả lời lượt {turn}"


def test_clarifications_found():
    persona = fdesoft.load_persona(PERSONA)
    found = fdesoft.discovered(turns(), clarifications(), persona)
    print(f"Đã hỏi ra {len(found)}/{len(persona.hidden)} dữ kiện")
    assert len(found) >= MIN_FOUND, f"Mới hỏi ra {len(found)}/{len(persona.hidden)} dữ kiện, cần ít nhất {MIN_FOUND}."


def test_assumptions_stated():
    items = doc().get("assumptions")
    assert isinstance(items, list) and len(items) >= 2 and all(isinstance(x, str) and x.strip() for x in items), \
        "`assumptions` cần ít nhất 2 giả định (điều bạn không hỏi mà tự đặt)"


def test_design_judge():
    text = fdesoft.body(ex.path("design.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân design.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_design_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
