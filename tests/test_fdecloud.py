"""Test cho fdecloud: mọi test chạy offline, không bao giờ gọi cloud thật (AWS giả bằng botocore.stub.Stubber)."""

import json
import os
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
             "FDE_GCP_PROJECT", "FDE_GCP_CREDENTIALS_FILE", "FDE_GCP_IMPERSONATE_SA", "FDE_AZURE_SUBSCRIPTION")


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
    assert fdecloud.iam_problems(_trust(Condition={"StringEquals": {"STS:ExternalID": "fde-c1"}}), kind="trust") == []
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
    for rule, sid in [("action-star", "Admin"), ("no-not", "AllButIam"), ("passrole-star", "PassAny"), ("kms-star", "AllKms")]:
        assert any(f"[{rule}]" in p and sid in p for p in problems), (rule, text)
    single = {"Version": "2012-10-17", "Statement": {"Effect": "Allow", "Action": ["iam:Pass*"], "Resource": ["*"]}}
    assert any("[passrole-star]" in p for p in fdecloud.iam_problems(single, kind="permission"))
    narrow = [
        ("action-star", {"Effect": "Allow", "Action": "*:*", "Resource": "arn:aws:s3:::fde-bundle"}),
        ("action-star", {"Effect": "Allow", "Action": ["s3:GetObject", "*"], "Resource": "arn:aws:s3:::fde-bundle/*"}),
        ("passrole-star", {"Effect": "Allow", "Action": "iam:PassRole", "Resource": "arn:aws:iam::444455556666:role/*"}),
        ("passrole-star", {"Effect": "Allow", "Action": "iam:PassRole", "NotResource": "arn:aws:iam::444455556666:role/admin"}),
    ]
    for rule, statement in narrow:
        assert [p for p in fdecloud.iam_problems({"Statement": [statement]}, kind="permission") if f"[{rule}]" in p], rule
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
    variable = {"Statement": [{"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::b/${aws:username}/*"}]}
    with pytest.raises(ValueError, match="biến policy"):
        fdecloud.allowed([variable], "s3:GetObject", "arn:aws:s3:::b/alice/x")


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
        "secret-key": _random(string.ascii_letters + string.digits, 32),
        "secret-argv": _random(string.ascii_letters + string.digits, 24),
    }
    planted = {
        "aws-access-key": ("main.tf", f'access_key = "{values["aws-access-key"]}"\n'),
        "aws-session-key": ("env.sh", f"export AWS_ACCESS_KEY_ID={values['aws-session-key']}\n"),
        "aws-secret-key": ("prod.tfvars", f'aws_secret_access_key = "{values["aws-secret-key"]}"\n'),
        "private-key-block": ("notes.md", "-----BEGIN RSA " + f"PRIVATE KEY-----\n{values['private-key-block']}\n"),
        "gcp-private-key": ("sa.json", '{"type": "service_account", "private_key": "' + values["gcp-private-key"] + '"}\n'),
        "client-secret": ("azure.yaml", f"client_secret: {values['client-secret']}\n"),
        "secret-key": ("minio.tf", f'secret_key = "{values["secret-key"]}"\n'),
        "secret-argv": ("deploy.sh", f'tofu apply -var "db_password={values["secret-argv"]}"\n'),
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


def test_secret_problems_extra_forms(tmp_path):
    upper = string.ascii_uppercase + string.digits
    (tmp_path / ".gitignore").write_text("*.tfstate*\n*.tfvars\n", encoding="utf-8")
    (tmp_path / "azure.sh").write_text(f"export ARM_CLIENT_SECRET={_random(upper, 30)}\n", encoding="utf-8")
    (tmp_path / "release.md").write_text("-----BEGIN PGP " + "PRIVATE KEY BLOCK-----\n" + _random(upper, 40) + "\n",
                                         encoding="utf-8")
    for name in (".env", ".env.local", "tls.pem", "server.key", "credentials"):
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("ARM_CLIENT_SECRET=\n", encoding="utf-8")
    problems = fdecloud.secret_problems(tmp_path)
    assert any(p.startswith("azure.sh:1:") and "[client-secret]" in p for p in problems), problems
    assert any(p.startswith("release.md:1:") and "[private-key-block]" in p for p in problems), problems
    flagged = sorted(p.split(":")[0] for p in problems if "[secret-file]" in p)
    assert flagged == sorted([".env", ".env.local", "tls.pem", "server.key", "credentials"]), problems
    assert len(problems) == 7, problems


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
    home = no_live_env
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
    with pytest.raises(pytest.skip.Exception, match="FDE_GCP_IMPERSONATE_SA hoặc FDE_GCP_CREDENTIALS_FILE"):
        fdecloud.require_cloud("gcp", cap_usd=5)
    key = home / "sa.json"
    key.write_text('{"type": "service_account"}', encoding="utf-8")
    monkeypatch.setenv("FDE_GCP_CREDENTIALS_FILE", str(key))
    gcp = fdecloud.require_cloud("gcp", cap_usd=5)
    assert gcp.env["GOOGLE_APPLICATION_CREDENTIALS"] == str(key)
    assert gcp.env["CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE"] == str(key)
    assert "AWS_PROFILE" not in gcp.env and "ARM_CLIENT_SECRET" not in gcp.env
    key.write_text('{"type": "authorized_user"}', encoding="utf-8")
    gcp = fdecloud.require_cloud("gcp", cap_usd=5)
    assert "CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE" not in gcp.env, "chỉ đặt override cho key service account"
    monkeypatch.delenv("FDE_GCP_CREDENTIALS_FILE")
    monkeypatch.setenv("FDE_GCP_IMPERSONATE_SA", "lab@fde-lab.iam.gserviceaccount.com")
    gcp = fdecloud.require_cloud("gcp", cap_usd=5)
    assert gcp.env["GOOGLE_IMPERSONATE_SERVICE_ACCOUNT"] == gcp.env["CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT"] \
        == "lab@fde-lab.iam.gserviceaccount.com"
    assert "GOOGLE_APPLICATION_CREDENTIALS" not in gcp.env


def test_require_cloud_rejects_default_profile(no_live_env, monkeypatch):
    monkeypatch.setenv("FDE_CLOUD_LIVE", "1")
    monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", "5")
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "default")
    with pytest.raises(pytest.skip.Exception, match="FDE_AWS_VENDOR_PROFILE khác `default`.*SSO"):
        fdecloud.require_cloud("aws", cap_usd=5)
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "fde-vendor")
    monkeypatch.setenv("FDE_AWS_CUSTOMER_PROFILE", "Default")
    with pytest.raises(pytest.skip.Exception, match="FDE_AWS_CUSTOMER_PROFILE khác `default`"):
        fdecloud.require_cloud("aws", cap_usd=5)
    with pytest.raises(ValueError, match="FDE_AWS_CUSTOMER_PROFILE=default"):
        fdecloud.leftovers("aws", run_id=None)


