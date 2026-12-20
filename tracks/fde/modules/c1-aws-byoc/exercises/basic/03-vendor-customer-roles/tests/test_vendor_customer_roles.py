import json
import shutil
import time
import uuid
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 5
VENDOR_ROLE = "arn:aws:iam::111111111111:role/fde-c1-deployer-r1"
CUSTOMER_ROLE = "arn:aws:iam::222222222222:role/vnd-access-r1"


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def rendered(name: str, **values: str) -> dict:
    text = ex.read(f"roles/{name}")
    for key, value in values.items():
        text = text.replace("${" + key + "}", value)
    try:
        data = json.loads(text)
    except ValueError as error:
        pytest.fail(f"{name} sau khi điền biến không phải JSON: {error}")
    if not isinstance(data, dict) or not data.get("Statement"):
        pytest.fail(f"{name} chưa có statement nào")
    return data


def test_trust_policy_rules():
    external = f"ext-{uuid.uuid4().hex[:10]}"
    trust = rendered("trust_policy.json", vendor_role_arn=VENDOR_ROLE, external_id=external)
    problems = fdecloud.iam_problems(trust, kind="trust")
    assert not problems, "\n".join(problems)
    for st in trust["Statement"]:
        assert (st.get("Principal") or {}).get("AWS") == VENDOR_ROLE, \
            "Principal là đúng role triển khai của nhà cung cấp (${vendor_role_arn}), không phải cả account"
        assert (st.get("Condition") or {}).get("StringEquals", {}).get("sts:ExternalId") == external, \
            "ExternalId lấy từ ${external_id}"


def test_vendor_side_allows_only_this_customer_role():
    policy = rendered("vendor_assume.json", customer_role_arn=CUSTOMER_ROLE)
    problems = fdecloud.iam_problems(policy, kind="permission")
    assert not problems, "\n".join(problems)
    assert fdecloud.allowed([policy], "sts:AssumeRole", CUSTOMER_ROLE), "role triển khai phải assume được role của khách"
    for other in ("arn:aws:iam::222222222222:role/admin", "arn:aws:iam::333333333333:role/vnd-access-r1"):
        assert not fdecloud.allowed([policy], "sts:AssumeRole", other), f"không được assume {other}"
    assert not fdecloud.allowed([policy], "iam:PassRole", CUSTOMER_ROLE)


def test_offline_plan_and_secrets(tmp_path):
    problems = fdecloud.static_check(staged(ex.path("roles"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("roles"))
    assert not problems, "\n".join(problems)


def eventually(call, attempts: int = 10, pause: float = 6):
    for attempt in range(attempts):
        try:
            return call()
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(pause)


def test_live_assume_chain():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP, customer=True)
    fdecloud.require_budget(cloud, profile=cloud.env["FDE_AWS_CUSTOMER_PROFILE"])
    import boto3

    region = cloud.env["AWS_REGION"]
    external = f"ext-{cloud.run_id}"
    variables = {"external_id": external, "region": region, "vendor_profile": cloud.env["AWS_PROFILE"],
                 "customer_profile": cloud.env["FDE_AWS_CUSTOMER_PROFILE"]}
    with fdecloud.live_stack(ex.path("roles"), cloud, variables=variables) as stack:
        stack.apply()
        out = stack.output()
        vendor = boto3.session.Session(profile_name=cloud.env["AWS_PROFILE"], region_name=region)
        deployer = eventually(lambda: vendor.client("sts").assume_role(RoleArn=out["deployer_role_arn"],
                                                                         RoleSessionName="fde-c1"))["Credentials"]
        sts = boto3.session.Session(aws_access_key_id=deployer["AccessKeyId"], aws_secret_access_key=deployer["SecretAccessKey"],
                                    aws_session_token=deployer["SessionToken"], region_name=region).client("sts")
        with pytest.raises(sts.exceptions.ClientError):
            sts.assume_role(RoleArn=out["customer_role_arn"], RoleSessionName="fde-c1-no-external-id")
        inside = eventually(lambda: sts.assume_role(RoleArn=out["customer_role_arn"], RoleSessionName="fde-c1",
                                                    ExternalId=external))
        assert inside["AssumedRoleUser"]["Arn"].split(":")[4] == out["customer_role_arn"].split(":")[4]
