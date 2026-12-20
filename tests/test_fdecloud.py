"""Test cho fdecloud: mọi test chạy offline, không bao giờ gọi cloud thật (AWS giả bằng botocore.stub.Stubber)."""

import json
import secrets
import shutil
import string
import subprocess
import sys
from pathlib import Path

import boto3
import pytest
from botocore.stub import Stubber

import fdecloud

FIXTURES = Path(__file__).parent / "fixtures" / "fdecloud"
POLICIES = FIXTURES / "policies"
LIVE_VARS = ("FDE_CLOUD_LIVE", "FDE_CLOUD_BUDGET_USD", "FDE_AWS_VENDOR_PROFILE", "FDE_AWS_CUSTOMER_PROFILE", "FDE_AWS_REGION",
             "FDE_GCP_PROJECT", "FDE_GCP_CREDENTIALS_FILE", "FDE_AZURE_SUBSCRIPTION")


def _policy(name):
    return json.loads((POLICIES / name).read_text(encoding="utf-8"))


def _trust(**changes):
    statement = {
        "Effect": "Allow",
        "Principal": {"AWS": "arn:aws:iam::111122223333:role/fde-vendor-deployer"},
        "Action": "sts:AssumeRole",
        "Condition": {"StringEquals": {"sts:ExternalId": "fde-c1-7f3a9c"}},
    }
    statement.update(changes)
    return {"Version": "2012-10-17", "Statement": [{k: v for k, v in statement.items() if v is not None}]}


def test_iam_problems_trust():
    assert fdecloud.iam_problems(_policy("trust-good.json"), kind="trust") == []
    assert fdecloud.iam_problems(_trust(Principal={"AWS": "111122223333"}), kind="trust") == []
    assert fdecloud.iam_problems(_trust(Principal={"Service": "ec2.amazonaws.com"}, Condition=None), kind="trust") == []
    cases = {
        "principal-specific": [_trust(Principal="*"), _trust(Principal={"AWS": "*"}),
                               _trust(Principal={"AWS": ["arn:aws:iam::111122223333:role/a", "arn:aws:iam::*:root"]})],
        "external-id": [_trust(Condition=None), _trust(Condition={"StringLike": {"sts:ExternalId": "x*"}}),
                        _trust(Condition={"StringEquals": {"sts:ExternalId": ""}})],
        "no-not": [_trust(Principal=None, NotPrincipal={"AWS": "arn:aws:iam::111122223333:root"})],
    }
    for rule, policies in cases.items():
        for policy in policies:
            problems = fdecloud.iam_problems(policy, kind="trust")
            assert problems, (rule, policy)
            assert all(f"[{rule}]" in problem for problem in problems), (rule, problems)


def test_iam_problems_permission():
    assert fdecloud.iam_problems(_policy("permission-good.json"), kind="permission") == []
    problems = fdecloud.iam_problems(_policy("permission-bad.json"), kind="permission")
    text = "\n".join(problems)
    for rule, sid in [("star-star", "Admin"), ("no-not", "AllButIam"), ("passrole-star", "PassAny"), ("kms-star", "AllKms")]:
        assert any(f"[{rule}]" in p and sid in p for p in problems), (rule, text)
    single = {"Version": "2012-10-17", "Statement": {"Effect": "Allow", "Action": ["iam:Pass*"], "Resource": ["*"]}}
    assert any("[passrole-star]" in p for p in fdecloud.iam_problems(single, kind="permission"))
    deny = {"Statement": [{"Effect": "Deny", "Action": "*", "Resource": "*"}]}
    assert fdecloud.iam_problems(deny, kind="permission") == []
    with pytest.raises(ValueError, match="kind"):
        fdecloud.iam_problems(deny, kind="resource")


