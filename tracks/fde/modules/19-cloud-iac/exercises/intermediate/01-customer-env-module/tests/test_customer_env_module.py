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
CUSTOMERS = ("acme", "beta")
BACKEND_KEY = re.compile(r'backend\s+"s3"\s*{[^}]*?\bkey\s*=\s*"([^"]+)"', re.S)


def test_module_offline_for_two_customers(tmp_path):
    problems = offline_problems(ex.path("modules/customer-env"), tmp_path, "grader.tftest.hcl")
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("customer", CUSTOMERS)
def test_env_root_uses_module(customer):
    text = ex.read(f"envs/{customer}/main.tf")
    assert re.search(r'source\s*=\s*"\.\./\.\./modules/customer-env"', text), \
        f"envs/{customer} phải gọi module ../../modules/customer-env"
    assert re.search(rf'customer\s*=\s*"{customer}"', text), f"envs/{customer} phải truyền customer = \"{customer}\""
    assert not re.search(r"\b(access_key|secret_key)\s*=", text), "không ghi access key trong cấu hình; dùng profile"
    other = [c for c in CUSTOMERS if c != customer][0]
    assert other not in text, f"envs/{customer} không được nhắc tới {other}"


def test_state_split_per_customer():
    keys = {}
    for customer in CUSTOMERS:
        found = BACKEND_KEY.findall(ex.read(f"envs/{customer}/main.tf"))
        assert len(found) == 1, f"envs/{customer} cần đúng một backend \"s3\" có key"
        assert customer in found[0], f"key state của {customer} phải chứa tên khách"
        keys[customer] = found[0]
    assert len(set(keys.values())) == len(CUSTOMERS), "mỗi khách một key state riêng"


def test_no_secrets_in_tree():
    if "resource" not in ex.read("modules/customer-env/main.tf"):
        pytest.fail("module chưa có tài nguyên nào")
    problems = fdecloud.secret_problems(ex.path("modules").parent)
    assert not problems, "\n".join(problems)


def test_live_two_customers_isolated(tmp_path):
    Exercise.require_localstack_devops("s3", "iam", "kms")
    root = tmp_path / "root"
    shutil.copytree(ex.path("modules"), root / "modules", ignore=shutil.ignore_patterns(".terraform", "tests"))
    tag = uuid.uuid4().hex[:6]
    names = {c: f"{c}{tag}" for c in CUSTOMERS}
    (root / "main.tf").write_text(
        'terraform {\n  required_providers {\n    aws = {\n      source  = "hashicorp/aws"\n      version = "6.12.0"\n    }\n  }\n}\n\n'
        'provider "aws" {\n  region                      = "us-east-1"\n  skip_credentials_validation = true\n'
        '  skip_requesting_account_id  = true\n  s3_use_path_style           = true\n}\n\nvariable "prefix" {\n  type = string\n}\n'
        + "".join(f'\nmodule "{c}" {{\n  source   = "./modules/customer-env"\n  customer = "{n}"\n}}\n' for c, n in names.items()),
        encoding="utf-8")
    with TofuLab(root) as lab:
        lab.init()
        lab.apply()
        iam = account_client("iam", lab.endpoint, "000000000000")
        for customer, name in names.items():
            policy = iam.get_role_policy(RoleName=f"{name}-quillo-app", PolicyName=f"{name}-quillo-app")["PolicyDocument"]
            other = [n for c, n in names.items() if c != customer][0]
            assert other not in json.dumps(policy), f"policy của {customer} trỏ tài nguyên của khách khác"
