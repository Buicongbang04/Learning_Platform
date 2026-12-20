import json
import re
import shutil
import uuid
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise, TofuLab, use_solution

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


ALLOWED_TYPES = {"aws_vpc", "aws_subnet", "aws_route_table", "aws_route_table_association", "aws_security_group",
                 "aws_vpc_endpoint"}
RESOURCE = re.compile(r'^\s*resource\s+"([^"]+)"', re.M)
MODULE = re.compile(r'^\s*module\s+"', re.M)


def tf_text(root: Path | None = None) -> str:
    root = root or ex.path("vpc")
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(root.rglob("*.tf")))


def type_problems(root: Path) -> list[str]:
    problems = [f"{p.name}: không dùng cấu hình dạng JSON" for p in sorted(root.rglob("*.tf.json"))]
    text = tf_text(root)
    if MODULE.search(text):
        problems.append("không gọi module: mọi tài nguyên phải nằm thẳng trong cấu hình để chấm được")
    problems += [f"loại tài nguyên `{t}` không có trong danh sách cho phép {sorted(ALLOWED_TYPES)}"
                 for t in sorted(set(RESOURCE.findall(text)) - ALLOWED_TYPES)]
    return problems


def test_no_public_path_in_code():
    text = tf_text()
    assert "aws_vpc_endpoint" in text, "chưa có endpoint nào"
    found = [t for t in FORBIDDEN_TYPES if re.search(rf'resource\s+"{t}"', text)]
    assert not found, f"VPC riêng tư không được có: {found}"
    assert not FORBIDDEN_ATTRS.search(text), "không gán IP public cho subnet hay instance"
    assert "0.0.0.0/0" not in text and "::/0" not in text, "không có route hay luật SG ra mọi địa chỉ"
    problems = type_problems(ex.path("vpc"))
    assert not problems, "\n".join(problems)


def test_bypass_config_rejected(tmp_path):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    work = staged(ex.path("vpc"), tmp_path)
    shutil.copy(FIXTURES / "bypass" / "bypass.tf", work / "bypass.tf")
    problems = "\n".join(type_problems(work))
    for kind in ("aws_ec2_transit_gateway", "aws_route", "aws_customer_gateway", "aws_vpn_gateway",
                 "aws_vpc_security_group_egress_rule"):
        assert f"`{kind}`" in problems, f"bộ chấm không chặn {kind}"


def test_inline_route_rejected(tmp_path):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    work = staged(ex.path("vpc"), tmp_path, "grader.tftest.hcl")
    main = work / "main.tf"
    text = main.read_text(encoding="utf-8")
    route = '  route {\n    cidr_block           = "10.99.0.0/16"\n    network_interface_id = "eni-0123456789abcdef0"\n  }\n'
    main.write_text(text.replace('resource "aws_route_table" "private" {\n', 'resource "aws_route_table" "private" {\n' + route),
                    encoding="utf-8")
    assert "route table private" in "\n".join(fdecloud.static_check(work)), "grader phải chặn route inline"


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
