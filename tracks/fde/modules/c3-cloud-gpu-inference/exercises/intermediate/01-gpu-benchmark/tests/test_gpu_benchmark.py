import copy
import json
import os
import time
from pathlib import Path

import pytest
import yaml

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
SAMPLE = json.loads((Path(__file__).resolve().parent / "fixtures" / "llama-bench-sample.json").read_text(encoding="utf-8"))
CAP = 10
PRICE = 0.3
ONLINE_TIMEOUT = 900
BENCH_TIMEOUT = 2400


def report():
    return ex.module("report.py")


def test_build_report_from_sample():
    got = report().build_report(copy.deepcopy(SAMPLE), instance_type="g4dn.xlarge", price_per_hour=PRICE)
    assert got["instance_type"] == "g4dn.xlarge" and got["gpu"] == "Tesla T4" and got["model"] == "llm-medium.gguf"
    assert got["tokens_per_s"] == pytest.approx(100.0) and got["prompt_tokens_per_s"] == pytest.approx(2048.0)
    assert got["usd_per_million_tokens"] == pytest.approx(PRICE / (100 * 3600) * 1e6, abs=1e-4)
    assert got["measured_at"] == "2026-12-21T09:00:05Z" and got["llama_cpp_build"] == "0000000"
    assert got["price_per_hour_usd"] == PRICE


def broken(kind: str) -> list[dict]:
    rows = copy.deepcopy(SAMPLE)
    if kind == "thieu-dong-sinh":
        return rows[:1]
    if kind == "hai-dong-sinh":
        return rows + [copy.deepcopy(rows[1])]
    if kind == "thieu-khoa":
        del rows[1]["avg_ts"]
        return rows
    if kind == "hai-model":
        rows[0]["model_filename"] = "/models/khac.gguf"
        return rows
    return []


@pytest.mark.parametrize("kind", ["thieu-dong-sinh", "hai-dong-sinh", "thieu-khoa", "hai-model", "rong"])
def test_build_report_rejects(kind):
    with pytest.raises(ValueError):
        report().build_report(broken(kind), instance_type="g4dn.xlarge", price_per_hour=PRICE)


@pytest.mark.parametrize("price", [0, -1, float("inf"), True])
def test_build_report_rejects_price(price):
    with pytest.raises(ValueError):
        report().build_report(copy.deepcopy(SAMPLE), instance_type="g4dn.xlarge", price_per_hour=price)


def test_write_report_frontmatter(tmp_path):
    data = report().build_report(copy.deepcopy(SAMPLE), instance_type="g4dn.xlarge", price_per_hour=PRICE)
    path = tmp_path / "reports" / "gpu-cloud.md"
    report().write_report(path, data)
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), "báo cáo bắt đầu bằng frontmatter YAML"
    front = yaml.safe_load(text.split("---\n")[1])
    assert front == data
    assert text.split("---\n", 2)[2].strip(), "có phần thân dưới frontmatter"


def test_live_benchmark_on_spot_t4():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP)
    model = Path(os.environ.get("FDE_C3_MODEL", "")).expanduser()
    if not model.is_file():
        pytest.skip("Đặt FDE_C3_MODEL là đường dẫn tệp GGUF của llm-medium (bundle capstone)")
    import boto3

    region = cloud.env["AWS_REGION"]
    session = boto3.session.Session(profile_name=cloud.env["AWS_PROFILE"], region_name=region)
    with fdecloud.live_stack(ex.path("gpu"), cloud, variables={"region": region, "ttl_minutes": 60}) as stack:
        stack.apply()
        out = stack.output()
        session.client("s3").upload_file(str(model), out["model_bucket"], "model.gguf")
        ssm = session.client("ssm")
        deadline = time.monotonic() + ONLINE_TIMEOUT
        while not ssm.describe_instance_information(
                Filters=[{"Key": "InstanceIds", "Values": [out["instance_id"]]}])["InstanceInformationList"]:
            if time.monotonic() > deadline:
                pytest.fail("máy GPU không đăng ký với SSM")
            time.sleep(20)
        commands = [
            "set -euo pipefail", "mkdir -p /models",
            f"aws s3 cp s3://{out['model_bucket']}/model.gguf /models/model.gguf --only-show-errors",
            "docker run --rm --gpus all -v /models:/models ghcr.io/ggml-org/llama.cpp:full-cuda --bench "
            "-m /models/model.gguf -p 512 -n 128 -ngl 99 -o json",
        ]
        sent = ssm.send_command(InstanceIds=[out["instance_id"]], DocumentName="AWS-RunShellScript",
                                Parameters={"commands": commands, "executionTimeout": [str(BENCH_TIMEOUT)]})["Command"]
        deadline = time.monotonic() + BENCH_TIMEOUT + 120
        result = {"Status": "Pending"}
        while result["Status"] in ("Pending", "InProgress", "Delayed") and time.monotonic() < deadline:
            time.sleep(20)
            try:
                result = ssm.get_command_invocation(CommandId=sent["CommandId"], InstanceId=out["instance_id"])
            except ssm.exceptions.InvocationDoesNotExist:
                continue
        assert result["Status"] == "Success", result.get("StandardErrorContent", "")[-2000:]
        output = result["StandardOutputContent"]
        bench = json.loads(output[output.index("["):output.rindex("]") + 1])
        data = report().build_report(bench, instance_type="g4dn.xlarge", price_per_hour=PRICE)
        report().write_report(ex.target / "reports" / "gpu-cloud.md", data)
    assert not fdecloud.leftovers("aws", run_id=cloud.run_id, region=region)
