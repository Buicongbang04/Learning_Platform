import argparse
import os
import sys
from collections.abc import Mapping

QUOTAS = {"spot": "L-3819A6DF", "on-demand": "L-DB2E81BA"}
VCPUS = {"g4dn.xlarge": 4, "g4dn.2xlarge": 8, "g5.xlarge": 4, "g6.xlarge": 4}


def needed_vcpus(instance_type: str, count: int = 1) -> int:
    if instance_type not in VCPUS:
        raise ValueError(f"không biết số vCPU của {instance_type}; có {sorted(VCPUS)}")
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError(f"count phải là số nguyên ≥ 1, nhận {count!r}")
    return VCPUS[instance_type] * count


def quota_problems(values: Mapping[str, float], instance_type: str, *, market: str = "spot", count: int = 1) -> list[str]:
    if market not in QUOTAS:
        raise ValueError(f"market phải là một trong {sorted(QUOTAS)}")
    need = needed_vcpus(instance_type, count)
    have = values.get(market)
    if have is None:
        return [f"chưa đọc được quota {market} ({QUOTAS[market]})"]
    if have < need:
        return [f"quota {market} cho G và VT là {have:g} vCPU, cần {need} cho {count} × {instance_type}: xin tăng quota "
                f"{QUOTAS[market]} trong Service Quotas (thường 1–3 ngày)"]
    return []


def read_quotas(client) -> dict[str, float]:
    values = {}
    for market, code in QUOTAS.items():
        try:
            quota = client.get_service_quota(ServiceCode="ec2", QuotaCode=code)
        except client.exceptions.NoSuchResourceException:
            quota = client.get_aws_default_service_quota(ServiceCode="ec2", QuotaCode=code)
        values[market] = float(quota["Quota"]["Value"])
    return values


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Đọc quota vCPU G/VT (chỉ đọc) và so với nhu cầu của lab C3.")
    parser.add_argument("--instance-type", default="g4dn.xlarge")
    parser.add_argument("--market", default="spot", choices=sorted(QUOTAS))
    parser.add_argument("--count", type=int, default=1)
    args = parser.parse_args(argv)
    profile = os.environ.get("FDE_AWS_VENDOR_PROFILE", "").strip()
    region = os.environ.get("FDE_AWS_REGION", "").strip()
    if not profile or not region or profile.lower() == "default":
        print("Cần FDE_AWS_VENDOR_PROFILE (khác default) và FDE_AWS_REGION", file=sys.stderr)
        return 2
    import boto3

    client = boto3.session.Session(profile_name=profile, region_name=region).client("service-quotas")
    values = read_quotas(client)
    problems = quota_problems(values, args.instance_type, market=args.market, count=args.count)
    print(f"{region}: spot {values['spot']:g} vCPU, on-demand {values['on-demand']:g} vCPU")
    print("\n".join(problems) if problems else "Đủ quota.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