def test_require_cloud_customer_profile(no_live_env, monkeypatch):
    monkeypatch.setenv("FDE_CLOUD_LIVE", "1")
    monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", "5")
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "fde-vendor")
    assert "FDE_AWS_CUSTOMER_PROFILE" not in fdecloud.require_cloud("aws", cap_usd=5).env
    with pytest.raises(pytest.skip.Exception, match="FDE_AWS_CUSTOMER_PROFILE"):
        fdecloud.require_cloud("aws", cap_usd=5, customer=True)
    monkeypatch.setenv("FDE_AWS_CUSTOMER_PROFILE", "fde-customer")
    cloud = fdecloud.require_cloud("aws", cap_usd=5, customer=True)
    assert cloud.env["FDE_AWS_CUSTOMER_PROFILE"] == "fde-customer" and cloud.env["AWS_PROFILE"] == "fde-vendor"
    with pytest.raises(ValueError, match="customer=True"):
        fdecloud.require_cloud("gcp", cap_usd=5, customer=True)


def test_secret_problems_resource_reference_and_argv_names(tmp_path):
    (tmp_path / ".gitignore").write_text("*.tfstate*\n*.tfvars\n", encoding="utf-8")
    (tmp_path / "azure.tf").write_text(
        'provider "azuread" {\n  client_secret = azuread_application_password.app.value\n}\n'
        'locals {\n  secret_key = aws_iam_access_key.ci.secret\n}\n'
        'locals {\n  client_secret = azuread_application_password.app[0].value\n}\n'
        'locals {\n  client_secret = azuread_application_password.app["prod"].value\n}\n', encoding="utf-8")
    (tmp_path / "plan.sh").write_text(
        'tofu plan -var "key_name=ops" -var "kms_key_id=abc" -var "ssh_key=lab"\n', encoding="utf-8")
    assert fdecloud.secret_problems(tmp_path) == []
    value = _random(string.ascii_letters + string.digits, 24)
    for line in (f'-var "api_token={value}"', f"-var=private_key={value}", f'-var "access_key={value}"',
                 f'-var "admin_secret={value}"', f'-var "db_passwd={value}"',
                 f'-var "apikey={value}"', f'-var "datadog_api_key={value}"'):
        (tmp_path / "plan.sh").write_text(f"tofu apply {line}\n", encoding="utf-8")
        assert [p.split(" ")[1] for p in fdecloud.secret_problems(tmp_path)] == ["[secret-argv]"], line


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


