import time
from datetime import datetime, timedelta, timezone

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
CAP = 10
NOW = datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)
TTL_MINUTES = 10
TERMINATE_TIMEOUT = 25 * 60


def audit():
    return ex.module("audit.py")


def instance(ident="i-good", kind="g4dn.xlarge", state="running", spot=True, expires="2026-12-22", minutes=30):
    item = {"InstanceId": ident, "InstanceType": kind, "State": {"Name": state},
            "LaunchTime": NOW - timedelta(minutes=minutes), "Tags": []}
    if spot:
        item["InstanceLifecycle"] = "spot"
    if expires is not None:
        item["Tags"].append({"Key": "fde-expires", "Value": expires})
    return item


def problems(*items, behavior="terminate"):
    return audit().autostop_problems(list(items), {i["InstanceId"]: behavior for i in items}, now=NOW)


def test_clean_gpu_passes():
    assert problems(instance()) == []


@pytest.mark.parametrize(("kwargs", "needle"), [
    pytest.param({"spot": False}, "spot", id="on-demand"),
    pytest.param({"expires": None}, "fde-expires", id="thieu-tag"),
    pytest.param({"expires": "2026-12-20"}, "fde-expires", id="qua-han"),
    pytest.param({"expires": "mai"}, "fde-expires", id="tag-sai-dang"),
    pytest.param({"minutes": 121}, "121", id="chay-qua-lau"),
])
def test_each_layer_reported(kwargs, needle):
    found = problems(instance(**kwargs))
    assert len(found) == 1 and needle in found[0] and "i-good" in found[0], found


def test_stop_behavior_reported():
    found = problems(instance(), behavior="stop")
    assert len(found) == 1 and "terminate" in found[0]


def test_only_live_gpu_instances():
    items = [instance("i-cpu", kind="t3.large", spot=False, expires=None),
             instance("i-done", state="terminated", spot=False, expires=None),
             instance("i-stopped", state="stopped", spot=False, expires=None),
             instance("i-p3", kind="p3.2xlarge", spot=False),
             instance("i-g6", kind="g6.xlarge", expires=None)]
    found = audit().autostop_problems(items, {}, now=NOW)
    owners = {line.split(" ", 1)[0] for line in found}
    assert owners == {"i-p3", "i-g6"}, found


def test_naive_now_rejected():
    with pytest.raises(ValueError):
        audit().autostop_problems([instance()], {"i-good": "terminate"}, now=NOW.replace(tzinfo=None))


def test_live_ttl_terminates_itself():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP)
    import boto3

    region = cloud.env["AWS_REGION"]
    ec2 = boto3.session.Session(profile_name=cloud.env["AWS_PROFILE"], region_name=region).client("ec2")
    with fdecloud.live_stack(ex.path("gpu"), cloud, variables={"region": region, "ttl_minutes": TTL_MINUTES}) as stack:
        stack.apply()
        ident = stack.output()["instance_id"]
        item = ec2.describe_instances(InstanceIds=[ident])["Reservations"][0]["Instances"][0]
        behavior = ec2.describe_instance_attribute(InstanceId=ident, Attribute="instanceInitiatedShutdownBehavior")
        found = audit().autostop_problems([item], {ident: behavior["InstanceInitiatedShutdownBehavior"]["Value"]},
                                          now=datetime.now(timezone.utc))
        assert not found, found
        deadline = time.monotonic() + TERMINATE_TIMEOUT
        while item["State"]["Name"] != "terminated":
            if time.monotonic() > deadline:
                pytest.fail(f"{ident} chưa tự terminate sau {TERMINATE_TIMEOUT // 60} phút (TTL {TTL_MINUTES} phút)")
            time.sleep(30)
            item = ec2.describe_instances(InstanceIds=[ident])["Reservations"][0]["Instances"][0]
    assert not fdecloud.leftovers("aws", run_id=cloud.run_id, region=region)
