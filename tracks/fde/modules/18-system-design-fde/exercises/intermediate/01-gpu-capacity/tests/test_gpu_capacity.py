import math
import random
import re
from pathlib import Path

import pytest
import yaml

import fdesoft
from testkit import Exercise, use_solution

ex = Exercise(__file__)
HERE = Path(__file__).resolve().parent
WORKLOAD = yaml.safe_load((HERE / "fixtures" / "workload.yaml").read_text(encoding="utf-8"))
SOLUTION = HERE.parents[3] / "solutions" / "intermediate" / "01-gpu-capacity"
CONTROL = SOLUTION / "controls" / "capacity-vague.md"
RUBRIC = HERE.parent / "rubric.yaml"
REL = 0.01
MIN_BODY = 500


def reference(data):
    gpu = data["gpu"]
    seconds = {t["name"]: t["peak_requests_per_hour"] * (t["prompt_tokens"] / gpu["prefill_tokens_per_second"]
                                                         + t["output_tokens"] / gpu["decode_tokens_per_second"])
               for t in data["tenants"]}
    total = sum(seconds.values())
    busy = total / 3600
    serving = math.ceil(busy / data["utilization_cap"] - 1e-9)
    return {"busy_gpus": busy, "gpus": serving + data["spare_gpus"], "peak_utilization": busy / serving if serving else 0.0,
            "shares": {k: (v / total if total else 0.0) for k, v in seconds.items()}}


def same(got, want, rel=1e-9):
    assert set(got) == {"busy_gpus", "gpus", "peak_utilization", "shares"}, f"khoá trả về sai: {sorted(got)}"
    assert got["gpus"] == want["gpus"], f"gpus = {got['gpus']}, công thức cho {want['gpus']}"
    for key in ("busy_gpus", "peak_utilization"):
        assert got[key] == pytest.approx(want[key], rel=rel, abs=1e-9), key
    assert set(got["shares"]) == set(want["shares"])
    for name, share in want["shares"].items():
        assert got["shares"][name] == pytest.approx(share, rel=rel, abs=1e-9), f"shares.{name}"


def random_inputs(rng):
    return {"tenants": [{"name": f"t{i}", "peak_requests_per_hour": rng.randint(0, 20000), "prompt_tokens": rng.randint(0, 8000),
                         "output_tokens": rng.randint(0, 2000)} for i in range(rng.randint(1, 5))],
            "gpu": {"prefill_tokens_per_second": rng.uniform(500, 20000), "decode_tokens_per_second": rng.uniform(50, 3000)},
            "utilization_cap": rng.choice([0.5, 0.6, 0.75, 1.0]), "spare_gpus": rng.randint(0, 2)}


def test_plan_worked_example():
    same(ex.module("gpu_plan.py").plan(WORKLOAD["inputs"]), reference(WORKLOAD["inputs"]))
    assert ex.module("gpu_plan.py").plan(WORKLOAD["inputs"])["gpus"] == 4


def test_plan_exact_multiple_not_rounded_up():
    data = {"tenants": [{"name": "a", "peak_requests_per_hour": 3600, "prompt_tokens": 0, "output_tokens": 900}],
            "gpu": {"prefill_tokens_per_second": 1000, "decode_tokens_per_second": 900}, "utilization_cap": 0.5, "spare_gpus": 0}
    assert ex.module("gpu_plan.py").plan(data)["gpus"] == 2, "1 GPU bận / trần 0,5 = đúng 2 GPU, không làm tròn lên 3"


def test_plan_zero_demand():
    data = dict(WORKLOAD["inputs"], tenants=[{"name": "a", "peak_requests_per_hour": 0, "prompt_tokens": 100, "output_tokens": 10}])
    got = ex.module("gpu_plan.py").plan(data)
    assert got["gpus"] == 1 and got["busy_gpus"] == 0 and got["peak_utilization"] == 0 and got["shares"] == {"a": 0}


@pytest.mark.parametrize("seed", range(25))
def test_plan_random(seed):
    data = random_inputs(random.Random(1801 + seed))
    same(ex.module("gpu_plan.py").plan(data), reference(data))


