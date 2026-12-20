import argparse
import datetime as dt
import json
import math
import re
import sys
from collections import Counter, defaultdict

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")
FIELD = re.compile(r' +([a-z_]+)=(?:"([^"]*)"|([^\s"]+))')


def parse(line: str) -> dict | None:
    stamp, _, rest = line.partition(" ")
    try:
        dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    rest = " " + rest if rest else ""
    fields, pos = {}, 0
    while pos < len(rest.rstrip(" ")):
        match = FIELD.match(rest, pos)
        if not match or match.group(1) in fields:
            return None
        fields[match.group(1)] = match.group(2) if match.group(2) is not None else match.group(3)
        pos = match.end()
    if fields.get("level") not in LEVELS or not fields.get("service"):
        return None
    latency = fields.get("latency_ms")
    if latency is not None and not (latency.isascii() and latency.isdigit()):
        return None
    return {"level": fields["level"], "service": fields["service"], "msg": fields.get("msg", ""),
            "latency": int(latency) if latency is not None else None}


def p95(values: list[int]) -> int | None:
    if not values:
        return None
    return sorted(values)[math.ceil(0.95 * len(values)) - 1]


def summarize(raw: bytes, top: int) -> dict:
    lines = malformed = 0
    levels = Counter({level: 0 for level in LEVELS})
    counts, errors, latencies, messages = Counter(), Counter(), defaultdict(list), Counter()
    for chunk in raw.split(b"\n"):
        chunk = chunk.removesuffix(b"\r")
        try:
            line = chunk.decode("utf-8")
        except UnicodeDecodeError:
            lines, malformed = lines + 1, malformed + 1
            continue
        if not line.strip():
            continue
        lines += 1
        record = parse(line)
        if record is None:
            malformed += 1
            continue
        levels[record["level"]] += 1
        counts[record["service"]] += 1
        if record["latency"] is not None:
            latencies[record["service"]].append(record["latency"])
        if record["level"] == "ERROR":
            errors[record["service"]] += 1
            messages[record["msg"]] += 1
    ranked = sorted(messages.items(), key=lambda item: (-item[1], item[0]))[:top]
    return {
        "lines": lines,
        "malformed": malformed,
        "by_level": dict(levels),
        "services": {name: {"count": counts[name], "errors": errors[name], "p95_latency_ms": p95(latencies[name])}
                     for name in counts},
        "top_errors": [{"msg": msg, "count": count} for msg, count in ranked],
    }


def positive(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"cần số nguyên ≥ 1, nhận {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"cần số nguyên ≥ 1, nhận {value}")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tóm tắt log key=value của gateway.")
    parser.add_argument("logfile")
    parser.add_argument("--top", type=positive, default=3)
    args = parser.parse_args(argv)
    try:
        with open(args.logfile, "rb") as handle:
            raw = handle.read()
    except OSError as error:
        print(f"không đọc được {args.logfile}: {error.strerror}", file=sys.stderr)
        return 1
    print(json.dumps(summarize(raw, args.top), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
