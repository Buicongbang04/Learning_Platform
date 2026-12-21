import random
from types import MappingProxyType

import pytest

from testkit import Exercise

ex = Exercise(__file__)
OUTPUTS = ("write_qps", "read_qps", "peak_qps", "storage_bytes", "peak_egress_bps")
BASE = {"daily_users": 1_000_000, "writes_per_user": 10, "reads_per_user": 50, "peak_factor": 3,
        "bytes_per_write": 1000, "bytes_per_read": 4000, "retention_days": 365, "replication": 3}


def mod():
    return ex.module("estimate.py")


def reference(data):
    writes = data["daily_users"] * data["writes_per_user"]
    write_qps, read_qps = writes / 86_400, data["daily_users"] * data["reads_per_user"] / 86_400
    return {"write_qps": write_qps, "read_qps": read_qps, "peak_qps": (write_qps + read_qps) * data["peak_factor"],
            "storage_bytes": writes * data["bytes_per_write"] * data["retention_days"] * data["replication"],
            "peak_egress_bps": read_qps * data["peak_factor"] * data["bytes_per_read"] * 8}


def same(got, want):
    return set(got) == set(OUTPUTS) and all(got[k] == pytest.approx(want[k], rel=1e-9, abs=1e-9) for k in OUTPUTS)


def test_worked_example():
    got = mod().estimate(dict(BASE))
    assert got["write_qps"] == pytest.approx(115.7407407, rel=1e-6)
    assert got["read_qps"] == pytest.approx(578.7037037, rel=1e-6)
    assert got["peak_qps"] == pytest.approx(2083.3333333, rel=1e-6)
    assert got["storage_bytes"] == pytest.approx(1.095e13, rel=1e-9)
    assert got["peak_egress_bps"] == pytest.approx(5.5555556e7, rel=1e-6)


@pytest.mark.parametrize("change", [
    pytest.param({"daily_users": 0}, id="khong-user"),
    pytest.param({"writes_per_user": 0}, id="chi-doc"),
    pytest.param({"reads_per_user": 0}, id="chi-ghi"),
    pytest.param({"peak_factor": 1}, id="khong-co-dinh"),
    pytest.param({"retention_days": 1, "replication": 1}, id="mot-ngay-mot-ban"),
    pytest.param({"daily_users": 5.5e7, "bytes_per_read": 0.5}, id="so-thuc-lon"),
])
def test_formula(change):
    data = dict(BASE, **change)
    assert same(mod().estimate(dict(data)), reference(data))


@pytest.mark.parametrize("seed", range(20))
def test_scaling_properties(seed):
    rng = random.Random(1700 + seed)
    data = {"daily_users": rng.randint(1, 10**8), "writes_per_user": rng.uniform(0, 50), "reads_per_user": rng.uniform(0, 500),
            "peak_factor": rng.uniform(1, 10), "bytes_per_write": rng.randint(1, 10**5), "bytes_per_read": rng.randint(1, 10**6),
            "retention_days": rng.randint(1, 3650), "replication": rng.randint(1, 5)}
    got = mod().estimate(dict(data))
    assert same(got, reference(data))
    double = mod().estimate(dict(data, daily_users=2 * data["daily_users"]))
    assert all(double[k] == pytest.approx(2 * got[k], rel=1e-9, abs=1e-9) for k in OUTPUTS), "gấp đôi user thì mọi con số gấp đôi"


BAD = [
    pytest.param("not a dict", None, id="khong-phai-mapping"),
    pytest.param({k: v for k, v in BASE.items() if k != "replication"}, "replication", id="thieu-khoa"),
    pytest.param(dict(BASE, users=1), "users", id="khoa-la"),
    pytest.param(dict(BASE, daily_users=-1), "daily_users", id="so-am"),
    pytest.param(dict(BASE, bytes_per_read="4KB"), "bytes_per_read", id="chuoi"),
    pytest.param(dict(BASE, writes_per_user=True), "writes_per_user", id="bool"),
    pytest.param(dict(BASE, reads_per_user=float("nan")), "reads_per_user", id="nan"),
    pytest.param(dict(BASE, peak_factor=0.5), "peak_factor", id="peak-duoi-1"),
    pytest.param(dict(BASE, retention_days=30.0), "retention_days", id="ngay-khong-nguyen"),
    pytest.param(dict(BASE, replication=0), "replication", id="replication-0"),
]


@pytest.mark.parametrize(("data", "key"), BAD)
def test_invalid_input(data, key):
    module = mod()
    with pytest.raises(module.InputError) as excinfo:
        module.estimate(data)
    assert isinstance(excinfo.value, ValueError)
    if key:
        assert key in str(excinfo.value), f"thông báo lỗi phải nêu khoá {key}"


def test_accepts_any_mapping():
    assert same(mod().estimate(MappingProxyType(dict(BASE))), reference(BASE))


def test_does_not_mutate_inputs():
    data = dict(BASE)
    mod().estimate(data)
    assert data == BASE
