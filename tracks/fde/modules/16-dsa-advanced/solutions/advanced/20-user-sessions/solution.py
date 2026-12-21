import datetime
import json
import re

STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


def _parse(line: str):
    text = line.strip()
    if text.startswith("{"):
        try:
            data = json.loads(text)
        except ValueError:
            return None
        if not isinstance(data, dict):
            return None
        ts, user = data.get("ts"), data.get("user")
        if type(ts) is not int or not isinstance(user, str) or not user:
            return None
        return user, ts
    head, *pairs = text.split()
    if not STAMP.fullmatch(head):
        return None
    try:
        ts = int(datetime.datetime.fromisoformat(head).timestamp())
    except ValueError:
        return None
    user = dict(pair.split("=", 1) for pair in pairs if "=" in pair).get("user")
    return (user, ts) if user else None


def sessions(lines: list[str], gap: int) -> tuple[list[tuple[str, int, int, int]], int]:
    if gap < 0:
        raise ValueError(f"gap phải ≥ 0, đang là {gap}")
    events, bad = {}, 0
    for line in lines:
        if not line.strip():
            continue
        parsed = _parse(line)
        if parsed is None:
            bad += 1
            continue
        events.setdefault(parsed[0], []).append(parsed[1])
    out = []
    for user in sorted(events):
        times = sorted(events[user])
        start = prev = times[0]
        count = 0
        for t in times:
            if t - prev > gap:
                out.append((user, start, prev, count))
                start, count = t, 0
            prev, count = t, count + 1
        out.append((user, start, prev, count))
    return out, bad