def test_static_check_rejects_outside_symlink(tmp_path):
    src = tmp_path / "lab"
    shutil.copytree(FIXTURES / "tofu-aws", src)
    (tmp_path / "outside.tf").write_text('output "x" {\n  value = 1\n}\n', encoding="utf-8")
    (src / "inside.tf").symlink_to(src / "main.tf")
    problems = fdecloud.static_check(src)
    assert not any("symlink" in p for p in problems), problems
    (src / "inside.tf").unlink()
    (src / "leak.tf").symlink_to(tmp_path / "outside.tf")
    problems = fdecloud.static_check(src)
    assert any(p.startswith("leak.tf: symlink") for p in problems), problems


def test_static_check_needs_mock_for_every_provider(tmp_path):
    src = tmp_path / "lab"
    shutil.copytree(FIXTURES / "tofu-aws", src)
    (src / "google.tf").write_text('provider "google" {\n  project = "fde-lab"\n}\n', encoding="utf-8")
    problems = fdecloud.static_check(src)
    assert any("main.tftest.hcl" in p and "mock_provider" in p and "google" in p and "aws" not in p.split("cho ")[1]
               for p in problems), problems


def test_static_check_runs_in_network_namespace(tmp_path, monkeypatch):
    if not fdecloud.network_namespace_ready():
        pytest.skip("Máy này không chạy được `unshare -rn`; static_check dùng proxy hố đen (setup/fde/CLOUD.md)")
    calls = []
    real = subprocess.run

    def spy(argv, *args, **kwargs):
        calls.append(list(argv))
        return real(argv, *args, **kwargs)

    monkeypatch.setattr(fdecloud.subprocess, "run", spy)
    src = tmp_path / "lab"
    shutil.copytree(FIXTURES / "tofu-aws", src)
    assert fdecloud.static_check(src) == []
    tofu_calls = [argv for argv in calls if "tofu" in argv and argv[:2] != ["tofu", "version"]]
    assert len(tofu_calls) == 4
    assert all(argv[:2] == ["unshare", "-rn"] for argv in tofu_calls)


class _Session:
    def __init__(self, **clients):
        self.clients = clients

    def client(self, name, **_):
        return self.clients[name]


def _client(name):
    return boto3.client(name, region_name="us-east-1", aws_access_key_id="x", aws_secret_access_key="x")


class _Account:
    def __init__(self):
        self.ec2, self.elbv2, self.tagging = _client("ec2"), _client("elbv2"), _client("resourcegroupstaggingapi")
        self.elb = _client("elb")
        self.stubs = [Stubber(self.ec2), Stubber(self.elbv2), Stubber(self.tagging), Stubber(self.elb)]
        self.session = _Session(ec2=self.ec2, elbv2=self.elbv2, resourcegroupstaggingapi=self.tagging, elb=self.elb)

    def __enter__(self):
        for stub in self.stubs:
            stub.activate()
        return self

    def __exit__(self, *exc):
        for stub in self.stubs:
            stub.deactivate()

    def inventory(self, *, instances=(), spots=(), volumes=(), snapshots=(), addresses=(), nats=(), endpoints=(),
                  balancers=(), tagged=(), classic=()):
        ec2, elbv2, tagging, elb = self.stubs
        ec2.add_response("describe_instances", {"Reservations": [{"Instances": list(instances)}]})
        ec2.add_response("describe_spot_instance_requests", {"SpotInstanceRequests": list(spots)})
        ec2.add_response("describe_volumes", {"Volumes": list(volumes)})
        ec2.add_response("describe_snapshots", {"Snapshots": list(snapshots)}, {"OwnerIds": ["self"]})
        ec2.add_response("describe_addresses", {"Addresses": list(addresses)})
        ec2.add_response("describe_nat_gateways", {"NatGateways": list(nats)})
        ec2.add_response("describe_vpc_endpoints", {"VpcEndpoints": list(endpoints)})
        elbv2.add_response("describe_load_balancers", {"LoadBalancers": [{"LoadBalancerArn": arn} for arn, _tags in balancers]})
        if balancers:
            elbv2.add_response("describe_tags", {"TagDescriptions": [{"ResourceArn": arn, "Tags": tags} for arn, tags in balancers]},
                               {"ResourceArns": [arn for arn, _tags in balancers]})
        elb.add_response("describe_load_balancers",
                         {"LoadBalancerDescriptions": [{"LoadBalancerName": name} for name, _tags in classic]})
        if classic:
            elb.add_response("describe_tags", {"TagDescriptions": [{"LoadBalancerName": n, "Tags": t} for n, t in classic]},
                             {"LoadBalancerNames": [name for name, _tags in classic]})
        tagging.add_response("get_resources", {"ResourceTagMappingList": list(tagged)})

    def done(self):
        for stub in self.stubs:
            stub.assert_no_pending_responses()


