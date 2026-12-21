import base64
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
MODULE = Path(__file__).resolve().parents[4]
HIDDEN = MODULE / "solutions" / "intermediate" / "03-log-summarizer" / "hidden_cases.yaml"
TIMEOUT = 30
EXAMPLE = (
    '2026-12-01T08:00:01Z level=INFO service=api latency_ms=120 msg="ok"\n'
    '2026-12-01T08:00:02Z level=ERROR service=api latency_ms=900 msg="timeout gọi kho"\n'
    "rác\n"
    "\n"
    '2026-12-01T08:00:03Z level=ERROR service=worker msg="timeout gọi kho"\n'
    "2026-12-01T08:00:04Z level=WARN service=worker latency_ms=40\n"
)
EXAMPLE_OUT = {
    "by_level": {"DEBUG": 0, "ERROR": 2, "INFO": 1, "WARN": 1},
    "lines": 5,
    "malformed": 1,
    "services": {"api": {"count": 2, "errors": 1, "p95_latency_ms": 900},
                 "worker": {"count": 2, "errors": 1, "p95_latency_ms": 40}},
    "top_errors": [{"count": 2, "msg": "timeout gọi kho"}],
}


def run(tmp_path: Path, log: bytes | str, *args: str) -> subprocess.CompletedProcess:
    path = tmp_path / "gateway.log"
    path.write_bytes(log.encode("utf-8") if isinstance(log, str) else log)
    return cli(str(path), *args)


def cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ex.path("summarize.py")), *args], capture_output=True, timeout=TIMEOUT)


def summary(result: subprocess.CompletedProcess) -> dict:
    assert result.returncode == 0, f"exit {result.returncode}, stderr:\n{result.stderr.decode('utf-8', 'replace')[-2000:]}"
    return json.loads(result.stdout.decode("utf-8"))


def line(i: int, rest: str) -> str:
    return f"2026-12-01T08:00:{i:02d}Z {rest}\n"


def test_readme_example(tmp_path):
    result = run(tmp_path, EXAMPLE)
    assert summary(result) == EXAMPLE_OUT
    assert result.stdout.decode("utf-8") == json.dumps(EXAMPLE_OUT, ensure_ascii=False, sort_keys=True) + "\n", \
        "stdout phải là đúng một dòng JSON: khoá sắp xếp, giữ nguyên chữ Unicode"


def test_malformed_lines(tmp_path):
    log = line(1, "level=INFO service=api") + "level=INFO service=api\n" + line(2, "level=INFO") + line(3, "level=INFO service=api latency_ms=abc")
    got = summary(run(tmp_path, log))
    assert (got["lines"], got["malformed"]) == (4, 3)
    assert got["services"] == {"api": {"count": 1, "errors": 0, "p95_latency_ms": None}}


def test_top_errors_order(tmp_path):
    log = "".join(line(i, f"level=ERROR service=api msg={m}") for i, m in enumerate("zyyxxw", 1))
    got = summary(run(tmp_path, log, "--top", "3"))
    assert got["top_errors"] == [{"msg": "x", "count": 2}, {"msg": "y", "count": 2}, {"msg": "w", "count": 1}]


def test_p95_nearest_rank(tmp_path):
    log = "".join(line(i, f"level=INFO service=api latency_ms={v}") for i, v in enumerate([50, 10, 40, 30, 20, 100, 90, 80, 70, 60]))
    assert summary(run(tmp_path, log))["services"]["api"]["p95_latency_ms"] == 100


def test_missing_file(tmp_path):
    missing = tmp_path / "khong-co.log"
    result = cli(str(missing))
    assert result.returncode == 1, f"tệp không đọc được phải exit 1, đang exit {result.returncode}"
    assert str(missing) in result.stderr.decode("utf-8", "replace") and not result.stdout, \
        "báo lỗi kèm đường dẫn ra stderr, stdout để trống"


def test_top_must_be_positive(tmp_path):
    assert run(tmp_path, EXAMPLE, "--top", "0").returncode == 2


def hidden_cases() -> dict[str, dict]:
    if not HIDDEN.is_file():
        return {}
    return {case["id"]: case for case in yaml.safe_load(HIDDEN.read_text(encoding="utf-8"))["cases"]}


@pytest.mark.parametrize("case_id", list(hidden_cases()) or [pytest.param("khong-co", marks=pytest.mark.skip(
    reason="không có hidden_cases.yaml"))])
def test_hidden(case_id, tmp_path):
    case = hidden_cases()[case_id]
    log = base64.b64decode(case["log_base64"]) if "log_base64" in case else case["log"]
    result = run(tmp_path, log, *case["args"])
    if "exit" in case:
        if result.returncode != case["exit"]:
            pytest.fail(f"ca ẩn `{case_id}`: exit code sai ({result.returncode})", pytrace=False)
        return
    if result.returncode != 0:
        pytest.fail(f"ca ẩn `{case_id}`: exit {result.returncode}, stderr:\n"
                    f"{result.stderr.decode('utf-8', 'replace')[-2000:]}", pytrace=False)
    try:
        got = json.loads(result.stdout.decode("utf-8"))
    except ValueError:
        pytest.fail(f"ca ẩn `{case_id}`: stdout không phải JSON", pytrace=False)
    if not isinstance(got, dict):
        pytest.fail(f"ca ẩn `{case_id}`: stdout phải là một object JSON", pytrace=False)
    want = case["expect"]
    wrong = sorted(key for key in set(got) | set(want) if got.get(key) != want.get(key))
    if wrong:
        pytest.fail(f"ca ẩn `{case_id}` sai ở khoá {wrong}", pytrace=False)
