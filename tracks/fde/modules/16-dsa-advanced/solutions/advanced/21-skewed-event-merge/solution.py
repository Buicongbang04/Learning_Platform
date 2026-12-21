import heapq


def merge_events(sources: list[tuple[str, int, list[tuple[int, str]]]], window: int) -> list[tuple[int, str, str]]:
    if window < 0:
        raise ValueError(f"window phải ≥ 0, đang là {window}")
    streams = [[(ts + offset, s, i, event_id) for i, (ts, event_id) in enumerate(events)]
               for s, (_name, offset, events) in enumerate(sources)]
    last, out = {}, []
    for ts, s, _i, event_id in heapq.merge(*streams):
        seen = last.get(event_id)
        if seen is not None and ts - seen <= window:
            continue
        last[event_id] = ts
        out.append((ts, event_id, sources[s][0]))
    return out