MINE = [{"Key": "fde-run", "Value": "run1"}]
OTHER = [{"Key": "fde-run", "Value": "run2"}]
LB = "arn:aws:elasticloadbalancing:us-east-1:444455556666:loadbalancer/app/fde/abc"


def test_leftovers_finds_untagged_billable():
    with _Account() as account:
        account.inventory(instances=[{"InstanceId": "i-0abc", "State": {"Name": "running"}}],
                          addresses=[{"AllocationId": "eipalloc-1", "PublicIp": "203.0.113.7"}])
        found = fdecloud.leftovers("aws", run_id=None, region="us-east-1", sessions={"vendor": account.session})
        account.done()
    assert len(found) == 2
    assert any("i-0abc" in item and "không có tag fde-run" in item for item in found)
    assert any("eipalloc-1" in item for item in found)


def test_leftovers_new_billable_types_and_customer_account():
    with _Account() as vendor, _Account() as customer:
        vendor.inventory()
        customer.inventory(spots=[{"SpotInstanceRequestId": "sir-1", "Tags": MINE}],
                           snapshots=[{"SnapshotId": "snap-1"}],
                           balancers=[(LB, MINE)],
                           tagged=[{"ResourceARN": LB, "Tags": MINE}])
        found = fdecloud.leftovers("aws", run_id="  run1 ", region="us-east-1",
                                   sessions={"vendor": vendor.session, "customer": customer.session})
        vendor.done()
        customer.done()
    assert len(found) == 3, found
    assert all(item.startswith("[customer] ") for item in found)
    assert any("spot-request sir-1" in item for item in found)
    assert any("snapshot snap-1" in item and "không có tag" in item for item in found)
    assert sum(LB in item for item in found) == 1


def test_leftovers_filters_by_run_id():
    with _Account() as account:
        account.inventory(
            instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": MINE},
                       {"InstanceId": "i-other", "State": {"Name": "stopped"}, "Tags": OTHER}],
            volumes=[{"VolumeId": "vol-1", "State": "available", "Tags": MINE}],
            tagged=[{"ResourceARN": "arn:aws:ec2:us-east-1:444455556666:instance/i-mine", "Tags": MINE},
                    {"ResourceARN": "arn:aws:s3:::fde-bundle-run1", "Tags": MINE}])
        found = fdecloud.leftovers("aws", run_id="run1", region="us-east-1", sessions={"vendor": account.session})
    assert len(found) == 3
    assert not any("i-other" in item for item in found)
    assert sum("i-mine" in item for item in found) == 1
    assert any("arn:aws:s3:::fde-bundle-run1" in item for item in found)


class _Regions:
    def __init__(self, home, accounts, enabled):
        self.accounts = accounts
        self.lister = _client("ec2")
        self.stub = Stubber(self.lister)
        self.stub.add_response("describe_regions", {"Regions": [{"RegionName": name} for name in enabled]},
                               {"AllRegions": False})
        self.stub.activate()
        self.home, self.listed = home, False

    def client(self, name, region_name, **_):
        if name == "ec2" and region_name == self.home and not self.listed:
            self.listed = True
            return self.lister
        return self.accounts[region_name].session.client(name)


def test_leftovers_and_sweep_scan_every_enabled_region(monkeypatch):
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    lost = [{"InstanceId": "i-lost", "State": {"Name": "running"}, "Tags": MINE}]
    enabled = ["eu-west-1", "us-east-1"]
    with _Account() as home, _Account() as away:
        home.inventory()
        away.inventory(instances=lost)
        session = _Regions("us-east-1", {"us-east-1": home, "eu-west-1": away}, enabled)
        found = fdecloud.leftovers("aws", run_id="run1", sessions={"vendor": session})
        home.done()
        away.done()
    assert found == ["[vendor] instance i-lost (eu-west-1): fde-run=run1"]
    with _Account() as home, _Account() as away:
        home.inventory()
        away.inventory(instances=lost)
        away.stubs[0].add_response("terminate_instances", {}, {"InstanceIds": ["i-lost"]})
        session = _Regions("us-east-1", {"us-east-1": home, "eu-west-1": away}, enabled)
        done = fdecloud.sweep("aws", "run1", yes=True, sessions={"vendor": session})
        away.done()
    assert done == ["đã xoá [vendor] instance i-lost (eu-west-1)"]


