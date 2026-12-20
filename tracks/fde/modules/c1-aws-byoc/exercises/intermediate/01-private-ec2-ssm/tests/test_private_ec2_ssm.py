import os
import re
import shutil
import tarfile
import time
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 5
ALLOWED_TYPES = {"aws_vpc", "aws_subnet", "aws_route_table", "aws_route_table_association", "aws_security_group",
                 "aws_vpc_endpoint", "aws_instance", "aws_iam_role", "aws_iam_role_policy", "aws_iam_role_policy_attachment",
                 "aws_iam_instance_profile", "aws_s3_bucket", "aws_s3_bucket_public_access_block"}
RESOURCE = re.compile(r'^\s*resource\s+"([^"]+)"', re.M)
ONLINE_TIMEOUT = 600
INSTALL_TIMEOUT = 1800


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def test_offline_plan_types_and_secrets(tmp_path):
    site = ex.path("site")
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(site.rglob("*.tf")))
    assert 'resource "aws_instance"' in text, "chưa có aws_instance.app"
    extra = sorted(set(RESOURCE.findall(text)) - ALLOWED_TYPES)
    assert not extra, f"loại tài nguyên ngoài danh sách cho phép (không IGW, NAT, EIP, đường vòng): {extra}"
    assert not list(site.rglob("*.tf.json")), "không dùng cấu hình dạng JSON"
    problems = fdecloud.static_check(staged(site, tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(site)
    assert not problems, "\n".join(problems)


def bundle_tar(directory: Path, archive: Path) -> Path:
    with tarfile.open(archive, mode="w") as tar:
        for path in sorted(directory.iterdir()):
            tar.add(path, arcname=path.name)
    return archive


def wait_online(ssm, instance_id: str) -> None:
    deadline = time.monotonic() + ONLINE_TIMEOUT
    while time.monotonic() < deadline:
        found = ssm.describe_instance_information(Filters=[{"Key": "InstanceIds", "Values": [instance_id]}])
        if any(item.get("PingStatus") == "Online" for item in found["InstanceInformationList"]):
            return
        time.sleep(15)
    pytest.fail(f"{instance_id} không đăng ký với SSM sau {ONLINE_TIMEOUT} s: kiểm endpoint ssm/ssmmessages/ec2messages, "
                "DNS của VPC và AmazonSSMManagedInstanceCore")


def run_shell(ssm, instance_id: str, commands: list[str]) -> dict:
    command = ssm.send_command(InstanceIds=[instance_id], DocumentName="AWS-RunShellScript",
                               Parameters={"commands": commands, "executionTimeout": [str(INSTALL_TIMEOUT)]})["Command"]
    deadline = time.monotonic() + INSTALL_TIMEOUT + 120
    while time.monotonic() < deadline:
        time.sleep(15)
        try:
            result = ssm.get_command_invocation(CommandId=command["CommandId"], InstanceId=instance_id)
        except ssm.exceptions.InvocationDoesNotExist:
            continue
        if result["Status"] not in ("Pending", "InProgress", "Delayed"):
            return result
    pytest.fail("lệnh SSM chưa xong sau thời gian chờ")


def test_live_install_over_ssm(tmp_path):
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP, customer=True)
    fdecloud.require_budget(cloud, profile=cloud.env["FDE_AWS_CUSTOMER_PROFILE"])
    bundle = Path(os.environ.get("FDE_C1_BUNDLE_DIR", "")).expanduser()
    if not (bundle / "install.sh").is_file():
        pytest.skip("Đặt FDE_C1_BUNDLE_DIR là thư mục bundle do `make bundle` của capstone (M02) tạo, có install.sh")
    import boto3

    install = [
        "set -euo pipefail",
        "dnf install -y docker",
        "systemctl enable --now docker",
        "rm -rf /opt/fde-bundle && mkdir -p /opt/fde-bundle",
        "aws s3 cp s3://{bucket}/bundle.tar /tmp/bundle.tar",
        "tar -xf /tmp/bundle.tar -C /opt/fde-bundle",
        "bash /opt/fde-bundle/install.sh",
        "sh /opt/fde-bundle/verify.sh",
    ]
    region = cloud.env["AWS_REGION"]
    profile = cloud.env["FDE_AWS_CUSTOMER_PROFILE"]
    variables = {"region": region, "azs": [f"{region}a", f"{region}b"], "profile": profile}
    session = boto3.session.Session(profile_name=profile, region_name=region)
    with fdecloud.live_stack(ex.path("site"), cloud, variables=variables) as stack:
        stack.apply()
        out = stack.output()
        archive = bundle_tar(bundle, tmp_path / "bundle.tar")
        session.client("s3").upload_file(str(archive), out["bundle_bucket"], "bundle.tar")
        ssm = session.client("ssm")
        wait_online(ssm, out["instance_id"])
        result = run_shell(ssm, out["instance_id"], [c.format(bucket=out["bundle_bucket"]) for c in install])
        assert result["Status"] == "Success", f"cài qua SSM lỗi:\n{result.get('StandardErrorContent', '')[-2000:]}"
        addresses = session.client("ec2").describe_instances(InstanceIds=[out["instance_id"]])
        instance = addresses["Reservations"][0]["Instances"][0]
        assert "PublicIpAddress" not in instance, "máy không được có IP public"
