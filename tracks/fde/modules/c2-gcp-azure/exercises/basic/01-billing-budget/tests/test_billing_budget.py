import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 5
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
BILLING = re.compile(r"[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}")
NO_DEFAULT = r'variable\s+"{name}"\s*{{[^}}]*\bdefault\s*='


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def test_offline_budget_and_secrets(tmp_path):
    problems = fdecloud.static_check(staged(ex.path("budget"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("budget"))
    assert not problems, "\n".join(problems)


def test_identifiers_not_in_code():
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(ex.path("budget").rglob("*.tf")))
    for name in ("alert_email", "billing_account"):
        assert f'variable "{name}"' in text, f"cần biến {name}"
        assert not re.search(NO_DEFAULT.format(name=name), text, re.S), f"{name} không có default, đặt qua TF_VAR_{name}"
    assert not EMAIL.search(text), "không ghi email trong .tf"
    assert not BILLING.search(text), "không ghi ID billing account trong .tf"


def test_live_budget_exists():
    cloud = fdecloud.require_cloud("gcp", cap_usd=CAP)
    email = os.environ.get("FDE_CLOUD_ALERT_EMAIL", "").strip()
    billing = os.environ.get("FDE_GCP_BILLING_ACCOUNT", "").strip()
    if not email or not billing:
        pytest.skip("Cần FDE_CLOUD_ALERT_EMAIL và FDE_GCP_BILLING_ACCOUNT (quyền billing.budgets.create) trong setup/.env")
    project = cloud.env["GOOGLE_CLOUD_PROJECT"]
    variables = {"project": project, "billing_account": billing, "alert_email": email}
    with fdecloud.live_stack(ex.path("budget"), cloud, variables=variables) as stack:
        stack.apply()
        name = stack.output()["budget_name"]
        env = dict(cloud.env)
        shown = subprocess.run(["gcloud", "billing", "budgets", "describe", name, "--format=json"], env=env,
                               capture_output=True, text=True, timeout=120)
        assert shown.returncode == 0, shown.stderr
        assert float(json.loads(shown.stdout)["amount"]["specifiedAmount"]["units"]) <= CAP
    assert not fdecloud.leftovers("gcp", run_id=cloud.run_id, project=project)