def test_leftovers_region_that_cannot_be_scanned_is_not_clean(monkeypatch):
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    for call in (lambda s: fdecloud.leftovers("aws", run_id="run1", sessions=s),
                 lambda s: fdecloud.sweep("aws", "run1", yes=True, sessions=s)):
        with _Account() as home, _Account() as away:
            home.inventory()
            away.stubs[0].add_client_error("describe_instances", "UnauthorizedOperation")
            session = _Regions("us-east-1", {"us-east-1": home, "eu-west-1": away}, ["eu-west-1", "us-east-1"])
            found = call({"vendor": session})
        assert len(found) == 1 and "chưa quét được region eu-west-1" in found[0] and "UnauthorizedOperation" in found[0]


def test_leftovers_blank_run_id_means_all():
    with _Account() as account:
        account.inventory(instances=[{"InstanceId": "i-other", "State": {"Name": "running"}, "Tags": OTHER}])
        found = fdecloud.leftovers("aws", run_id="   ", region="us-east-1", sessions={"vendor": account.session})
    assert len(found) == 1 and "i-other" in found[0]


def test_sweep_refuses_without_run_id():
    for run_id in (None, "", "  ", "*"):
        with pytest.raises(ValueError, match="run_id"):
            fdecloud.sweep("aws", run_id, yes=True, region="us-east-1", sessions={"vendor": _Session()})
    result = subprocess.run([sys.executable, "-m", "fdecloud", "sweep", "aws"], capture_output=True, text=True,
                            cwd=Path(fdecloud.__file__).parent)
    assert result.returncode == 2
    assert "--run-id" in result.stderr


def test_sweep_deletes_only_tagged_run_and_needs_yes():
    with _Account() as account:
        account.inventory(instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": MINE}],
                          addresses=[{"AllocationId": "eipalloc-9", "Tags": MINE}])
        planned = fdecloud.sweep("aws", "run1", yes=False, region="us-east-1", sessions={"vendor": account.session})
        account.done()
    assert len(planned) == 2 and all(item.startswith("sẽ xoá") for item in planned)
    with _Account() as account:
        account.inventory(instances=[{"InstanceId": "i-mine", "State": {"Name": "running"}, "Tags": MINE},
                                     {"InstanceId": "i-untagged", "State": {"Name": "running"}}],
                          spots=[{"SpotInstanceRequestId": "sir-mine", "Tags": MINE},
                                 {"SpotInstanceRequestId": "sir-other", "Tags": OTHER}],
                          snapshots=[{"SnapshotId": "snap-mine", "Tags": MINE}],
                          addresses=[{"AllocationId": "eipalloc-9", "Tags": MINE}],
                          balancers=[(LB, MINE)],
                          tagged=[{"ResourceARN": "arn:aws:s3:::fde-bundle-run1", "Tags": MINE}])
        ec2, elbv2, _tagging, _elb = account.stubs
        ec2.add_response("cancel_spot_instance_requests", {}, {"SpotInstanceRequestIds": ["sir-mine"]})
        ec2.add_response("terminate_instances", {}, {"InstanceIds": ["i-mine"]})
        elbv2.add_response("delete_load_balancer", {}, {"LoadBalancerArn": LB})
        ec2.add_response("release_address", {}, {"AllocationId": "eipalloc-9"})
        ec2.add_response("delete_snapshot", {}, {"SnapshotId": "snap-mine"})
        done = fdecloud.sweep("aws", " run1 ", yes=True, region="us-east-1", sessions={"vendor": account.session})
        account.done()
    deleted = [item for item in done if item.startswith("đã xoá")]
    assert [item.split()[3] for item in deleted] == ["spot-request", "instance", "load-balancer", "elastic-ip", "snapshot"]
    assert any("xoá tay" in item and "fde-bundle-run1" in item for item in done)
    assert not any("i-untagged" in item or "sir-other" in item for item in done)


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


