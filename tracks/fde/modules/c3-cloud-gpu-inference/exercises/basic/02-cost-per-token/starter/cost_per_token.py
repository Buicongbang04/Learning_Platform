from collections.abc import Mapping


def usd_per_million_tokens(price_per_hour: float, tokens_per_s: float, utilization: float = 1.0) -> float:
    raise NotImplementedError


def onprem_usd_per_million_tokens(inputs: Mapping, tokens_per_s: float, *, usd_per_vnd: float, utilization: float,
                                  hours_per_year: float = 8760) -> float:
    raise NotImplementedError


def breakeven_million_tokens_per_month(price_per_hour: float, cloud_tokens_per_s: float, inputs: Mapping, *,
                                       usd_per_vnd: float) -> float:
    raise NotImplementedError
