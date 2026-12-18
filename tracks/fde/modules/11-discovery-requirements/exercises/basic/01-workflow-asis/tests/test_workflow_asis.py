import re
import unicodedata
from pathlib import Path

import yaml

import fdesoft
from testkit import Exercise

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
TRANSCRIPT = HERE / "fixtures" / "interview-vattu.md"
KEY = HERE.parents[3] / "solutions" / "basic" / "01-workflow-asis" / "key.yaml"
LINE = re.compile(r"^(L\d{2}) \| ([^|]+?) \| (.+)$")
INTERVIEWER = "Minh (FDE)"
MIN_QUOTE = 15
MIN_STEPS = 8
MIN_WAITS = 3


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def transcript() -> dict[str, tuple[str, str]]:
    lines = {}
    for raw in TRANSCRIPT.read_text(encoding="utf-8").splitlines():
        match = LINE.match(raw)
        if match:
            lines[match.group(1)] = (match.group(2).strip(), squash(match.group(3)))
    return lines


def key() -> dict:
    return yaml.safe_load(KEY.read_text(encoding="utf-8"))


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("workflow-asis.md"))


def names(data: dict, field: str) -> list[str]:
    items = data.get(field)
    assert isinstance(items, list) and items, f"`{field}` phải là danh sách không rỗng"
    result = []
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"].strip(), \
            f"`{field}` mục {n} cần `name` là chuỗi không rỗng"
        result.append(item["name"].strip())
    assert len(set(result)) == len(result), f"`{field}` có tên trùng nhau"
    return result


def mentions(name: str, aliases: list[str]) -> bool:
    folded = fdesoft.fold(name)
    return any(re.search(rf"(?<!\w){re.escape(fdesoft.fold(alias))}(?!\w)", folded) for alias in aliases)


def anchored(item: dict, label: str, lines: dict[str, tuple[str, str]]) -> str:
    line, quote = item.get("line"), item.get("quote")
    assert isinstance(line, str) and line in lines, f"{label}: `line` {line!r} không phải mã lượt nói có trong transcript"
    speaker, text = lines[line]
    assert speaker != INTERVIEWER, f"{label}: {line} là câu hỏi của người phỏng vấn, không phải bằng chứng từ khách"
    assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE, f"{label}: `quote` cần ít nhất {MIN_QUOTE} ký tự"
    assert squash(quote) in text, f"{label}: `quote` không phải chuỗi con nguyên văn của lượt {line}"
    return line


def steps(data: dict) -> list[dict]:
    items = data.get("steps")
    assert isinstance(items, list) and len(items) >= MIN_STEPS, f"`steps` cần ít nhất {MIN_STEPS} bước"
    return items


def test_frontmatter_shape():
    data = doc()
    actors, systems = set(names(data, "actors")), set(names(data, "systems"))
    ids = []
    for n, step in enumerate(steps(data), 1):
        assert isinstance(step, dict), f"steps mục {n} phải là mapping"
        ident = step.get("id")
        assert isinstance(ident, str) and re.fullmatch(r"S\d+", ident), f"steps mục {n}: `id` phải dạng S1, S2…"
        ids.append(ident)
        assert step.get("actor") in actors, f"{ident}: `actor` {step.get('actor')!r} không có trong `actors`"
        assert step.get("system") in systems, f"{ident}: `system` {step.get('system')!r} không có trong `systems`"
        assert isinstance(step.get("action"), str) and step["action"].strip(), f"{ident}: thiếu `action`"
    assert len(set(ids)) == len(ids), "id bước bị trùng"
    waits = data.get("waits")
    assert isinstance(waits, list) and len(waits) >= MIN_WAITS, f"`waits` cần ít nhất {MIN_WAITS} điểm chờ"
    for n, wait in enumerate(waits, 1):
        assert isinstance(wait, dict), f"waits mục {n} phải là mapping"
        assert wait.get("after") in ids, f"waits mục {n}: `after` {wait.get('after')!r} không phải id bước"
        assert isinstance(wait.get("duration"), str) and wait["duration"].strip(), f"waits mục {n}: thiếu `duration`"


def test_quotes_anchored():
    data, lines = doc(), transcript()
    for n, step in enumerate(steps(data), 1):
        anchored(step, f"steps mục {n}", lines)
    for n, wait in enumerate(data.get("waits") or [], 1):
        anchored(wait, f"waits mục {n}", lines)


def test_actors_and_systems_covered():
    data, answer = doc(), key()
    for field in ("actors", "systems"):
        listed = names(data, field)
        missing = [ident for ident, aliases in answer[field].items() if not any(mentions(n, aliases) for n in listed)]
        assert not missing, (
            f"`{field}` còn thiếu {len(missing)} trên {len(answer[field])} mục bắt buộc của workflow. "
            "Đọc lại transcript: ai nhận, ký, kiểm, giao; việc đi qua công cụ nào."
        )


def test_stages_and_waits_covered():
    data, answer, lines = doc(), key(), transcript()
    used = {anchored(step, f"steps mục {n}", lines) for n, step in enumerate(steps(data), 1)}
    missing = [stage for stage, accepted in answer["stages"].items() if not used & set(accepted)]
    assert not missing, (
        f"Các bước chưa phủ {len(missing)} trên {len(answer['stages'])} giai đoạn của workflow "
        "(từ lúc khoa cần vật tư tới lúc khoa nhận được vật tư)."
    )
    waits = {anchored(wait, f"waits mục {n}", lines) for n, wait in enumerate(data.get("waits") or [], 1)}
    real = waits & set(answer["waits"])
    assert len(real) >= MIN_WAITS, (
        f"Chỉ {len(real)} điểm chờ neo vào lượt nói có mô tả việc chờ; cần ít nhất {MIN_WAITS} lượt khác nhau."
    )
