"""M15: design doc mở rộng cho 5 công ty con (multi-site, cập nhật air-gapped, GPU dùng chung).

Chấm xác định trên frontmatter của `docs/design-m15.md` (số site khớp brief, số node tính lại được, residency, tenancy,
kế hoạch phát hành, failure mode, chi phí, sơ đồ có mọi site), rồi judge (chỉ tham khảo) riêng trên hai phần
`## Trade-off` và `## Cập nhật air-gapped`."""

import math
from pathlib import Path

import pytest
import yaml

import fdesoft
from capstonekit import ROOT, flowchart_nodes, lookup, need_files, number, repo_file, section, show
from testkit import use_solution

DESIGN = "docs/design-m15.md"
SIZING = "reports/sizing.md"
CAPSTONE = ROOT / "tracks" / "fde" / "capstone"
BRIEF = yaml.safe_load((CAPSTONE / "tests" / "fixtures" / "m15-brief.yaml").read_text(encoding="utf-8"))
RUBRICS = {"Trade-off": CAPSTONE / "tests" / "rubrics" / "m15-tradeoffs.yaml",
           "Cập nhật air-gapped": CAPSTONE / "tests" / "rubrics" / "m15-updates.yaml"}
CONTROLS = {"Trade-off": CAPSTONE / "solutions" / "m15-controls" / "tradeoffs-vague.md",
            "Cập nhật air-gapped": CAPSTONE / "solutions" / "m15-controls" / "updates-vague.md"}
SITE_KEYS = ("id", "users", "docs", "peak_qps", "gpu", "residency")
CAPACITY_KEYS = ("tokens_per_s", "tokens_per_answer", "utilization", "nodes")
TENANCY = ("single-tenant-per-site", "shared-multi-tenant", "hybrid")
UPDATE_KEYS = ("signing", "canary", "rollout", "rollback")
FAILURE_KEYS = ("component", "failure", "impact", "mitigation")
COST_KEYS = ("node_cost", "capex", "opex_per_year")
MIN_FAILURES = 5
MIN_SECTION = 400
BRIEF_SITES = {site["id"]: site for site in BRIEF["sites"]}


def design(capstone) -> dict:
    need_files(capstone, DESIGN)
    return fdesoft.frontmatter(capstone / DESIGN)


def mapping(data: dict, key: str, keys: tuple[str, ...]) -> dict:
    value = data.get(key)
    assert isinstance(value, dict), f"`{key}` phải là mapping có các khoá {list(keys)}"
    missing = [k for k in keys if k not in value]
    assert not missing, f"`{key}` thiếu khoá: {missing}"
    return value


def text_field(value, where: str) -> str:
    assert isinstance(value, str) and value.strip(), f"{where}: cần chuỗi khác rỗng"
    return value


def placement(data: dict) -> dict:
    value = data.get("placement")
    assert isinstance(value, dict) and set(value) == set(BRIEF_SITES), \
        f"`placement` phải là mapping đúng {sorted(BRIEF_SITES)} → hub | local"
    bad = {k: v for k, v in value.items() if v not in ("hub", "local")}
    assert not bad, f"`placement` chỉ nhận hub hay local: {bad}"
    return value


def expected_nodes(where: dict, tokens_per_s: float, utilization: float) -> int:
    groups = [[s for s in BRIEF_SITES if where[s] == "hub"]] + [[s] for s in BRIEF_SITES if where[s] == "local"]
    rate = tokens_per_s * utilization
    return sum(math.ceil(sum(BRIEF_SITES[s]["peak_qps"] for s in group) * BRIEF["tokens_per_answer"] / rate)
               for group in groups if group)


def test_m15_sites_match_brief(capstone):
    sites = design(capstone).get("sites")
    assert isinstance(sites, list) and all(isinstance(s, dict) for s in sites), "`sites` phải là danh sách mapping"
    ids = [s.get("id") for s in sites]
    assert sorted(map(str, ids)) == sorted(BRIEF_SITES) and len(ids) == len(BRIEF_SITES), \
        f"`sites` cần đúng 5 id của brief {sorted(BRIEF_SITES)}, mỗi id một lần; đang là {ids}"
    for site in sites:
        missing = [k for k in SITE_KEYS if k not in site]
        assert not missing, f"site {site['id']}: thiếu {missing}"
        for key in SITE_KEYS[1:]:
            want, got = BRIEF_SITES[site["id"]][key], site[key]
            same = got is want if isinstance(want, bool) else number(got) and math.isclose(got, want)
            assert same, f"site {site['id']}.{key} = {show(got)} khác brief ({want})"


