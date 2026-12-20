import math
import re
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
BRIEF = yaml.safe_load((HERE / "fixtures" / "brief.yaml").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "03-notification-design"
CONTROL = SOLUTION / "controls" / "design-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
ESTIMATES = ("write_qps", "read_qps", "peak_qps", "storage_bytes", "peak_egress_bps")
REL = 0.01
MIN_BODY = 600


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("design.md"))


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def recompute(data: dict) -> dict:
    writes = data["daily_users"] * data["writes_per_user"]
    write_qps, read_qps = writes / 86_400, data["daily_users"] * data["reads_per_user"] / 86_400
    return {"write_qps": write_qps, "read_qps": read_qps, "peak_qps": (write_qps + read_qps) * data["peak_factor"],
            "storage_bytes": writes * data["bytes_per_write"] * data["retention_days"] * data["replication"],
            "peak_egress_bps": read_qps * data["peak_factor"] * data["bytes_per_read"] * 8}


def texts(items) -> bool:
    return isinstance(items, list) and all(isinstance(x, str) and x.strip() for x in items)


def component_names(data) -> list[str]:
    items = data.get("components")
    return [c["name"] for c in items if isinstance(c, dict) and isinstance(c.get("name"), str)] if isinstance(items, list) else []


def test_inputs_from_brief():
    data = doc().get("inputs")
    assert isinstance(data, dict), "`inputs` phải là mapping 8 khoá của bài basic 01"
    for key, value in BRIEF["inputs"].items():
        assert data.get(key) == value, f"`inputs.{key}` phải lấy đúng số trong brief"
    assert set(data) == set(BRIEF["inputs"]), "`inputs` có đúng 8 khoá của bài basic 01"


def test_estimates_recomputed():
    given = doc().get("estimates")
    assert isinstance(given, dict), "`estimates` phải là mapping 5 khoá"
    want = recompute(BRIEF["inputs"])
    for key in ESTIMATES:
        value = given.get(key)
        assert number(value), f"`estimates.{key}` phải là số"
        assert abs(value - want[key]) <= REL * want[key], \
            f"`estimates.{key}` lệch quá 1% so với số bộ chấm tính lại bằng công thức của bài basic 01"


def test_requirements():
    req = doc().get("requirements")
    assert isinstance(req, dict), "`requirements` phải có `functional` và `non_functional`"
    for part in ("functional", "non_functional"):
        assert texts(req.get(part)) and len(req[part]) >= 3, f"`requirements.{part}` cần ít nhất 3 câu"


def test_components_and_bottlenecks():
    data = doc()
    items = data.get("components")
    assert isinstance(items, list) and len(items) >= 4, "`components` cần ít nhất 4 thành phần"
    for item in items:
        assert isinstance(item, dict) and texts([item.get("name"), item.get("role")]), \
            "mỗi thành phần có `name` và `role` khác rỗng"
    names = component_names(data)
    assert len(set(names)) == len(names), "tên thành phần không được trùng"
    risks = data.get("bottlenecks")
    assert isinstance(risks, list) and len(risks) >= 3, "`bottlenecks` cần ít nhất 3 mục"
    for item in risks:
        assert isinstance(item, dict) and texts([item.get("component"), item.get("risk"), item.get("mitigation")]), \
            "mỗi nút cổ chai có `component`, `risk`, `mitigation` khác rỗng"
        assert item["component"] in names, f"nút cổ chai `{item['component']}` không phải tên trong `components`"
    assert len({item["component"] for item in risks}) >= 3, "3 nút cổ chai phải ở ít nhất 3 thành phần khác nhau"


def grouped(value: float) -> set[str]:
    whole = round(value)
    return {f"{whole:,}".replace(",", "."), str(whole)}


def missing_in_body(text: str, data: dict) -> list[str]:
    flat = " ".join(fdesoft.normalize_document(text).split())
    found = set(re.findall(r"\d+(?:\.\d{3})*", flat))
    want = recompute(BRIEF["inputs"])
    missing = []
    if not grouped(want["peak_qps"]) & found:
        missing.append("request/giây cao điểm (`estimates.peak_qps`, làm tròn hàng đơn vị)")
    tb = f"{want['storage_bytes'] / 1e12:.1f}".replace(".", ",") + " TB"
    if tb not in flat:
        missing.append("dung lượng lưu trữ (`estimates.storage_bytes`, TB một chữ số thập phân)")
    for name, value in (("push", BRIEF["limits"]["push_per_second"]), ("SMS", BRIEF["limits"]["sms_per_second"])):
        if not grouped(value) & found:
            missing.append(f"hạn mức {name} của nhà cung cấp")
    names = [n for n in component_names(data) if n not in flat]
    if names:
        missing.append("tên thành phần " + ", ".join(names))
    return missing


def test_body_states_key_facts():
    data = doc()
    missing = missing_in_body(fdesoft.body(ex.path("design.md")), data)
    assert not missing, "Phần thân chưa nêu: " + "; ".join(missing)


def test_body_check_reads_numbers_at_sentence_end():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    names = " ".join(n for n in component_names(fdesoft.frontmatter(SOLUTION / "design.md")))
    text = (f"Thành phần: {names}. Lưu trữ khoảng 6,5 TB. Push nhận 2.000 tin mỗi giây, SMS chỉ 200. "
            "Cao điểm là 4.630.")
    assert missing_in_body(text, fdesoft.frontmatter(SOLUTION / "design.md")) == []


def test_body_check_rejects_vague_control():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm trên bản đối chứng, chỉ chạy với SOLUTION=1")
    data = fdesoft.frontmatter(SOLUTION / "design.md")
    assert len(missing_in_body(fdesoft.body(CONTROL), data)) == 5


def test_notification_design_judge():
    text = fdesoft.body(ex.path("design.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân design.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_notification_design_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
