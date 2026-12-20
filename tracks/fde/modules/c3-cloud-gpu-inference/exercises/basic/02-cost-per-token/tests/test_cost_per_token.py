from pathlib import Path
from types import MappingProxyType

import pytest
import yaml

from testkit import Exercise

ex = Exercise(__file__)
ROI = yaml.safe_load((Path(__file__).resolve().parent / "fixtures" / "roi-inputs.yaml").read_text(encoding="utf-8"))
USD_PER_VND = 1 / 25000


def mod():
    return ex.module("cost_per_token.py")


@pytest.mark.parametrize(("price", "tps", "util", "want"), [
    pytest.param(0.25, 40, 0.5, 3.4722, id="spot-nua-thoi-gian"),
    pytest.param(0.526, 40, 1.0, 3.6528, id="on-demand-day-tai"),
    pytest.param(1.0, 1000, 1.0, 0.2778, id="may-lon"),
])
def test_cloud_cost(price, tps, util, want):
    assert mod().usd_per_million_tokens(price, tps, util) == pytest.approx(want, abs=1e-4)


def test_cloud_default_full_utilization():
    assert mod().usd_per_million_tokens(0.36, 100) == pytest.approx(1.0)


def test_onprem_from_m13_inputs():
    got = mod().onprem_usd_per_million_tokens(ROI, ROI["tokens_per_s"], usd_per_vnd=USD_PER_VND, utilization=0.1)
    assert got == pytest.approx(29.686, abs=1e-3)
    busy = mod().onprem_usd_per_million_tokens(ROI, ROI["tokens_per_s"], usd_per_vnd=USD_PER_VND, utilization=0.5)
    assert busy == pytest.approx(got / 5)


def test_onprem_accepts_any_mapping():
    got = mod().onprem_usd_per_million_tokens(MappingProxyType(dict(ROI)), 47.0, usd_per_vnd=USD_PER_VND, utilization=0.1)
    assert got == pytest.approx(29.686, abs=1e-3)


def test_onprem_working_hours():
    got = mod().onprem_usd_per_million_tokens(ROI, 47.0, usd_per_vnd=USD_PER_VND, utilization=1.0, hours_per_year=2000)
    assert got == pytest.approx(4400 / (47 * 3600 * 2000) * 1e6)


def test_breakeven():
    got = mod().breakeven_million_tokens_per_month(0.25, 40, ROI, usd_per_vnd=USD_PER_VND)
    assert got == pytest.approx((4400 / 12) / (0.25 / (40 * 3600) * 1e6))


@pytest.mark.parametrize(("args", "kwargs"), [
    pytest.param((0, 40), {}, id="gia-0"),
    pytest.param((0.25, -1), {}, id="tps-am"),
    pytest.param((0.25, 40), {"utilization": 0}, id="util-0"),
    pytest.param((0.25, 40), {"utilization": 1.5}, id="util-qua-1"),
    pytest.param((0.25, float("nan")), {}, id="nan"),
    pytest.param((True, 40), {}, id="bool"),
])
def test_cloud_rejects_bad_input(args, kwargs):
    with pytest.raises(ValueError):
        mod().usd_per_million_tokens(*args, **kwargs)


def test_onprem_rejects_missing_key():
    with pytest.raises(ValueError, match="operations_per_year"):
        mod().onprem_usd_per_million_tokens({"hardware_cost": 1, "hardware_life_years": 5}, 47, usd_per_vnd=USD_PER_VND,
                                            utilization=0.5)
