import datetime
import json


def _parse(line: str):
    text = line.strip()
    try:
        if text.startswith("{"):
            data = json.loads(text)
            if isinstance(data, dict) and type(data.get("ts")) is int and isinstance(data.get("user"), str) and data["user"]:
                return data["user"], data["ts"]
            return None
        head, *pairs = text.split()
        stamp = datetime.datetime.strptime(head, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.UTC)
    except ValueError:
        return None
    user = dict(pair.split("=", 1) for pair in pairs if "=" in pair).get("user")
    return (user, int(stamp.timestamp())) if user else None


def sessions(lines: list[str], gap: int) -> tuple[list[tuple[str, int, int, int]], int]:
    if gap < 0:
        raise ValueError(f"gap phải ≥ 0, đang là {gap}")
    events, bad = [], 0
    for line in lines:
        if not line.strip():
            continue
        parsed = _parse(line)
        if parsed is None:
            bad += 1
        else:
            events.append((parsed[1], parsed[0]))
    found = []
    for ts, user in sorted(events):
        mine = None
        for session in found:
            if session[0] == user:
                mine = session
        if mine is not None and ts - mine[2] <= gap:
            mine[2], mine[3] = ts, mine[3] + 1
        else:
            found.append([user, ts, ts, 1])
    return sorted(tuple(s) for s in found), bad