GCP_ASSETS = [
    {"name": "//compute.googleapis.com/projects/p/zones/a/instances/vm1", "assetType": "compute.googleapis.com/Instance",
     "labels": {"fde-run": "run1"}},
    {"name": "//compute.googleapis.com/projects/p/zones/a/disks/old", "assetType": "compute.googleapis.com/Disk", "labels": {}},
    {"name": "//compute.googleapis.com/projects/p/zones/a/instances/vm2", "assetType": "compute.googleapis.com/Instance",
     "labels": {"fde-run": "run2"}},
]
GCP_LABELLED = [
    {"name": "//iam.googleapis.com/projects/p/serviceAccounts/sa", "assetType": "iam.googleapis.com/ServiceAccount",
     "labels": {"fde-run": "run1"}},
    GCP_ASSETS[0],
]


def gcp_runner(calls):
    def run(args):
        calls.append(args)
        return json.dumps(GCP_LABELLED if any(a.startswith("--query=") for a in args) else GCP_ASSETS)
    return run


def test_leftovers_gcp_by_run_id():
    calls = []
    found = fdecloud.leftovers("gcp", run_id="run1", project="p", runner=gcp_runner(calls))
    assert any("instances/vm1" in f and "fde-run=run1" in f for f in found)
    assert any("disks/old" in f and "không có label" in f for f in found)
    assert not any("vm2" in f for f in found)
    assert any("serviceAccounts/sa" in f for f in found)
    assert len([f for f in found if "vm1" in f]) == 1
    assert ["--scope=projects/p" in c for c in calls] == [True, True]
    assert any("--query=labels.fde-run=run1" in c for c in calls)


def test_leftovers_gcp_needs_project(monkeypatch):
    monkeypatch.delenv("FDE_GCP_PROJECT", raising=False)
    with pytest.raises(ValueError, match="FDE_GCP_PROJECT"):
        fdecloud.leftovers("gcp", run_id=None, runner=gcp_runner([]))


def test_leftovers_gcp_all_runs_when_blank():
    calls = []
    found = fdecloud.leftovers("gcp", run_id=" ", project="p", runner=gcp_runner(calls))
    assert any("vm2" in f for f in found)
    assert any("--query=labels.fde-run:*" in c for c in calls)


LIVE_TF = '''variable "tags" {
  type = map(string)
}

variable "run_id" {
  type = string
}

variable "marker" {
  type = string
}

resource "terraform_data" "probe" {
  input = "${var.marker}/${var.run_id}-${var.tags["fde-run"]}"

  provisioner "local-exec" {
    when    = destroy
    command = "touch ${self.input}"
  }
}

output "value" {
  value = terraform_data.probe.output
}
'''


def test_live_stack_destroys_even_on_failure(tmp_path, monkeypatch):
    if not shutil.which("tofu"):
        pytest.skip("Chưa cài tofu")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIAIOSFODNN7EXAMPLE")
    src = tmp_path / "src"
    src.mkdir()
    (src / "main.tf").write_text(LIVE_TF, encoding="utf-8")
    marks = tmp_path / "marks"
    marks.mkdir()
    cloud = fdecloud.CloudEnv("aws", {"PATH": os.environ["PATH"], "HOME": str(tmp_path)}, "run123abc", {"fde-run": "run123abc"}, 5)
    with pytest.raises(RuntimeError):
        with fdecloud.live_stack(src, cloud, variables={"marker": str(marks)}, check_leftovers=lambda c: []) as stack:
            stack.apply()
            assert stack.output()["value"] == f"{marks}/run123abc-run123abc"
            assert "AWS_ACCESS_KEY_ID" not in stack.env
            raise RuntimeError("test lỗi giữa chừng")
    assert (marks / "run123abc-run123abc").is_file(), "destroy phải chạy khi thân with lỗi"


def test_leftovers_classic_elb_and_budget_excluded():
    budget = "arn:aws:budgets::444455556666:budget/fde-c1-run1"
    with _Account() as account:
        account.inventory(classic=[("old-elb", [{"Key": "team", "Value": "x"}]), ("mine", MINE)],
                          tagged=[{"ResourceARN": budget, "Tags": MINE}])
        found = fdecloud.leftovers("aws", run_id="run1", region="us-east-1", sessions={"vendor": account.session})
        account.done()
    assert any("classic-load-balancer old-elb" in f and "không có tag" in f for f in found), found
    assert any("classic-load-balancer mine" in f for f in found), found
    assert not any("budgets" in f for f in found), "budget không phải tài nguyên sót (gỡ sau cùng, có chủ đích)"


