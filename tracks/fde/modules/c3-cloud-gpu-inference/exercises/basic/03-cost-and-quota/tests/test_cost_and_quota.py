import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
CAP = 10
MUST_PRICE = ("g4dn.xlarge", "spot", "EBS")


def quota():
    return ex.module("quota.py")


def test_cost_table():
    problems = fdecloud.cost_problems(ex.path("COST.md"), cap_usd=CAP)
    assert not problems, "\n".join(problems)
    table = "\n".join(line for line in ex.read("COST.md").splitlines() if line.strip().startswith("|")).casefold()
    missing = [name for name in MUST_PRICE if name.casefold() not in table]
    assert not missing, f"bảng chi phí thiếu: {missing}"
    assert "dự phòng" in table, "cần dòng dự phòng khi các lớp tự tắt hỏng"


@pytest.mark.parametrize(("kind", "count", "want"), [("g4dn.xlarge", 1, 4), ("g4dn.2xlarge", 2, 16), ("g5.xlarge", 3, 12)])
def test_needed_vcpus(kind, count, want):
    assert quota().needed_vcpus(kind, count) == want


@pytest.mark.parametrize(("kind", "count"), [("p5.48xlarge", 1), ("g4dn.xlarge", 0), ("g4dn.xlarge", True)])
def test_needed_vcpus_rejects(kind, count):
    with pytest.raises(ValueError):
        quota().needed_vcpus(kind, count)


def test_quota_problems():
    q = quota()
    assert q.quota_problems({"spot": 4.0, "on-demand": 0.0}, "g4dn.xlarge") == []
    zero = q.quota_problems({"spot": 0.0, "on-demand": 0.0}, "g4dn.xlarge")
    assert len(zero) == 1 and "L-3819A6DF" in zero[0] and "4" in zero[0]
    assert q.quota_problems({"spot": 8.0}, "g4dn.xlarge", market="on-demand")
    assert q.quota_problems({"spot": 4.0}, "g4dn.2xlarge", count=1)


def test_read_quotas_with_stub():
    import botocore.session
    from botocore.stub import Stubber

    client = botocore.session.get_session().create_client(
        "service-quotas", region_name="us-east-1", aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
        aws_secret_access_key="x" * 40)
    stub = Stubber(client)
    stub.add_response("get_service_quota", {"Quota": {"Value": 8.0}}, {"ServiceCode": "ec2", "QuotaCode": "L-3819A6DF"})
    stub.add_client_error("get_service_quota", "NoSuchResourceException",
                          expected_params={"ServiceCode": "ec2", "QuotaCode": "L-DB2E81BA"})
    stub.add_response("get_aws_default_service_quota", {"Quota": {"Value": 0.0}},
                      {"ServiceCode": "ec2", "QuotaCode": "L-DB2E81BA"})
    with stub:
        assert quota().read_quotas(client) == {"spot": 8.0, "on-demand": 0.0}
    stub.assert_no_pending_responses()


def test_live_read_quota():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP)
    import boto3

    session = boto3.session.Session(profile_name=cloud.env["AWS_PROFILE"], region_name=cloud.env["AWS_REGION"])
    values = quota().read_quotas(session.client("service-quotas"))
    problems = quota().quota_problems(values, "g4dn.xlarge")
    if problems:
        pytest.skip("Tài khoản chưa đủ quota cho intermediate 01: " + problems[0])