def test_allowed_deny_wins_and_boundary():
    bucket = "arn:aws:s3:::fde-bundle"
    obj = f"{bucket}/models/v1.bin"
    read = {"Statement": [{"Effect": "Allow", "Action": ["s3:Get*", "s3:ListBucket"], "Resource": [bucket, f"{bucket}/*"]}]}
    deny_models = {"Statement": [{"Effect": "Deny", "Action": "s3:*", "Resource": f"{bucket}/models/*"}]}
    admin = {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    boundary = {"Statement": {"Effect": "Allow", "Action": "s3:*", "Resource": "*"}}
    version = {"Statement": [{"Effect": "Allow", "Action": "s3:GetObjectVersio?", "Resource": "*"}]}
    not_action = {"Statement": [{"Effect": "Allow", "NotAction": "iam:*", "Resource": "*"}]}
    cases = [
        ([read], "s3:GetObject", obj, None, True),
        ([read], "S3:getobject", obj, None, True),
        ([read], "s3:PutObject", obj, None, False),
        ([read], "s3:ListBucket", bucket, None, True),
        ([read], "s3:ListBucket", "arn:aws:s3:::other", None, False),
        ([read, deny_models], "s3:GetObject", obj, None, False),
        ([read, deny_models], "s3:GetObject", f"{bucket}/docs/a.md", None, True),
        ([], "s3:GetObject", obj, None, False),
        ([admin], "iam:CreateUser", "*", None, True),
        ([admin], "iam:CreateUser", "*", boundary, False),
        ([admin], "s3:PutObject", obj, boundary, True),
        ([admin, deny_models], "s3:PutObject", obj, boundary, False),
        ([read], "s3:GetObject", obj, {"Statement": []}, False),
        ([version], "s3:GetObjectVersion", obj, None, True),
        ([version], "s3:GetObjectVersions", obj, None, False),
        ([not_action], "s3:GetObject", obj, None, True),
        ([not_action], "iam:PassRole", "*", None, False),
        ([read], "s3:GetObject", "arn:aws:s3:::fde-bundle-[x]/a", None, False),
    ]
    for policies, action, resource, limit, expected in cases:
        assert fdecloud.allowed(policies, action, resource, boundary=limit) is expected, (action, resource, limit)
    with pytest.raises(ValueError, match="Condition"):
        fdecloud.allowed([_policy("trust-good.json")], "sts:AssumeRole", "*")


def _random(alphabet, n):
    return "".join(secrets.choice(alphabet) for _ in range(n))


def _plant(tmp_path):
    upper = string.ascii_uppercase + string.digits
    values = {
        "aws-access-key": "AKIA" + _random(upper, 16),
        "aws-session-key": "ASIA" + _random(upper, 16),
        "aws-secret-key": _random(string.ascii_letters + string.digits + "/+", 40),
        "private-key-block": _random(upper, 64),
        "gcp-private-key": _random(upper, 48),
        "client-secret": _random(string.ascii_letters + string.digits, 34),
    }
    planted = {
        "aws-access-key": ("main.tf", f'access_key = "{values["aws-access-key"]}"\n'),
        "aws-session-key": ("env.sh", f"export AWS_ACCESS_KEY_ID={values['aws-session-key']}\n"),
        "aws-secret-key": ("prod.tfvars", f'aws_secret_access_key = "{values["aws-secret-key"]}"\n'),
        "private-key-block": ("notes.md", "-----BEGIN RSA " + f"PRIVATE KEY-----\n{values['private-key-block']}\n"),
        "gcp-private-key": ("sa.json", '{"type": "service_account", "private_key": "' + values["gcp-private-key"] + '"}\n'),
        "client-secret": ("azure.yaml", f"client_secret: {values['client-secret']}\n"),
        "unsensitive-output": ("outputs.tf", 'output "db_password" {\n  value = random_password.db.result\n}\n'),
    }
    for name, text in planted.values():
        (tmp_path / name).write_text("# dòng đệm\n" + text, encoding="utf-8")
    (tmp_path / "terraform.tfstate.backup").write_text("{}", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("*.tfstate*\n*.tfvars\n", encoding="utf-8")
    return planted, values


def test_secret_problems_catch_planted(tmp_path):
    planted, values = _plant(tmp_path)
    problems = fdecloud.secret_problems(tmp_path)
    for kind, (name, _text) in planted.items():
        hits = [p for p in problems if f"[{kind}]" in p]
        assert len(hits) == 1, (kind, problems)
        assert hits[0].startswith(f"{name}:2:"), hits
    assert any("[tfstate]" in p and "terraform.tfstate.backup" in p for p in problems)
    assert len(problems) == len(planted) + 1, problems
    report = "\n".join(problems)
    for value in values.values():
        assert value[4:20] not in report


def test_secret_problems_gitignore(tmp_path):
    (tmp_path / "main.tf").write_text('resource "null_resource" "x" {}\n', encoding="utf-8")
    assert any("[gitignore]" in p for p in fdecloud.secret_problems(tmp_path))
    (tmp_path / ".gitignore").write_text("*.tfstate\n", encoding="utf-8")
    problems = fdecloud.secret_problems(tmp_path)
    assert any("[gitignore]" in p and "terraform.tfstate.backup" in p for p in problems)
    assert any("[gitignore]" in p and "prod.tfvars" in p for p in problems)
    (tmp_path / ".gitignore").write_text("*.tfstate*\n*.tfvars\n!prod.tfvars\n", encoding="utf-8")
    assert any("prod.tfvars" in p for p in fdecloud.secret_problems(tmp_path))
    (tmp_path / ".gitignore").write_text("**/*.tfstate*\n/*.tfvars\n", encoding="utf-8")
    assert fdecloud.secret_problems(tmp_path) == []


def test_secret_problems_no_false_positive():
    assert fdecloud.secret_problems(FIXTURES / "clean") == []


def test_cost_problems(tmp_path):
    good = FIXTURES / "COST.md"
    assert fdecloud.cost_problems(good, cap_usd=5) == []
    assert any("Tổng" in p and "0.1" in p for p in fdecloud.cost_problems(good, cap_usd=0.1))
    text = good.read_text(encoding="utf-8")
    broken = {
        "thiếu cột": text.replace("| Tài nguyên | Đơn giá | Thời gian | Thành tiền |", "| Tài nguyên | Đơn giá | Thành tiền |"),
        "≥3 dòng": text.replace("| VPC endpoint Interface | 0,01 USD/giờ | 2 giờ | 0,02 USD |\n", ""),
        "dòng Tổng": text.replace("| **Tổng** | | | **0,13 USD** |\n", ""),
        "không khớp": text.replace("**0,13 USD**", "**0,05 USD**"),
        "ngày lấy giá": text.replace("Ngày lấy giá: 2026-12-18. ", ""),
        "nguồn": text.replace("Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/ và https://aws.amazon.com/vpc/pricing/", ""),
        "tofu destroy": text.replace("`tofu destroy`", "`tofu apply`"),
        "leftovers": text.replace("leftovers", "list"),
    }
    for needle, body in broken.items():
        path = tmp_path / "COST.md"
        path.write_text(body, encoding="utf-8")
        problems = fdecloud.cost_problems(path, cap_usd=5)
        assert any(needle in p for p in problems), (needle, problems)
    assert any("COST.md" in p for p in fdecloud.cost_problems(tmp_path / "missing.md", cap_usd=5))


@pytest.fixture
def no_live_env(monkeypatch, tmp_path):
    for name in LIVE_VARS:
        monkeypatch.delenv(name, raising=False)
    home = tmp_path / "home"
    (home / ".aws").mkdir(parents=True)
    (home / ".aws" / "credentials").write_text("[default]\naws_access_key_id = AKIAIOSFODNN7EXAMPLE\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIAIOSFODNN7EXAMPLE")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY")
    monkeypatch.setenv("AWS_PROFILE", "default")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", "/tmp/leak.json")
    monkeypatch.setenv("ARM_CLIENT_SECRET", "leak")
    return home


def test_require_cloud_ignores_default_credentials(no_live_env, monkeypatch):
    with pytest.raises(pytest.skip.Exception) as excinfo:
        fdecloud.require_cloud("aws", cap_usd=5)
    message = str(excinfo.value)
    for name in ("FDE_CLOUD_LIVE", "FDE_AWS_VENDOR_PROFILE", "FDE_AWS_REGION", "FDE_CLOUD_BUDGET_USD"):
        assert name in message
    assert "Chi phí và dọn dẹp" in message
    monkeypatch.setenv("FDE_CLOUD_LIVE", "1")
    monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", "5")
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    with pytest.raises(pytest.skip.Exception, match="FDE_AWS_VENDOR_PROFILE"):
        fdecloud.require_cloud("aws", cap_usd=5)
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "fde-vendor")
    cloud = fdecloud.require_cloud("aws", cap_usd=5)
    assert cloud.env["AWS_PROFILE"] == "fde-vendor"
    assert cloud.env["AWS_REGION"] == "us-east-1"
    leaked = [k for k in cloud.env if k.startswith(("AWS_ACCESS", "AWS_SECRET", "AWS_SESSION", "GOOGLE_", "ARM_", "AZURE_"))]
    assert leaked == []
    assert cloud.tags["fde-run"] == cloud.run_id
    assert set(cloud.tags) == {"fde-run", "fde-expires"}
    assert cloud.run_id != fdecloud.require_cloud("aws", cap_usd=5).run_id
    monkeypatch.setenv("FDE_GCP_PROJECT", "fde-lab")
    monkeypatch.setenv("FDE_GCP_CREDENTIALS_FILE", "/secure/sa.json")
    gcp = fdecloud.require_cloud("gcp", cap_usd=5)
    assert gcp.env["GOOGLE_APPLICATION_CREDENTIALS"] == "/secure/sa.json"
    assert "AWS_PROFILE" not in gcp.env and "ARM_CLIENT_SECRET" not in gcp.env


def test_require_cloud_budget_cap(no_live_env, monkeypatch):
    monkeypatch.setenv("FDE_CLOUD_LIVE", "1")
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "fde-vendor")
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    for value in ("12", "abc", "-1", "nan"):
        monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", value)
        with pytest.raises(pytest.skip.Exception, match=r"5(\.0)? USD"):
            fdecloud.require_cloud("aws", cap_usd=5)
    monkeypatch.setenv("FDE_CLOUD_LIVE", "true")
    monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", "5")
    with pytest.raises(pytest.skip.Exception, match="FDE_CLOUD_LIVE"):
        fdecloud.require_cloud("aws", cap_usd=5)


