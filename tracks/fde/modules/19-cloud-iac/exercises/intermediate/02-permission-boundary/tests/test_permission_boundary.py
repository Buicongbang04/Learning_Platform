import json
import shutil
import uuid
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise, TofuLab

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
VENDOR, CUSTOMER = "111111111111", "222222222222"


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def offline_problems(src: Path, tmp_path: Path, *graders: str) -> list[str]:
    return fdecloud.static_check(staged(src, tmp_path, *graders))


def account_client(service: str, endpoint: str, account: str):
    import boto3
    from botocore.config import Config

    session = boto3.session.Session(aws_access_key_id=account, aws_secret_access_key="test", region_name="us-east-1")
    return session.client(service, endpoint_url=endpoint, config=Config(retries={"max_attempts": 2}, proxies={}))


BOUNDARY = json.loads((FIXTURES / "boundary.json").read_text(encoding="utf-8"))
BUCKET = "arn:aws:s3:::acme-quillo-docs"
KEY = "arn:aws:kms:ap-southeast-1:222222222222:key/1b2c3d4e-0000-4000-8000-acme00000001"
PARAM = "arn:aws:ssm:ap-southeast-1:222222222222:parameter"
MUST_WORK = [
    ("s3:ListBucket", BUCKET),
    ("s3:GetObject", f"{BUCKET}/quillo/contracts/hd-001.pdf"),
    ("s3:PutObject", f"{BUCKET}/quillo/index/chunks.json"),
    ("kms:Decrypt", KEY),
    ("kms:GenerateDataKey", KEY),
    ("ssm:GetParameter", f"{PARAM}/vnd/quillo/acme/db-password"),
    ("ssm:GetParametersByPath", f"{PARAM}/vnd/quillo/acme/settings"),
]
MUST_NOT = [
    ("s3:GetObject", f"{BUCKET}/finance/bao-cao-quy.xlsx"),
    ("s3:DeleteObject", f"{BUCKET}/quillo/contracts/hd-001.pdf"),
    ("ssm:GetParameter", f"{PARAM}/quillo/acme/db-password"),
    ("ssm:GetParameter", f"{PARAM}/vnd/other/db-password"),
    ("kms:ScheduleKeyDeletion", KEY),
    ("iam:PassRole", "arn:aws:iam::222222222222:role/vnd-quillo-app"),
]


def app_policy() -> dict:
    try:
        return json.loads(ex.read("role/app-policy.json"))
    except ValueError as error:
        pytest.fail(f"app-policy.json không phải JSON: {error}")


def effective(action, resource) -> bool:
    try:
        return fdecloud.allowed([app_policy()], action, resource, boundary=BOUNDARY)
    except ValueError as error:
        pytest.fail(f"Bộ đánh giá không đọc được policy (không dùng Condition hay biến ${{...}}): {error}")


def test_effective_permissions_inside_boundary():
    broken = [f"{a} {r}" for a, r in MUST_WORK if not effective(a, r)]
    assert not broken, "Quyền thật (policy ∩ boundary) thiếu, quillo sẽ lỗi khi chạy:\n" + "\n".join(broken)
    extra = [f"{a} {r}" for a, r in MUST_NOT if effective(a, r)]
    assert not extra, "Quyền thật mở quá nhu cầu:\n" + "\n".join(extra)
    problems = fdecloud.iam_problems(app_policy(), kind="permission")
    assert not problems, "\n".join(problems)


def test_offline_plan_and_secrets(tmp_path):
    problems = offline_problems(ex.path("role"), tmp_path, "grader.tftest.hcl")
    problems += fdecloud.secret_problems(ex.path("role"))
    assert not problems, "\n".join(problems)


def test_live_role_created_with_boundary():
    Exercise.require_localstack_devops("iam")
    with TofuLab(ex.path("role")) as lab:
        lab.init()
        lab.apply()
        name = lab.output().get("role_name") or "vnd-quillo-app"
        role = account_client("iam", lab.endpoint, "000000000000").get_role(RoleName=name)["Role"]
        assert role.get("PermissionsBoundary", {}).get("PermissionsBoundaryArn") == \
            "arn:aws:iam::222222222222:policy/vnd-boundary"
