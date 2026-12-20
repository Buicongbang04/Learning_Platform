import sys
from collections.abc import Mapping

QUOTAS = {"spot": "L-3819A6DF", "on-demand": "L-DB2E81BA"}
VCPUS = {"g4dn.xlarge": 4, "g4dn.2xlarge": 8, "g5.xlarge": 4, "g6.xlarge": 4}


def needed_vcpus(instance_type: str, count: int = 1) -> int:
    raise NotImplementedError


def quota_problems(values: Mapping[str, float], instance_type: str, *, market: str = "spot", count: int = 1) -> list[str]:
    raise NotImplementedError


def read_quotas(client) -> dict[str, float]:
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
