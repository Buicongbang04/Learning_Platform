import json

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
BUCKET = "arn:aws:s3:::acme-quillo-docs"
KEY = "arn:aws:kms:ap-southeast-1:222222222222:key/1b2c3d4e-0000-4000-8000-acme00000001"
OTHER_KEY = "arn:aws:kms:ap-southeast-1:222222222222:key/9f9f9f9f-0000-4000-8000-other0000009"
PARAM = "arn:aws:ssm:ap-southeast-1:222222222222:parameter"
CASES = [
    ("s3:GetObject", f"{BUCKET}/quillo/contracts/hd-001.pdf", True),
    ("s3:PutObject", f"{BUCKET}/quillo/index/chunks.json", True),
    ("s3:ListBucket", BUCKET, True),
    ("kms:Decrypt", KEY, True),
    ("kms:GenerateDataKey", KEY, True),
    ("ssm:GetParameter", f"{PARAM}/quillo/acme/db-password", True),
    ("ssm:GetParametersByPath", f"{PARAM}/quillo/acme", True),
    ("ssm:GetParametersByPath", f"{PARAM}/quillo", False),
    ("s3:GetObject", f"{BUCKET}/finance/bao-cao-quy.xlsx", False),
    ("s3:GetObject", "arn:aws:s3:::beta-quillo-docs/quillo/hd-002.pdf", False),
    ("s3:ListBucket", "arn:aws:s3:::beta-quillo-docs", False),
    ("s3:DeleteObject", f"{BUCKET}/quillo/contracts/hd-001.pdf", False),
    ("s3:PutBucketPolicy", BUCKET, False),
    ("kms:Decrypt", OTHER_KEY, False),
    ("kms:ScheduleKeyDeletion", KEY, False),
    ("kms:CreateGrant", KEY, False),
    ("ssm:GetParameter", f"{PARAM}/quillo/beta/db-password", False),
    ("ssm:PutParameter", f"{PARAM}/quillo/acme/db-password", False),
    ("iam:PassRole", "arn:aws:iam::222222222222:role/admin", False),
]


def policy() -> dict:
    try:
        data = json.loads(ex.read("permission.json"))
    except ValueError as error:
        pytest.fail(f"permission.json không phải JSON: {error}")
    assert isinstance(data, dict), "permission.json phải là object"
    return data


def test_permission_table():
    data = policy()
    try:
        wrong = [f"{action} {resource}: phải {'cho phép' if want else 'từ chối'}"
                 for action, resource, want in CASES if fdecloud.allowed([data], action, resource) is not want]
    except ValueError as error:
        pytest.fail(f"Bộ đánh giá không đọc được policy (không dùng Condition hay biến ${{...}}): {error}")
    assert not wrong, "\n".join(wrong)


def test_permission_lint():
    data = policy()
    assert data.get("Statement"), "policy chưa có statement nào"
    problems = fdecloud.iam_problems(data, kind="permission")
    assert not problems, "\n".join(problems)