def test_static_check_runs_without_network(tmp_path):
    src = tmp_path / "lab"
    shutil.copytree(FIXTURES / "tofu-aws", src)
    assert fdecloud.static_check(src) == []
    (src / "main.tf").write_text((src / "main.tf").read_text(encoding="utf-8").replace("  region = ", "region     =   "),
                                 encoding="utf-8")
    problems = fdecloud.static_check(src)
    assert any(p.startswith("fmt") and "main.tf" in p for p in problems), problems
    assert not (src / ".terraform").exists()


def test_static_check_rejects_unmocked_test(tmp_path):
    src = tmp_path / "lab"
    shutil.copytree(FIXTURES / "tofu-aws", src)
    test = src / "tests" / "main.tftest.hcl"
    test.write_text(test.read_text(encoding="utf-8").replace('mock_provider "aws" {}\n', ""), encoding="utf-8")
    problems = fdecloud.static_check(src)
    assert any("mock_provider" in p and "main.tftest.hcl" in p for p in problems), problems


class _Session:
    def __init__(self, **clients):
        self.clients = clients

    def client(self, name, **_):
        return self.clients[name]


def _clients():
    ec2 = boto3.client("ec2", region_name="us-east-1", aws_access_key_id="x", aws_secret_access_key="x")
    tagging = boto3.client("resourcegroupstaggingapi", region_name="us-east-1", aws_access_key_id="x",
                           aws_secret_access_key="x")
    return ec2, tagging