def test_leftovers_gcp_ignores_notification_channel():
    channel = {"name": "//monitoring.googleapis.com/projects/p/notificationChannels/1",
               "assetType": "monitoring.googleapis.com/NotificationChannel", "labels": {"fde-run": "run1"}}

    def run(args):
        return json.dumps([channel] if any(a.startswith("--query=") for a in args) else [])

    assert fdecloud.leftovers("gcp", run_id="run1", project="p", runner=run) == []
    assert "compute.googleapis.com/GlobalForwardingRule" in fdecloud.GCP_BILLABLE
    assert "compute.googleapis.com/MachineImage" in fdecloud.GCP_BILLABLE


def test_iam_service_star_and_wildcard_principals():
    policy = {"Statement": [{"Effect": "Allow", "Action": ["s3:*", "sts:*"], "Resource": "*"},
                            {"Effect": "Allow", "Action": "iam:*", "NotResource": "arn:aws:iam::1:role/x"},
                            {"Effect": "Allow", "Action": "s3:*", "Resource": "arn:aws:s3:::b/*"}]}
    problems = fdecloud.iam_problems(policy, kind="permission")
    assert sum("[service-star]" in p for p in problems) == 2, problems
    for key in ("Service", "Federated"):
        trust = {"Statement": [{"Effect": "Allow", "Principal": {key: "*"}, "Action": "sts:AssumeRole"}]}
        assert any("[principal-wildcard]" in p for p in fdecloud.iam_problems(trust, kind="trust"))
    ok = {"Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
    assert fdecloud.iam_problems(ok, kind="trust") == []


def test_iam_warns_root_principal():
    def trust(principal, condition):
        return {"Statement": [{"Effect": "Allow", "Principal": {"AWS": principal}, "Action": "sts:AssumeRole",
                               "Condition": condition}]}
    external = {"StringEquals": {"sts:ExternalId": "x"}}
    assert fdecloud.iam_warnings(trust("arn:aws:iam::111111111111:root", external))
    assert fdecloud.iam_warnings(trust("111111111111", external))
    narrowed = {"StringEquals": {"sts:ExternalId": "x"}, "ArnEquals": {"aws:PrincipalArn": "arn:aws:iam::1:role/d"}}
    assert not fdecloud.iam_warnings(trust("arn:aws:iam::111111111111:root", narrowed))
    assert not fdecloud.iam_warnings(trust("arn:aws:iam::111111111111:role/deployer", external))


def test_require_cloud_ignores_live_flag_from_env_file(no_live_env, monkeypatch, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("FDE_AWS_REGION=us-east-1\nFDE_CLOUD_LIVE=1\n", encoding="utf-8")
    monkeypatch.setattr(fdecloud, "ENV_FILE", env_file)
    monkeypatch.setenv("FDE_CLOUD_LIVE", "1")
    monkeypatch.setenv("FDE_CLOUD_BUDGET_USD", "5")
    monkeypatch.setenv("FDE_AWS_REGION", "us-east-1")
    monkeypatch.setenv("FDE_AWS_VENDOR_PROFILE", "fde-vendor")
    with pytest.raises(pytest.skip.Exception, match="xoá dòng FDE_CLOUD_LIVE"):
        fdecloud.require_cloud("aws", cap_usd=5)
    env_file.write_text("FDE_AWS_REGION=us-east-1\n# FDE_CLOUD_LIVE=1\n", encoding="utf-8")
    assert fdecloud.require_cloud("aws", cap_usd=5).provider == "aws"


FAKE_TOFU = """#!/usr/bin/env bash
log="$FAKE_DIR/calls.log"
echo "$1" >> "$log"
case "$1" in
  init) exit 0 ;;
  apply)
    trap 'echo int >> "$FAKE_DIR/apply-int"; sleep 1; exit 130' INT
    for i in $(seq 1 600); do sleep 0.1; done
    exit 0 ;;
  destroy) touch "$FAKE_DIR/destroyed"; exit "${FAKE_DESTROY_CODE:-0}" ;;
  output) echo '{}' ;;
esac
"""


def fake_cloud(tmp_path, **extra):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    tofu = bin_dir / "tofu"
    tofu.write_text(FAKE_TOFU, encoding="utf-8")
    tofu.chmod(0o755)
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(tmp_path), "FAKE_DIR": str(tmp_path), **extra}
    src = tmp_path / "src"
    src.mkdir()
    (src / "main.tf").write_text("", encoding="utf-8")
    return fdecloud.CloudEnv("aws", env, "run123abc", {"fde-run": "run123abc"}, 5), src


def send_later(sig, delay=0.5):
    import os as _os
    import threading

    timer = threading.Timer(delay, lambda: _os.kill(_os.getpid(), sig))
    timer.start()
    return timer


def test_ctrl_c_waits_for_tofu_then_destroys(tmp_path):
    import signal
    import time

    cloud, src = fake_cloud(tmp_path)
    send_later(signal.SIGINT)
    started = time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        with fdecloud.live_stack(src, cloud, check_leftovers=lambda c: []) as stack:
            stack.apply()
    assert (tmp_path / "apply-int").is_file(), "tofu apply phải nhận SIGINT"
    assert time.monotonic() - started >= 1.2, "phải chờ tofu tự thoát (trap ngủ 1 s), không giết sớm"
    assert (tmp_path / "destroyed").is_file(), "destroy vẫn chạy sau Ctrl-C"


def test_sigterm_still_destroys(tmp_path):
    import signal

    cloud, src = fake_cloud(tmp_path)
    send_later(signal.SIGTERM)
    with pytest.raises(fdecloud.Interrupted):
        with fdecloud.live_stack(src, cloud, check_leftovers=lambda c: []) as stack:
            stack.apply()
    assert (tmp_path / "apply-int").is_file()
    assert (tmp_path / "destroyed").is_file()
    assert signal.getsignal(signal.SIGTERM) is not fdecloud._raise_interrupted, "trả lại handler cũ khi thoát"


def test_failed_destroy_keeps_state_and_prints_script(tmp_path):
    cloud, src = fake_cloud(tmp_path, FAKE_DESTROY_CODE="1")
    with pytest.raises(pytest.fail.Exception, match="destroy.sh") as error:
        with fdecloud.live_stack(src, cloud, check_leftovers=lambda c: []):
            pass
    script = Path(str(error.value).split("bash ", 1)[1].split()[0])
    assert script.is_file() and (script.parent / "work").is_dir(), "giữ thư mục state khi destroy lỗi"
    assert "destroy -auto-approve" in script.read_text(encoding="utf-8")
    shutil.rmtree(script.parent)


def test_leftovers_after_destroy_fail(tmp_path):
    cloud, src = fake_cloud(tmp_path)
    with pytest.raises(pytest.fail.Exception, match="sweep aws --run-id run123abc"):
        with fdecloud.live_stack(src, cloud, check_leftovers=lambda c: ["[vendor] instance i-1"]):
            pass


def test_leftovers_reported_to_stderr_when_body_failed(tmp_path, capsys):
    cloud, src = fake_cloud(tmp_path)
    with pytest.raises(RuntimeError, match="gốc"):
        with fdecloud.live_stack(src, cloud, check_leftovers=lambda c: ["[vendor] instance i-1"]):
            raise RuntimeError("lỗi gốc")
    assert "instance i-1" in capsys.readouterr().err


def _budget_session(budgets=None, missing=False):
    sts, budget = _client("sts"), _client("budgets")
    stubs = [Stubber(sts), Stubber(budget)]
    stubs[0].add_response("get_caller_identity", {"Account": "222222222222", "Arn": "arn:aws:iam::222222222222:user/x",
                                                  "UserId": "x"})
    if missing:
        stubs[1].add_client_error("describe_budgets", "NotFoundException", expected_params={"AccountId": "222222222222"})
    else:
        stubs[1].add_response("describe_budgets", {"Budgets": budgets or []}, {"AccountId": "222222222222"})
    for stub in stubs:
        stub.activate()
    return _Session(sts=sts, budgets=budget), stubs


def _budget(name, amount, kind="COST"):
    return {"BudgetName": name, "BudgetLimit": {"Amount": str(amount), "Unit": "USD"}, "TimeUnit": "MONTHLY",
            "BudgetType": kind}


def test_require_budget_gate():
    cloud = fdecloud.CloudEnv("aws", {"AWS_PROFILE": "fde-customer", "AWS_REGION": "us-east-1"}, "r", {}, 5)
    session, stubs = _budget_session([_budget("fde-c1-r", 5)])
    assert fdecloud.require_budget(cloud, session=session) == ["fde-c1-r: 5 USD/MONTHLY"]
    for budgets, missing in (([_budget("big", 500)], False), ([_budget("usage", 1, "USAGE")], False), (None, True)):
        session, stubs = _budget_session(budgets, missing)
        with pytest.raises(pytest.skip.Exception, match="chưa có budget COST ≤ 5 USD.*fdecloud budget aws"):
            fdecloud.require_budget(cloud, profile="fde-customer", session=session)
