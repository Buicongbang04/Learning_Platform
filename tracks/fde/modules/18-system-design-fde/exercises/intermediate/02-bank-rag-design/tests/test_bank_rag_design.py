from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
BRIEF = yaml.safe_load((HERE / "fixtures" / "brief.yaml").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "02-bank-rag-design"
CONTROL = SOLUTION / "controls" / "rag-design-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
CHOICES = {
    "deployment": {"saas", "single-tenant-hosted", "byoc", "on-prem", "air-gapped"},
    "tenancy": {"single-tenant", "shared-multi-tenant", "hybrid"},
    "acl_filter": {"pre-filter", "post-filter"},
    "update_channel": {"vendor-push", "online-pull", "signed-bundle-offline"},
}
MIN_BODY = 600


def key() -> dict:
    path = SOLUTION / "key.yaml"
    if not path.is_file():
        pytest.fail(f"Thiếu {path}: bộ chấm cần tập chấp nhận trong solutions/")
    return yaml.safe_load(path.read_text(encoding="utf-8"))["accepted"]


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("rag-design.md"))


@pytest.mark.parametrize("field", list(CHOICES))
def test_choice_defensible(field):
    value = doc().get(field)
    assert value in CHOICES[field], f"`{field}` phải là một trong {sorted(CHOICES[field])}"
    assert value in key()[field], f"`{field}: {value}` vi phạm một ràng buộc trong brief"


def test_residency():
    residency = doc().get("residency")
    assert isinstance(residency, dict), "`residency` phải là mapping {data_center, leaves_site}"
    assert residency.get("data_center") in BRIEF["facts"]["data_centers"], "`residency.data_center` là một trung tâm của ngân hàng"
    assert residency.get("leaves_site") in key()["leaves_site"] and isinstance(residency.get("leaves_site"), bool), \
        "`residency.leaves_site`: theo brief dữ liệu không được rời trung tâm dữ liệu"


def test_audit_retention():
    value = doc().get("audit_retention_years")
    assert isinstance(value, int) and not isinstance(value, bool) and value >= key()["audit_retention_years"], \
        "`audit_retention_years` phải là số nguyên, không ít hơn quy định trong brief"


def test_body_mentions_data_center_and_retention():
    data = doc()
    flat = " ".join(fdesoft.normalize_document(fdesoft.body(ex.path("rag-design.md"))).split())
    center = (data.get("residency") or {}).get("data_center")
    assert isinstance(center, str) and center in flat, "phần thân phải nêu tên trung tâm dữ liệu đã chọn"
    assert f"{data.get('audit_retention_years')} năm" in flat, "phần thân phải nêu thời gian lưu nhật ký (`<n> năm`)"


def test_rag_design_judge():
    text = fdesoft.body(ex.path("rag-design.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân rag-design.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_rag_design_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
