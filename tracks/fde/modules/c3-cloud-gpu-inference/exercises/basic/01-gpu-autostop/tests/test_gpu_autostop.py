import re
import shutil
from pathlib import Path

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 10
SHUTDOWN = re.compile(r"^\s*(?:sudo\s+)?shutdown\s+-h\s+\+(\d+)\s*$")


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def test_gpu_static_autostop():
    template = ex.read("gpu/user_data.sh.tftpl")
    rendered = template.replace("${ttl_minutes}", "37")
    commands = [line for line in rendered.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    assert commands, "user_data.sh.tftpl chưa có lệnh nào"
    match = SHUTDOWN.match(commands[0])
    assert match, "lệnh đầu tiên của user-data phải là `shutdown -h +${ttl_minutes}` (trước mọi lệnh có thể lỗi)"
    assert match.group(1) == "37", "số phút lấy từ ${ttl_minutes}, không ghi cứng"
    text = ex.read("gpu/main.tf")
    assert re.search(r'instance_initiated_shutdown_behavior\s*=\s*"terminate"', text), \
        "shutdown từ trong máy phải terminate máy, không stop"


def test_offline_plan_and_secrets(tmp_path):
    problems = fdecloud.static_check(staged(ex.path("gpu"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("gpu"))
    assert not problems, "\n".join(problems)


def test_live_spot_with_autostop():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP)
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
    assert not fdecloud.leftovers("aws", run_id=cloud.run_id, region=region)
