import json
import re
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
FORBIDDEN_TYPES = ("aws_internet_gateway", "aws_nat_gateway", "aws_eip", "aws_egress_only_internet_gateway",
                   "aws_vpc_peering_connection")
FORBIDDEN_ATTRS = re.compile(r"(map_public_ip_on_launch|associate_public_ip_address)\s*=\s*true")


def tf_text() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(ex.path("vpc").rglob("*.tf")))


def test_no_public_path_in_code():
    text = tf_text()
    assert "aws_vpc_endpoint" in text, "chưa có endpoint nào"
    found = [t for t in FORBIDDEN_TYPES if re.search(rf'resource\s+"{t}"', text)]
    assert not found, f"VPC riêng tư không được có: {found}"
    assert not FORBIDDEN_ATTRS.search(text), "không gán IP public cho subnet hay instance"
    assert "0.0.0.0/0" not in text and "::/0" not in text, "không có route hay luật SG ra mọi địa chỉ"


def test_offline_plan_and_secrets(tmp_path):
    problems = offline_problems(ex.path("vpc"), tmp_path, "grader.tftest.hcl")
    problems += fdecloud.secret_problems(ex.path("vpc"))
    assert not problems, "\n".join(problems)


def test_live_plan_has_no_public_resources():
    Exercise.require_localstack_devops()
    with TofuLab(ex.path("vpc")) as lab:
        lab.init()
        plan = lab.plan_json()
        types = {change["type"] for change in plan.get("resource_changes", [])}
        assert not types & set(FORBIDDEN_TYPES), f"plan có tài nguyên ra internet: {types & set(FORBIDDEN_TYPES)}"
        endpoints = [c for c in plan["resource_changes"] if c["type"] == "aws_vpc_endpoint"]
        assert len(endpoints) == 5, "plan phải có 4 endpoint interface và 1 gateway"
