def merge_windows(windows: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged = []
    for start, end in windows:
        if start >= end:
            raise ValueError(f"cửa sổ sai: ({start}, {end})")
        changed = True
        while changed:
            changed = False
            for k, (s, e) in enumerate(merged):
                if s <= end and start <= e:
                    start, end = min(s, start), max(e, end)
                    del merged[k]
                    changed = True
                    break
        merged.append((start, end))
    return sorted(merged)