BAD = [
    pytest.param({"tenants": [], "gpu": {"prefill_tokens_per_second": 1, "decode_tokens_per_second": 1},
                  "utilization_cap": 0.5, "spare_gpus": 0}, id="khong-tenant"),
    pytest.param(dict(WORKLOAD["inputs"], utilization_cap=0), id="tran-0"),
    pytest.param(dict(WORKLOAD["inputs"], utilization_cap=1.2), id="tran-tren-1"),
    pytest.param(dict(WORKLOAD["inputs"], spare_gpus=-1), id="du-phong-am"),
    pytest.param(dict(WORKLOAD["inputs"], spare_gpus=1.0), id="du-phong-khong-nguyen"),
    pytest.param(dict(WORKLOAD["inputs"], gpu={"prefill_tokens_per_second": 0, "decode_tokens_per_second": 9}), id="thong-luong-0"),
    pytest.param(dict(WORKLOAD["inputs"], tenants=WORKLOAD["inputs"]["tenants"] * 2), id="ten-trung"),
    pytest.param(dict(WORKLOAD["inputs"], tenants=[{"name": "a", "peak_requests_per_hour": True, "prompt_tokens": 1,
                                                    "output_tokens": 1}]), id="bool"),
]


@pytest.mark.parametrize("data", BAD)
def test_plan_invalid(data):
    module = ex.module("gpu_plan.py")
    with pytest.raises(module.PlanError):
        module.plan(data)
    assert issubclass(module.PlanError, ValueError)


def doc() -> dict:
    return fdesoft.frontmatter(ex.path("capacity.md"))


def test_capacity_inputs_from_workload():
    assert doc().get("inputs") == WORKLOAD["inputs"], "`inputs` phải chép đúng `inputs` của workload.yaml"


def test_capacity_outputs_recomputed():
    given, want = doc().get("outputs"), reference(WORKLOAD["inputs"])
    assert isinstance(given, dict), "`outputs` phải là mapping"
    assert given.get("gpus") == want["gpus"], "`outputs.gpus` khác số bộ chấm tính lại"
    for key in ("busy_gpus", "peak_utilization"):
        value = given.get(key)
        assert isinstance(value, (int, float)) and not isinstance(value, bool) and abs(value - want[key]) <= REL * want[key], \
            f"`outputs.{key}` lệch quá 1% so với số bộ chấm tính lại"
    shares = given.get("shares")
    assert isinstance(shares, dict) and set(shares) == set(want["shares"]), "`outputs.shares` có đúng tên các tenant"
    for name, value in want["shares"].items():
        assert abs(shares[name] - value) <= 0.005, f"`outputs.shares.{name}` lệch quá 0,5 điểm phần trăm"


def missing_in_body(text: str) -> list[str]:
    flat = " ".join(fdesoft.normalize_document(text).split())
    want = reference(WORKLOAD["inputs"])
    top = max(want["shares"], key=want["shares"].get)
    gpu = WORKLOAD["inputs"]["gpu"]
    needs = {
        "số GPU (`outputs.gpus`)": rf"\b{want['gpus']} GPU\b",
        "phần trăm của tenant nặng nhất": rf"\b{round(100 * want['shares'][top])}%",
        "mức dùng lúc cao điểm (`outputs.peak_utilization`, %)": rf"\b{round(100 * want['peak_utilization'])}%",
        "trần sử dụng (`utilization_cap`, %)": rf"\b{round(100 * WORKLOAD['inputs']['utilization_cap'])}%",
        "thông lượng prefill": rf"\b{gpu['prefill_tokens_per_second']:,}\b".replace(",", "[.,]?"),
        "thông lượng decode": rf"\b{gpu['decode_tokens_per_second']:,}\b".replace(",", "[.,]?"),
    }
    return [name for name, pattern in needs.items() if not re.search(pattern, flat)]


def test_capacity_body_states_numbers():
    missing = missing_in_body(fdesoft.body(ex.path("capacity.md")))
    assert not missing, "Phần thân chưa nêu: " + "; ".join(missing)


def test_capacity_body_check_rejects_vague_control():
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm trên bản đối chứng, chỉ chạy với SOLUTION=1")
    assert len(missing_in_body(fdesoft.body(CONTROL))) == 6


def test_capacity_judge():
    text = fdesoft.body(ex.path("capacity.md"))
    if len(fdesoft.normalize_document(text)) < MIN_BODY:
        pytest.fail(f"Phần thân capacity.md dưới {MIN_BODY} ký tự: chưa viết")
    fdesoft.advise(text, fdesoft.Rubric.load(RUBRIC))


def test_capacity_judge_bad_control():
    if not use_solution():
        pytest.skip("Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
    fdesoft.advise(fdesoft.body(CONTROL), fdesoft.Rubric.load(RUBRIC), expect="fail")
