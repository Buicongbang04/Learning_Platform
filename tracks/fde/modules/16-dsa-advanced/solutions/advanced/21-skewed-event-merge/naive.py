def merge_events(sources: list[tuple[str, int, list[tuple[int, str]]]], window: int) -> list[tuple[int, str, str]]:
    if window < 0:
        raise ValueError(f"window phải ≥ 0, đang là {window}")
    merged = sorted((ts + offset, s, i, event_id, name)
                    for s, (name, offset, events) in enumerate(sources) for i, (ts, event_id) in enumerate(events))
    out = []
    for ts, _s, _i, event_id, name in merged:
        duplicate = False
        for kept_ts, kept_id, _kept_name in reversed(out):
            if ts - kept_ts > window:
                break
            if kept_id == event_id:
                duplicate = True
                break
        if not duplicate:
            out.append((ts, event_id, name))
    return out
