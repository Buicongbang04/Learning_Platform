import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
MODULE = HERE.parents[3]
TRANSCRIPT = MODULE / "exercises" / "basic" / "01-workflow-asis" / "tests" / "fixtures" / "interview-vattu.md"
ACTOR_KEY = MODULE / "solutions" / "basic" / "01-workflow-asis" / "key.yaml"
SOLUTION = MODULE / "solutions" / "intermediate" / "02-workflow-tobe"
CONTROL = SOLUTION / "controls" / "workflow-tobe-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
LINE = re.compile(r"^(L\d{2}) \| ([^|]+?) \| (.+)$")
INTERVIEWER = "Minh (FDE)"
MERMAID = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
HEADER = re.compile(r"^(flowchart|graph)\s+(TD|TB|LR|RL|BT)$")
IGNORED = re.compile(r"^(%%|classDef\s|class\s|style\s|linkStyle\s|click\s|direction\s)")
SUBGRAPH = re.compile(r"^subgraph\s+([A-Za-z]\w*)\s*(\[[^\]]*\])?$")
SHAPE = (r"\(\[[^\]]*\]\)|\[\([^)]*\)\]|\(\([^)]*\)\)|\{\{[^}]*\}\}|\[/[^\]]*/\]|\[\\[^\]]*\\\]"
         r"|\[[^\]]*\]|\([^)]*\)|\{[^}]*\}|>[^\]]*\]")
NODE = re.compile(rf"([A-Za-z]\w*)\s*({SHAPE})?")
EDGE = re.compile(r"\s*(-->|---|-\.->|==>|--\s[^->|]+?\s-->)\s*(\|[^|]*\|)?\s*")
ACTOR_ID = re.compile(r"[A-Za-z]\w*")
MIN_NODES = 8
MIN_CHANGES = 4
MIN_QUOTE = 15
MIN_TEXT = 10
MIN_PROSE = 400
JUDGE_RUNS = 3


@dataclass
class Flowchart:
    nodes: set[str] = field(default_factory=set)
    decisions: set[str] = field(default_factory=set)
    edges: list[tuple[str, str]] = field(default_factory=list)
    subgraphs: dict[str, set[str]] = field(default_factory=dict)


def parse_flowchart(code: str) -> Flowchart:
    """Đọc tập con cú pháp `flowchart` công bố trong README; dòng không hiểu thì `pytest.fail` nêu dòng đó."""
    chart, stack, header = Flowchart(), [], False
    for raw in code.splitlines():
        line = raw.strip().rstrip(";")
        if not line or IGNORED.match(line):
            continue
        if not header:
            if not HEADER.match(line):
                pytest.fail(f"Khối mermaid phải mở đầu bằng `flowchart TD` (hoặc TB, LR, RL, BT), không phải {line!r}")
            header = True
            continue
        if match := SUBGRAPH.match(line):
            stack.append(match.group(1))
            chart.subgraphs.setdefault(match.group(1), set())
            continue
        if line == "end":
            if not stack:
                pytest.fail("Khối mermaid có `end` thừa")
            stack.pop()
            continue
        refs, pos = [], 0
        while True:
            node = NODE.match(line, pos)
            if not node:
                pytest.fail(f"Không đọc được dòng mermaid {line!r} (xem cú pháp hỗ trợ trong README)")
            ident, shape = node.group(1), node.group(2)
            if ident in ("end", "subgraph"):
                pytest.fail(f"Không đọc được dòng mermaid {line!r}")
            refs.append(ident)
            if shape and shape.startswith("{") and not shape.startswith("{{"):
                chart.decisions.add(ident)
            pos = node.end()
            if pos == len(line):
                break
            edge = EDGE.match(line, pos)
            if not edge or edge.end() == len(line):
                pytest.fail(f"Không đọc được dòng mermaid {line!r} (xem cú pháp hỗ trợ trong README)")
            pos = edge.end()
        for ident in refs:
            chart.nodes.add(ident)
            for name in stack:
                chart.subgraphs[name].add(ident)
        chart.edges += list(zip(refs, refs[1:]))
    if stack:
        pytest.fail(f"Khối mermaid thiếu `end` cho subgraph {stack[-1]}")
    chart.nodes -= set(chart.subgraphs)
    for members in chart.subgraphs.values():
        members -= set(chart.subgraphs)
    return chart


