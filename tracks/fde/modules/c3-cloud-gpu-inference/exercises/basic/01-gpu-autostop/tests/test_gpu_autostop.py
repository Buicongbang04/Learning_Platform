import re
import shutil
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise, use_solution

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 10
ALLOWED_TYPES = {"aws_security_group", "aws_iam_role", "aws_iam_role_policy_attachment", "aws_iam_instance_profile",
                 "aws_instance"}
RESOURCE = re.compile(r'^\s*resource\s+"([^"]+)"', re.M)
SHUTDOWN = re.compile(r"^\s*(?:sudo\s+)?shutdown\s+-h\s+\+(\d+)\s*$")


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def type_problems(root: Path) -> list[str]:
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(root.glob("*.tf")))
    problems = [f"{p.name}: không dùng cấu hình JSON" for p in sorted(root.glob("*.tf.json"))]
    problems += [f"loại tài nguyên `{t}` ngoài danh sách cho phép {sorted(ALLOWED_TYPES)} (luật SG tách rời mở cổng vào)"
                 for t in sorted(set(RESOURCE.findall(text)) - ALLOWED_TYPES)]
    if re.search(r"^\s*module\s+\"", text, re.M):
        problems.append("không gọi module")
    return problems


def test_gpu_static_autostop():
    template = ex.read("gpu/user_data.sh.tftpl")
    rendered = template.replace("${ttl_minutes}", "37")
    commands = [line for line in rendered.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    assert commands, "user_data.sh.tftpl chưa có lệnh nào"
    match = SHUTDOWN.match(commands[0])
    assert match, "lệnh đầu tiên của user-data phải là `shutdown -h +${ttl_minutes}` (trước mọi lệnh có thể lỗi)"
    assert match.group(1) == "37", "số phút lấy từ ${ttl_minutes}, không ghi cứng"
    assert "fde-deadline.timer" in rendered and "OnBootSec" in rendered and "systemctl enable" in rendered, \
        "`shutdown -h +N` mất sau reboot: user-data phải cài systemd timer fde-deadline.timer kiểm hạn mỗi phút"
    text = ex.read("gpu/main.tf")
    assert re.search(r'instance_initiated_shutdown_behavior\s*=\s*"terminate"', text), \
        "shutdown từ trong máy phải terminate máy, không stop"


def test_offline_plan_and_secrets(tmp_path):
    problems = type_problems(ex.path("gpu"))
    problems += fdecloud.static_check(staged(ex.path("gpu"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("gpu"))
    assert not problems, "\n".join(problems)


def test_live_spot_with_autostop():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP)
    fdecloud.require_budget(cloud)
    import boto3

    region = cloud.env["AWS_REGION"]
    session = boto3.session.Session(profile_name=cloud.env["AWS_PROFILE"], region_name=region)
    with fdecloud.live_stack(ex.path("gpu"), cloud, variables={"region": region, "ttl_minutes": 15}) as stack:
        stack.apply()
        instance_id = stack.output()["instance_id"]
        ec2 = session.client("ec2")
        instance = ec2.describe_instances(InstanceIds=[instance_id])["Reservations"][0]["Instances"][0]
        assert instance.get("InstanceLifecycle") == "spot"
        behavior = ec2.describe_instance_attribute(InstanceId=instance_id, Attribute="instanceInitiatedShutdownBehavior")
        assert behavior["InstanceInitiatedShutdownBehavior"]["Value"] == "terminate"


def test_bypass_rejected(tmp_path):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    work = staged(ex.path("gpu"), tmp_path, "grader.tftest.hcl")
    shutil.copy(FIXTURES / "bypass" / "bypass.tf", work / "bypass.tf")
    main = work / "main.tf"
    main.write_text(main.read_text(encoding="utf-8").replace("    encrypted   = true\n", ""), encoding="utf-8")
    assert any("aws_vpc_security_group_ingress_rule" in p for p in type_problems(work))
    assert "ổ root phải mã hoá" in "\n".join(fdecloud.static_check(work)), "grader phải bắt ổ root không mã hoá"
