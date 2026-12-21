import os
import subprocess
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
ROOT = Path(__file__).resolve().parents[6]
CAP = 5
FAKE = '''#!/usr/bin/env bash
echo "{name} $*" >> "$FAKE_LOG"
code_var="FAKE_{upper}_CODES"
codes=${{!code_var:-}}
count_file="$FAKE_LOG.{name}.count"
n=$(( $(cat "$count_file" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$count_file"
code=$(echo "$codes" | cut -d, -f"$n")
exit "${{code:-0}}"
'''


def run_teardown(tmp_path: Path, *args: str, run_id: str = "run42", tofu: str = "", uv: str = "") -> tuple[int, list[str], str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for name in ("tofu", "uv"):
        fake = bin_dir / name
        fake.write_text(FAKE.format(name=name, upper=name.upper()), encoding="utf-8")
        fake.chmod(0o755)
    log = tmp_path / "calls.log"
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "FAKE_LOG": str(log), "FAKE_TOFU_CODES": tofu, "FAKE_UV_CODES": uv,
           "RUN_ID": run_id}
    result = subprocess.run(["bash", str(ex.path("teardown.sh")), *args], env=env, capture_output=True, text=True,
                            timeout=30)
    calls = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
    return result.returncode, calls, result.stdout + result.stderr


def destroys(calls: list[str], directory: str) -> int:
    return sum(1 for c in calls if c.startswith("tofu ") and f"-chdir={directory}" in c and " destroy" in c)


def leftovers_calls(calls: list[str]) -> list[str]:
    return [c for c in calls if c.startswith("uv ") and "fdecloud leftovers aws" in c and "--run-id run42" in c]


def test_keeps_budget_by_default(tmp_path):
    code, calls, out = run_teardown(tmp_path, "S", "B")
    assert code == 0, out
    assert destroys(calls, "S") == 1 and destroys(calls, "B") == 0, calls
    assert len(leftovers_calls(calls)) == 1, calls
    assert calls.index(leftovers_calls(calls)[0]) > 0, "leftovers chạy sau destroy của site"


def test_budget_last(tmp_path):
    code, calls, out = run_teardown(tmp_path, "S", "B", "--with-budget")
    assert code == 0, out
    order = [c for c in calls if destroys([c], "S") or destroys([c], "B") or leftovers_calls([c])]
    assert [destroys([c], "S") for c in order] == [1, 0, 0] and destroys([order[2]], "B") == 1, calls


def test_leftovers_block_budget_removal(tmp_path):
    code, calls, out = run_teardown(tmp_path, "S", "B", "--with-budget", uv="1")
    assert code != 0, "còn tài nguyên sót thì phải thoát lỗi"
    assert destroys(calls, "B") == 0, "không gỡ budget khi còn tài nguyên"
    assert "sweep aws --run-id run42" in out, "in lệnh sweep đúng run_id"


def test_destroy_retried_then_reported(tmp_path):
    code, calls, out = run_teardown(tmp_path, "S", "B", "--with-budget", tofu="1,1", uv="1")
    assert code != 0
    assert destroys(calls, "S") == 2, "destroy lỗi thì thử lại đúng một lần"
    assert leftovers_calls(calls), "destroy lỗi vẫn chạy leftovers để biết còn gì"
    assert destroys(calls, "B") == 0
    (tmp_path / "again").mkdir()
    code, calls, out = run_teardown(tmp_path / "again", "S", "B", tofu="1,0")
    assert code == 0 and destroys(calls, "S") == 2, "lần thử lại thành công thì teardown xong"


def test_requires_run_id(tmp_path):
    code, calls, out = run_teardown(tmp_path, "S", "B", run_id="")
    assert code == 2 and not calls, "thiếu RUN_ID thì thoát mã 2 và không chạy lệnh nào"
    code, calls, out = run_teardown(tmp_path, "S")
    assert code == 2 and not calls, "thiếu thư mục thì thoát mã 2"


def test_script_safety():
    text = ex.read("teardown.sh")
    assert "set -euo pipefail" in text and "fdecloud leftovers" in text, "script dừng ở lỗi đầu tiên và luôn chạy leftovers"
    problems = fdecloud.secret_problems(ex.path("teardown.sh").parent)
    assert not problems, "\n".join(problems)


def test_live_budget_survives_teardown():
    cloud = fdecloud.require_cloud("aws", cap_usd=CAP, customer=True)
    email = os.environ.get("FDE_CLOUD_ALERT_EMAIL", "").strip()
    if not email:
        pytest.skip("Cần FDE_CLOUD_ALERT_EMAIL (email nhận cảnh báo budget) trong setup/.env")
    import boto3

    region = cloud.env["AWS_REGION"]
    customer = cloud.env["FDE_AWS_CUSTOMER_PROFILE"]
    owner = boto3.session.Session(profile_name=customer, region_name=region)
    account = owner.client("sts").get_caller_identity()["Account"]
    site_vars = {"region": region, "azs": [f"{region}a", f"{region}b"], "profile": customer}
    budget_vars = {"alert_email": email, "region": region, "profile": customer}
    with fdecloud.live_stack(ex.path("budget"), cloud, variables=budget_vars) as budget:
        budget.apply()
        name = budget.output()["budget_name"]
        with fdecloud.live_stack(ex.path("site"), cloud, variables=site_vars) as site:
            site.apply()
            env = dict(site.env, RUN_ID=cloud.run_id, FDE_AWS_VENDOR_PROFILE=cloud.env["AWS_PROFILE"],
                       FDE_AWS_CUSTOMER_PROFILE=customer, FDE_AWS_REGION=region)
            result = subprocess.run(["bash", str(ex.path("teardown.sh")), str(site.workdir), str(budget.workdir)],
                                    cwd=ROOT, env=env, capture_output=True, text=True, timeout=fdecloud.LIVE_TIMEOUT)
            assert result.returncode == 0, result.stdout + result.stderr
        owner.client("budgets").describe_budget(AccountId=account, BudgetName=name)
