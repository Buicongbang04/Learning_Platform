import os
import re
import shutil
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 5
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
EMAIL_DEFAULT = re.compile(r'variable\s+"alert_email"\s*{[^}]*\bdefault\s*=', re.S)


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def tf_text() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(ex.path("budget").rglob("*.tf")))


def test_offline_budget_and_secrets(tmp_path):
    problems = fdecloud.static_check(staged(ex.path("budget"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("budget"))
    assert not problems, "\n".join(problems)


def test_alert_email_not_in_code():
    text = tf_text()
    assert 'variable "alert_email"' in text, "cần biến alert_email"
    assert not EMAIL_DEFAULT.search(text), "alert_email không có default: đặt qua TF_VAR_alert_email, không commit"
    assert not EMAIL.search(text), "không ghi địa chỉ email nào trong tệp .tf"


def test_live_budget_exists():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP, customer=True)
    email = os.environ.get("FDE_CLOUD_ALERT_EMAIL", "").strip()
    if not email:
        pytest.skip("Cần FDE_CLOUD_ALERT_EMAIL (email nhận cảnh báo budget) trong setup/.env")
    import boto3

    region = cloud.env["AWS_REGION"]
    profile = cloud.env["FDE_AWS_CUSTOMER_PROFILE"]
    session = boto3.session.Session(profile_name=profile, region_name=region)
    account = session.client("sts").get_caller_identity()["Account"]
    variables = {"alert_email": email, "region": region, "profile": profile}
    with fdecloud.live_stack(ex.path("budget"), cloud, variables=variables) as stack:
        stack.apply()
        name = stack.output()["budget_name"]
        budget = session.client("budgets").describe_budget(AccountId=account, BudgetName=name)["Budget"]
        assert float(budget["BudgetLimit"]["Amount"]) <= CAP
        notes = session.client("budgets").describe_notifications_for_budget(AccountId=account, BudgetName=name)
        assert {n["NotificationType"] for n in notes["Notifications"]} == {"ACTUAL", "FORECASTED"}