def _stub_inventory(ec2_stub, tagging_stub, *, instances=(), volumes=(), addresses=(), nats=(), endpoints=(), tagged=()):
    ec2_stub.add_response("describe_instances", {"Reservations": [{"Instances": list(instances)}]})
    ec2_stub.add_response("describe_volumes", {"Volumes": list(volumes)})
    ec2_stub.add_response("describe_addresses", {"Addresses": list(addresses)})
    ec2_stub.add_response("describe_nat_gateways", {"NatGateways": list(nats)})
    ec2_stub.add_response("describe_vpc_endpoints", {"VpcEndpoints": list(endpoints)})
    tagging_stub.add_response("get_resources", {"ResourceTagMappingList": list(tagged)})


def test_leftovers_finds_untagged_billable():
    ec2, tagging = _clients()
    with Stubber(ec2) as ec2_stub, Stubber(tagging) as tagging_stub:
        _stub_inventory(ec2_stub, tagging_stub, instances=[{"InstanceId": "i-0abc", "State": {"Name": "running"}}],
                        addresses=[{"AllocationId": "eipalloc-1", "PublicIp": "203.0.113.7"}])
        found = fdecloud.leftovers("aws", run_id=None, region="us-east-1", session=_Session(ec2=ec2, resourcegroupstaggingapi=tagging))
        ec2_stub.assert_no_pending_responses()
    assert len(found) == 2
    assert any("i-0abc" in item and "không có tag fde-run" in item for item in found)
    assert any("eipalloc-1" in item for item in found)


def test_leftovers_filters_by_run_id():
    ec2, tagging = _clients()
    mine = [{"Key": "fde-run", "Value": "run1"}]
    other = [{"Key": "fde-run", "Value": "run2"}]
    with Stubber(ec2) as ec2_stub, Stubber(tagging) as tagging_stub:
        _stub_inventory(
            ec2_stub, tagging_stub,
            instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": mine},
                       {"InstanceId": "i-other", "State": {"Name": "stopped"}, "Tags": other}],
            volumes=[{"VolumeId": "vol-1", "State": "available", "Tags": mine}],
            tagged=[{"ResourceARN": "arn:aws:ec2:us-east-1:444455556666:instance/i-mine", "Tags": mine},
                    {"ResourceARN": "arn:aws:s3:::fde-bundle-run1", "Tags": mine}])
        found = fdecloud.leftovers("aws", run_id="run1", region="us-east-1",
                                   session=_Session(ec2=ec2, resourcegroupstaggingapi=tagging))
    assert len(found) == 3
    assert not any("i-other" in item for item in found)
    assert sum("i-mine" in item for item in found) == 1
    assert any("arn:aws:s3:::fde-bundle-run1" in item for item in found)