def squash(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def transcript() -> dict[str, tuple[str, str]]:
    lines = {}
    for raw in TRANSCRIPT.read_text(encoding="utf-8").splitlines():
        if match := LINE.match(raw):
            lines[match.group(1)] = (match.group(2).strip(), squash(match.group(3)))
    return lines


def doc_path() -> Path:
    return ex.path("workflow-tobe.md")


def chart() -> Flowchart:
    blocks = MERMAID.findall(fdesoft.body(doc_path()))
    assert len(blocks) == 1, f"Phần thân cần đúng một khối ```mermaid, đang có {len(blocks)}"
    return parse_flowchart(blocks[0])


def actors() -> list[dict]:
    items = fdesoft.frontmatter(doc_path()).get("actors")
    assert isinstance(items, list) and items, "`actors` phải là danh sách không rỗng"
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"actors mục {n} phải là mapping"
        assert isinstance(item.get("id"), str) and ACTOR_ID.fullmatch(item["id"]), \
            f"actors mục {n}: `id` phải là id mermaid (chữ cái đầu, rồi chữ, số, _)"
        assert isinstance(item.get("name"), str) and item["name"].strip(), f"actors mục {n}: thiếu `name`"
    ids = [item["id"] for item in items]
    assert len(set(ids)) == len(ids), "id actor bị trùng"
    return items


def prose(path: Path) -> str:
    return MERMAID.sub("", fdesoft.body(path))


def test_flowchart_parses():
    graph = chart()
    assert len(graph.nodes) >= MIN_NODES, f"Sơ đồ có {len(graph.nodes)} nút, cần ít nhất {MIN_NODES}"
    assert graph.decisions, "Sơ đồ cần ít nhất một nút quyết định dạng {…}"


def test_every_actor_has_node():
    graph = chart()
    missing = [a["id"] for a in actors() if a["id"] not in graph.nodes and not graph.subgraphs.get(a["id"])]
    assert not missing, f"Actor không có nút hay subgraph có nút trong sơ đồ: {missing}"


def test_no_orphan_nodes():
    graph = chart()
    assert graph.nodes, "Sơ đồ chưa có nút nào"
    linked = {end for edge in graph.edges for end in edge}
    orphans = sorted(graph.nodes - linked)
    assert not orphans, f"Nút mồ côi (không có cạnh nào): {orphans}"


def test_required_actors_kept():
    aliases = yaml.safe_load(ACTOR_KEY.read_text(encoding="utf-8"))["actors"]
    names = [fdesoft.fold(a["name"]) for a in actors()]
    missing = [
        ident for ident, words in aliases.items()
        if not any(re.search(rf"(?<!\w){re.escape(fdesoft.fold(w))}(?!\w)", name) for w in words for name in names)
    ]
    assert not missing, f"`actors` còn thiếu {len(missing)} trên {len(aliases)} actor bắt buộc của workflow"


def test_changes_anchored():
    items = fdesoft.frontmatter(doc_path()).get("changes")
    assert isinstance(items, list) and len(items) >= MIN_CHANGES, f"`changes` cần ít nhất {MIN_CHANGES} mục"
    lines = transcript()
    for n, item in enumerate(items, 1):
        assert isinstance(item, dict), f"changes mục {n} phải là mapping"
        for key in ("asis", "tobe"):
            assert isinstance(item.get(key), str) and len(item[key].strip()) >= MIN_TEXT, \
                f"changes mục {n}: `{key}` cần ít nhất {MIN_TEXT} ký tự"
        line, quote = item.get("line"), item.get("quote")
        assert isinstance(line, str) and line in lines, f"changes mục {n}: `line` {line!r} không có trong transcript"
        speaker, text = lines[line]
        assert speaker != INTERVIEWER, f"changes mục {n}: {line} là câu hỏi của người phỏng vấn"
        assert isinstance(quote, str) and len(squash(quote)) >= MIN_QUOTE and squash(quote) in text, \
            f"changes mục {n}: `quote` phải là chuỗi con nguyên văn (≥{MIN_QUOTE} ký tự) của lượt {line}"


def failures(result: fdesoft.JudgeResult) -> str:
    return "; ".join(f"{v.id}: {v.reason}" for v in result.items if not v.passed)


def test_workflow_tobe_judge():
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = prose(doc_path())
    if len(text.strip()) < MIN_PROSE:
        pytest.fail(f"Phần giải thích (thân bài trừ khối mermaid) dưới {MIN_PROSE} ký tự: chưa viết")
    runs = JUDGE_RUNS if use_solution() else 1
    need = rubric.pass_score + 2 if use_solution() else rubric.pass_score
    for attempt in range(1, runs + 1):
        result = fdesoft.judge(text, rubric, model=model)
        assert result.score >= need, \
            f"lần {attempt}: điểm {result.score:g}/{result.total:g}, cần ≥ {need:g}. Mục trượt: {failures(result)}"


def test_workflow_tobe_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    model = fdesoft.require_local_llm()
    rubric = fdesoft.Rubric.load(RUBRIC)
    text = prose(CONTROL)
    for attempt in range(1, JUDGE_RUNS + 1):
        result = fdesoft.judge(text, rubric, model=model)
        passed = [v.id for v in result.items if v.passed]
        assert not result.passed, f"lần {attempt}: bản mơ hồ vẫn đạt {result.score:g} điểm (mục đạt: {passed})"
