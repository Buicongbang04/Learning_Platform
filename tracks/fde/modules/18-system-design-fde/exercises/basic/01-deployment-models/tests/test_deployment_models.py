from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
CUSTOMERS = yaml.safe_load((HERE / "fixtures" / "customers.yaml").read_text(encoding="utf-8"))["customers"]
SOLUTION = HERE.parents[3] / "solutions" / "basic" / "01-deployment-models"
CONTROL = SOLUTION / "controls" / "deployment-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
MODELS = {"saas", "single-tenant-hosted", "byoc", "on-prem", "air-gapped"}
MIN_BODY = 600


def accepted() -> dict:
    key = SOLUTION / "key.yaml"
    if not key.is_file():
        pytest.fail(f"Thiếu {key}: bộ chấm cần tập chấp nhận trong solutions/")
    return yaml.safe_load(key.read_text(encoding="utf-8"))["accepted"]


def choices() -> dict:
    data = fdesoft.frontmatter(ex.path("deployment.md")).get("choices")
    assert isinstance(data, dict), "`choices` phải là mapping id khách → mô hình"
    return data


def test_every_customer_has_one_model():
    data = choices()
    assert set(data) == {c["id"] for c in CUSTOMERS}, "`choices` có đúng 6 id khách của customers.yaml"
    bad = {k: v for k, v in data.items() if v not in MODELS}
    assert not bad, f"mô hình phải là một trong {sorted(MODELS)}: {bad}"


@pytest.mark.parametrize("customer", [c["id"] for c in CUSTOMERS])
def test_model_defensible(customer):
    model = choices().get(customer)
    assert model in accepted()[customer], f"{customer}: `{model}` vi phạm một ràng buộc trong hồ sơ khách"


def test_body_names_every_customer():
    flat = " ".join(fdesoft.normalize_document(fdesoft.body(ex.path("deployment.md"))).split())
    missing = [c["name"] for c in CUSTOMERS if c["name"] not in flat]
    assert not missing, f"Phần thân chưa có đoạn cho: {missing}"


def test_deployment_judge():
    text = fdesoft.body(ex.path("deployment.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân deployment.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_deployment_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