def test_sweep_refuses_without_run_id():
    for run_id in (None, "", "  ", "*"):
        with pytest.raises(ValueError, match="run_id"):
            fdecloud.sweep("aws", run_id, yes=True, region="us-east-1", session=_Session())
    result = subprocess.run([sys.executable, "-m", "fdecloud", "sweep", "aws"], capture_output=True, text=True,
                            cwd=Path(fdecloud.__file__).parent)
    assert result.returncode == 2
    assert "--run-id" in result.stderr


def test_sweep_deletes_only_tagged_run_and_needs_yes():
    mine = [{"Key": "fde-run", "Value": "run1"}]
    ec2, tagging = _clients()
    with Stubber(ec2) as ec2_stub, Stubber(tagging) as tagging_stub:
        _stub_inventory(ec2_stub, tagging_stub, instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": mine}],
                        addresses=[{"AllocationId": "eipalloc-9", "Tags": mine}])
        planned = fdecloud.sweep("aws", "run1", yes=False, region="us-east-1",
                                 session=_Session(ec2=ec2, resourcegroupstaggingapi=tagging))
        ec2_stub.assert_no_pending_responses()
    assert len(planned) == 2 and all(item.startswith("sẽ xoá") for item in planned)
    ec2, tagging = _clients()
    with Stubber(ec2) as ec2_stub, Stubber(tagging) as tagging_stub:
        _stub_inventory(ec2_stub, tagging_stub,
                        instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": mine},
                                   {"InstanceId": "i-untagged", "State": {"Name": "running"}}],
                        addresses=[{"AllocationId": "eipalloc-9", "Tags": mine}],
                        tagged=[{"ResourceARN": "arn:aws:s3:::fde-bundle-run1", "Tags": mine}])
        ec2_stub.add_response("terminate_instances", {}, {"InstanceIds": ["i-mine"]})
        ec2_stub.add_response("release_address", {}, {"AllocationId": "eipalloc-9"})
        done = fdecloud.sweep("aws", "run1", yes=True, region="us-east-1",
                              session=_Session(ec2=ec2, resourcegroupstaggingapi=tagging))
        ec2_stub.assert_no_pending_responses()
    assert any(item.startswith("đã xoá") and "i-mine" in item for item in done)
    assert any("xoá tay" in item and "fde-bundle-run1" in item for item in done)
    assert not any("i-untagged" in item for item in done)


def test_providers_pinned():
    import testkit

    assert fdecloud.PROVIDERS["hashicorp/aws"] == testkit.TOFU_AWS_PROVIDER
    assert set(fdecloud.PROVIDERS) == {"hashicorp/aws", "hashicorp/google", "hashicorp/azurerm"}
    assert all(v.count(".") == 2 and v.replace(".", "").isdigit() for v in fdecloud.PROVIDERS.values())
    assert fdecloud.mirror_dir() == Path(fdecloud.__file__).parent / "data" / "raw" / "fde-tofu-plugins"


@pytest.mark.parametrize("name, version, body", [
    ("google", "8.12.0", 'provider "google" {\n  project = "fde-lab"\n  region  = "asia-southeast1"\n}\n\n'
                         'resource "google_storage_bucket" "bundle" {\n  name     = "fde-bundle"\n  location = "ASIA"\n\n'
                         '  labels = {\n    "fde-run" = "test123"\n  }\n}\n'),
    ("azurerm", "5.16.0", 'provider "azurerm" {\n  features {}\n  subscription_id = "00000000-0000-0000-0000-000000000000"\n}\n\n'
                          'resource "azurerm_resource_group" "lab" {\n  name     = "fde-lab"\n  location = "southeastasia"\n\n'
                          '  tags = {\n    "fde-run" = "test123"\n  }\n}\n'),
])
def test_static_check_pinned_providers(tmp_path, name, version, body):
    assert fdecloud.PROVIDERS[f"hashicorp/{name}"] == version
    (tmp_path / "main.tf").write_text(
        f'terraform {{\n  required_providers {{\n    {name} = {{\n      source  = "hashicorp/{name}"\n      version = "{version}"\n'
        f"    }}\n  }}\n}}\n\n{body}", encoding="utf-8")
    (tmp_path / "lab.tftest.hcl").write_text(f'mock_provider "{name}" {{}}\n\nrun "plan" {{\n  command = apply\n}}\n',
                                             encoding="utf-8")
    assert fdecloud.static_check(tmp_path) == []