def test_m15_capacity_recomputed(capstone):
    data = design(capstone)
    capacity = mapping(data, "capacity", CAPACITY_KEYS)
    for key in ("tokens_per_s", "utilization"):
        assert number(capacity[key]) and capacity[key] > 0, f"capacity.{key} phải là số dương"
    assert capacity["utilization"] <= BRIEF["max_utilization"], \
        f"capacity.utilization ≤ {BRIEF['max_utilization']} (đề), đang là {capacity['utilization']}"
    assert capacity["tokens_per_answer"] == BRIEF["tokens_per_answer"], \
        f"capacity.tokens_per_answer phải bằng brief ({BRIEF['tokens_per_answer']})"
    source = capacity.get("source")
    if source is None:
        need_files(capstone, SIZING)
        measured = fdesoft.frontmatter(capstone / SIZING).get("tokens_per_s")
        where = f"{SIZING}#tokens_per_s"
    else:
        assert isinstance(source, str) and source.count("#") == 1, \
            "capacity.source phải dạng `reports/<tệp>.md#<khoá>` trỏ một báo cáo đo GPU có thật"
        rel, dotted = (part.strip() for part in source.split("#"))
        assert rel.startswith("reports/") and rel.endswith(".md"), "capacity.source phải trỏ một tệp reports/<tên>.md"
        measured, ok = lookup(fdesoft.frontmatter(repo_file(capstone, rel, "capacity.source")), dotted)
        assert ok, f"capacity.source: {rel} không có khoá {dotted!r}"
        where = source
    assert number(measured) and math.isclose(capacity["tokens_per_s"], measured, rel_tol=1e-9), \
        f"capacity.tokens_per_s = {show(capacity['tokens_per_s'])} phải bằng {where} ({show(measured)})"
    want = expected_nodes(placement(data), capacity["tokens_per_s"], capacity["utilization"])
    assert capacity["nodes"] == want and type(capacity["nodes"]) is int, \
        f"capacity.nodes = {show(capacity['nodes'])}, tính lại theo công thức của đề ra {want}"


def test_m15_residency_and_tenancy(capstone):
    data = design(capstone)
    where = placement(data)
    wrong = [s for s, site in BRIEF_SITES.items() if site["residency"] and where[s] != "local"]
    assert not wrong, f"site có ràng buộc lưu trú phải `local`: {wrong}"
    kinds = set(where.values())
    accepted = {"single-tenant-per-site"} if kinds == {"local"} else {"hybrid"} if kinds == {"hub", "local"} \
        else {"shared-multi-tenant"}
    tenancy = data.get("tenancy")
    assert tenancy in TENANCY, f"`tenancy` phải là một trong {list(TENANCY)}, đang là {show(tenancy)}"
    assert tenancy in accepted, f"với placement này (hub: {sorted(s for s in where if where[s] == 'hub')}), tenancy phải là {sorted(accepted)}"


def test_m15_rollout_plan(capstone):
    updates = mapping(design(capstone), "updates", UPDATE_KEYS)
    text_field(updates["signing"], "updates.signing")
    text_field(updates["rollback"], "updates.rollback")
    rollout = updates["rollout"]
    assert isinstance(rollout, list) and sorted(map(str, rollout)) == sorted(BRIEF_SITES) and len(rollout) == 5, \
        f"updates.rollout phải là hoán vị của 5 site {sorted(BRIEF_SITES)}"
    smallest = min(BRIEF_SITES, key=lambda s: BRIEF_SITES[s]["users"])
    assert updates["canary"] == rollout[0] == smallest, \
        f"updates.canary phải là site đầu tiên của rollout và là site ít người dùng nhất ({smallest})"


def test_m15_failure_modes_and_cost(capstone):
    data = design(capstone)
    failures = data.get("failure_modes")
    assert isinstance(failures, list) and len(failures) >= MIN_FAILURES, f"`failure_modes` cần ≥{MIN_FAILURES} mục"
    for n, item in enumerate(failures, 1):
        assert isinstance(item, dict), f"failure_modes mục {n} phải là mapping {list(FAILURE_KEYS)}"
        for key in FAILURE_KEYS:
            text_field(item.get(key), f"failure_modes mục {n}.{key}")
    assert len({item["component"].strip().lower() for item in failures}) >= 3, "failure_modes phủ ít nhất 3 thành phần khác nhau"
    cost = mapping(data, "cost", COST_KEYS)
    capacity = mapping(data, "capacity", CAPACITY_KEYS)
    assert cost["node_cost"] == BRIEF["node_cost"], f"cost.node_cost phải bằng đơn giá brief ({BRIEF['node_cost']})"
    assert cost["capex"] == capacity["nodes"] * BRIEF["node_cost"], "cost.capex = capacity.nodes × node_cost"
    assert number(cost["opex_per_year"]) and cost["opex_per_year"] >= 0, "cost.opex_per_year là số ≥ 0"


def test_m15_diagram_covers_sites(capstone):
    need_files(capstone, DESIGN)
    charts = flowchart_nodes(fdesoft.body(capstone / DESIGN))
    assert charts, "phần thân cần ít nhất một khối ```mermaid dạng flowchart"
    assert any(set(BRIEF_SITES) <= nodes for nodes in charts), \
        f"một sơ đồ flowchart phải có node mang đúng id của mọi site {sorted(BRIEF_SITES)}"


def judged_section(path: Path, heading: str) -> str:
    text = section(fdesoft.body(path), heading)
    if text is None:
        pytest.fail(f"{path.name}: thiếu phần `## {heading}`")
    if len(fdesoft.normalize_document(text)) < MIN_SECTION:
        pytest.fail(f"Phần `## {heading}` dưới {MIN_SECTION} ký tự: chưa viết")
    return text


@pytest.mark.parametrize("heading", list(RUBRICS), ids=["tradeoffs", "updates"])
def test_m15_judge(capstone, heading):
    need_files(capstone, DESIGN)
    fdesoft.advise(judged_section(capstone / DESIGN, heading), fdesoft.Rubric.load(RUBRICS[heading]))


@pytest.mark.parametrize("heading", list(RUBRICS), ids=["tradeoffs", "updates"])
def test_m15_judge_bad_control(heading):
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROLS[heading]), fdesoft.Rubric.load(RUBRICS[heading]), expect="fail")
