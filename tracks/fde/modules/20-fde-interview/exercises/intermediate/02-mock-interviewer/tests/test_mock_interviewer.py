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
MAX_SHARED = 0.25
VIETNAMESE_SYLLABLE = re.compile(r"(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdghklmnpqrstvx])?[aeiouy]{1,3}(ch|ng|nh|[cmnpt])?")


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


def grams(tokens: list[str]) -> set[tuple[str, ...]]:
    return {tuple(tokens[i:i + NGRAM]) for i in range(len(tokens) - NGRAM + 1)}


def pairs(tokens: list[str]) -> set[tuple[str, str]]:
    return {(a, b) for a, b in zip(tokens, tokens[1:]) if not (a in fdesoft.STOPWORDS and b in fdesoft.STOPWORDS)}


def decision_words(text: str) -> set[str]:
    return {fdesoft.fold(t) for t in re.findall(r"\w+", text)
            if re.search(r"\d", t) or (t.isascii() and not VIETNAMESE_SYLLABLE.fullmatch(fdesoft.fold(t)))}


def overlap_problems(persona_path: Path, exercise: Path, solution: Path) -> list[str]:
    persona, rubric = fdesoft.load_persona(persona_path), fdesoft.Rubric.load(exercise / "rubric.yaml")
    fields = [("name", persona.name), ("role", persona.role), ("background", persona.background), ("style", persona.style)]
    fields += [(f"{h.id}.topic", h.topic) for h in persona.hidden] + [(f"{h.id}.reveal", h.reveal) for h in persona.hidden]
    public = words((exercise / "README.md").read_text(encoding="utf-8"))
    facts = public + [w for h in persona.hidden for w in words(h.reveal)]
    samples = [fdesoft.body(f) for f in sorted(solution.glob("*.md")) if f.name != "SOLUTION.md"]
    sample_grams = set().union(*(grams(words(t)) for t in samples)) - grams(public) - set().union(
        *(grams(words(h.reveal)) for h in persona.hidden))
    decisions = set().union(*(decision_words(t) for t in samples)) - set(facts)
    problems = []
    for name, text in fields:
        mine = words(text)
        for item in rubric.items:
            crit = words(item.criterion)
            if grams(crit) & grams(mine):
                problems.append(f"{name}/{item.id}: chung một cụm {NGRAM} từ với tiêu chí")
            wanted = pairs(crit)
            shared = wanted & pairs(mine)
            if wanted and len(shared) / len(wanted) > MAX_SHARED:
                problems.append(f"{name}/{item.id}: {len(shared)}/{len(wanted)} cặp từ liền nhau của tiêu chí có trong persona")
        if grams(mine) & sample_grams:
            problems.append(f"{name}: chung một cụm {NGRAM} từ với bài mẫu")
        leaked = sorted(set(mine) & decisions)
        if leaked:
            problems.append(f"{name}: chứa từ hay con số quyết định của bài mẫu không có trong dữ kiện: {leaked}")
    return problems


def persona_pairs() -> list[tuple[Path, Path, Path]]:
    personas = sorted((MODULE / "solutions").rglob("*.persona"))
    return [(p, MODULE / "exercises" / p.parent.relative_to(MODULE / "solutions"), p.parent) for p in personas]


def test_interviewer_persona_disjoint_from_rubric():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm trên persona trong solutions/, chỉ chạy với SOLUTION=1")
    pairs = persona_pairs()
    assert pairs, "module 20 phải có persona"
    problems = [f"{persona.name}: {p}" for persona, exercise, solution in pairs
                for p in overlap_problems(persona, exercise, solution)]
    assert not problems, "Persona mang nội dung của tiêu chí chấm hay bài mẫu:\n" + "\n".join(problems)


LEAKS = {
    "chep-tieu-chi": ("reveal", "Đáp án: {criterion}"),
    "dien-dat-lai-tieu-chi": ("reveal", "Khi đường truyền tới các điểm xa bị đứt, hệ thống vẫn cần cho người dùng biết họ đang thấy gì."),
    "lua-chon-thiet-ke-trong-style": ("style", "Nếu được hỏi thì gợi ý pgvector với hai GPU L40S chạy Docker Compose."),
    "chep-cau-bai-mau-vao-topic": ("topic", "Mô hình 8B lượng tử hoá và kho vector pgvector chạy trong phòng máy trụ sở."),
}


@pytest.mark.parametrize("leak", list(LEAKS))
def test_disjoint_check_catches_leak(leak, tmp_path):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    field, text = LEAKS[leak]
    text = text.format(criterion=fdesoft.Rubric.load(RUBRIC).items[0].criterion)
    values = {"style": "Ngắn.", "topic": "Mạng.", "reveal": "Có 8 phòng khám ở tỉnh."} | {field: text}
    leaked = (f"name: X\nrole: người phỏng vấn\nbackground: Tôi hỏi.\nstyle: '{values['style']}'\nmax_turns: 5\nhidden:\n"
              f"- id: x1\n  topic: '{values['topic']}'\n  reveal: '{values['reveal']}'\n  keywords: [mạng]\n")
    path = tmp_path / "leak.persona"
    path.write_text(fdesoft.encode_persona(leaked), encoding="utf-8")
    problems = overlap_problems(path, EXERCISE, SOLUTION)
    assert problems, f"bộ kiểm phải bắt rò rỉ `{leak}`"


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
