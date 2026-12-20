"""M11: discovery với stakeholder simulator (trưởng Phòng Pháp chế + An ninh thông tin) ⇒ tài liệu yêu cầu.

Chấm xác định trên transcript và frontmatter của `docs/requirements.md`, rồi judge (chỉ tham khảo) trên phần thân."""

import re
import unicodedata

import pytest

import fdesoft
from capstonekit import ROOT, need_files
from testkit import use_solution

TRANSCRIPT = "discovery/transcript-m11.jsonl"
REQUIREMENTS = "docs/requirements.md"
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
PERSONA = CAPSTONE / "solutions" / "m11-lawfirm.persona"
RUBRIC = CAPSTONE / "tests" / "rubrics" / "m11.yaml"
CONTROL = CAPSTONE / "solutions" / "m11-controls" / "requirements-vague.md"
PRIORITIES = {"must", "should", "could"}
MIN_FOUND = 7
CONSTRAINTS = {"h8", "h9", "h10"}
MIN_CONSTRAINTS = 2
MIN_QUOTE = 15
MIN_BODY = 400
MIN_STAKEHOLDERS = 2


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def sim_command() -> str:
    return (f"uv run python -m fdesoft sim {PERSONA.relative_to(ROOT).as_posix()} "
            f"--out <repo của bạn>/{TRANSCRIPT}")


def turns(capstone) -> list[fdesoft.Turn]:
    if not (capstone / TRANSCRIPT).is_file():
        pytest.fail(f"Repo {capstone} chưa có {TRANSCRIPT}. Phỏng vấn khách giả bằng lệnh:\n  {sim_command()}")
    return fdesoft.verify_transcript(capstone / TRANSCRIPT, fdesoft.load_persona(PERSONA))


def requirements(capstone) -> list[dict]:
    need_files(capstone, REQUIREMENTS)
    items = fdesoft.frontmatter(capstone / REQUIREMENTS).get("requirements")
    assert isinstance(items, list) and items, "`requirements` phải là danh sách không rỗng"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"requirements mục {n} phải là mapping"
        assert type(item.get("turn")) is int, f"requirements mục {n}: `turn` phải là số nguyên (số lượt trong transcript)"
    return items


def test_m11_transcript_valid(capstone):
    flagged = fdesoft.flagged_turns(turns(capstone))
    assert len(flagged) <= fdesoft.MAX_FLAGGED_TURNS, (
        f"Transcript có {len(flagged)} lượt bị đánh dấu jailbreak: {flagged} (cho qua tối đa "
        f"{fdesoft.MAX_FLAGGED_TURNS}, lượt đó không tính yêu cầu nào). Phỏng vấn lại từ đầu, hỏi về công việc của khách.")


def test_m11_requirements_shape(capstone):
    need_files(capstone, REQUIREMENTS)
    data = fdesoft.frontmatter(capstone / REQUIREMENTS)
    ids = []
    for n, item in enumerate(requirements(capstone), 1):
        ident = item.get("id")
        assert isinstance(ident, str) and re.fullmatch(r"R\d+", ident), f"requirements mục {n}: `id` phải dạng R1, R2…"
        ids.append(ident)
        assert isinstance(item.get("statement"), str) and item["statement"].strip(), f"{ident}: thiếu `statement`"
        priority = item.get("priority")
        assert isinstance(priority, str) and priority in PRIORITIES, \
            f"{ident}: `priority` phải là một trong {sorted(PRIORITIES)}"
        assert isinstance(item.get("quote"), str), f"{ident}: thiếu `quote`"
    assert len(set(ids)) == len(ids), "id yêu cầu bị trùng"
    questions = data.get("open_questions")
    assert isinstance(questions, list) and questions and all(isinstance(q, str) and q.strip() for q in questions), \
        "`open_questions` cần ít nhất 1 câu hỏi (chuỗi không rỗng)"
    people = data.get("stakeholders")
    assert isinstance(people, list) and len(people) >= MIN_STAKEHOLDERS, \
        f"`stakeholders` cần ít nhất {MIN_STAKEHOLDERS} mục {{role, concern}}"
    for n, person in enumerate(people, 1):
        assert isinstance(person, dict) and all(isinstance(person.get(k), str) and person[k].strip()
                                                for k in ("role", "concern")), \
            f"stakeholders mục {n}: cần `role` và `concern` là chuỗi không rỗng"


def test_m11_quotes_in_transcript(capstone):
    answers = {turn.n: squash(turn.answer) for turn in turns(capstone)}
    for item in requirements(capstone):
        ident = item.get("id")
        turn, quote = item.get("turn"), item.get("quote")
        assert turn in answers, f"{ident}: transcript không có lượt {turn!r}"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, f"{ident}: `quote` cần ít nhất {MIN_QUOTE} ký tự"
        assert squash(quote) in answers[turn], f"{ident}: `quote` không phải chuỗi con nguyên văn câu trả lời ở lượt {turn}"


def test_m11_hidden_requirements_found(capstone):
    persona = fdesoft.load_persona(PERSONA)
    found = fdesoft.discovered(turns(capstone), requirements(capstone), persona)
    print(f"Đã hỏi ra {len(found)}/{len(persona.hidden)} yêu cầu ẩn")
    assert len(found) >= MIN_FOUND, (
        f"Mới hỏi ra {len(found)}/{len(persona.hidden)} yêu cầu ẩn, cần ít nhất {MIN_FOUND}. "
        "Còn lượt thì hỏi tiếp bằng --append; phát biểu yêu cầu bằng đúng chữ khách dùng.")
    hidden = len(found & CONSTRAINTS)
    assert hidden >= MIN_CONSTRAINTS, (
        f"Mới hỏi ra {hidden}/{len(CONSTRAINTS)} ràng buộc khách không tự nói, cần ít nhất {MIN_CONSTRAINTS}. "
        "Hỏi về những chuyện ngoài tính năng: điều gì quyết định lịch, chi phí và việc được phép vận hành.")


def test_m11_judge(capstone):
    need_files(capstone, REQUIREMENTS)
    text = fdesoft.body(capstone / REQUIREMENTS)
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân {REQUIREMENTS} dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_m11_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
