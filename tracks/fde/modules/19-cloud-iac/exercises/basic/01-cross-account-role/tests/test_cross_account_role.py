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


def rendered_trust(external_id: str) -> dict:
    text = ex.read("role/trust_policy.json")
    text = text.replace("${vendor_account_id}", VENDOR).replace("${external_id}", external_id)
    try:
        return json.loads(text)
    except ValueError as error:
        pytest.fail(f"trust_policy.json sau khi thay hai biến không phải JSON: {error}")


def test_trust_policy_lint():
    external = f"ext-{uuid.uuid4().hex[:12]}"
    policy = rendered_trust(external)
    problems = fdecloud.iam_problems(policy, kind="trust")
    assert not problems, "\n".join(problems)
    statements = policy.get("Statement")
    statements = statements if isinstance(statements, list) else [statements]
    for st in statements:
        principal = (st.get("Principal") or {}).get("AWS")
        principals = principal if isinstance(principal, list) else [principal]
        assert all(isinstance(p, str) and f":{VENDOR}:" in p for p in principals), \
            "Principal.AWS phải là ARN trong account nhà cung cấp (${vendor_account_id})"
        actions = st.get("Action")
        assert actions in ("sts:AssumeRole", ["sts:AssumeRole"]), "trust policy chỉ cho đúng sts:AssumeRole"
        assert (st.get("Condition") or {}).get("StringEquals", {}).get("sts:ExternalId") == external, \
            "ExternalId phải lấy từ biến ${external_id}, không ghi cứng"


def test_offline_plan_and_secrets(tmp_path):
    problems = offline_problems(ex.path("role"), tmp_path, "grader.tftest.hcl")
    problems += fdecloud.secret_problems(ex.path("role"))
    assert not problems, "\n".join(problems)


def sweep_roles(endpoint: str, account: str, prefix: str) -> list[str]:
    from botocore.exceptions import BotoCoreError, ClientError

    iam = account_client("iam", endpoint, account)
    removed = []
    try:
        roles = [r["RoleName"] for page in iam.get_paginator("list_roles").paginate() for r in page["Roles"]]
    except (BotoCoreError, ClientError):
        return removed
    for name in roles:
        if name != prefix and not name.startswith(f"{prefix}-"):
            continue
        try:
            for policy in iam.list_role_policies(RoleName=name)["PolicyNames"]:
                iam.delete_role_policy(RoleName=name, PolicyName=policy)
            for policy in iam.list_attached_role_policies(RoleName=name)["AttachedPolicies"]:
                iam.detach_role_policy(RoleName=name, PolicyArn=policy["PolicyArn"])
            iam.delete_role(RoleName=name)
            removed.append(name)
        except (BotoCoreError, ClientError):
            continue
    return removed


def test_live_role_lands_in_customer_account():
    endpoint = Exercise.require_localstack_devops("iam", "sts")
    lab = TofuLab(ex.path("role"))
    try:
        with lab:
            lab.env.update({"TF_VAR_vendor_account_id": VENDOR, "TF_VAR_customer_account_id": CUSTOMER,
                            "TF_VAR_external_id": "ext-live"})
            lab.init()
            lab.apply()
            name = f"{lab.prefix}-vendor-access"
            role = account_client("iam", endpoint, CUSTOMER).get_role(RoleName=name)["Role"]
            assert f":{CUSTOMER}:" in role["Arn"], "role phải nằm trong account khách"
            vendor = account_client("iam", endpoint, VENDOR)
            with pytest.raises(vendor.exceptions.NoSuchEntityException):
                vendor.get_role(RoleName=name)
            statement = role["AssumeRolePolicyDocument"]["Statement"][0]
            assert VENDOR in json.dumps(statement["Principal"]), "trust policy phải trỏ account nhà cung cấp"
    finally:
        sweep_roles(endpoint, CUSTOMER, lab.prefix)
