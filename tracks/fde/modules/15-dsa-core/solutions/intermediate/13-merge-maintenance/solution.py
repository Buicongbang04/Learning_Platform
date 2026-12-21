def merge_windows(windows: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out = []
    for start, end in sorted(windows):
        if start >= end:
            raise ValueError(f"cửa sổ sai: ({start}, {end})")
        if out and start <= out[-1][1]:
            if end > out[-1][1]:
                out[-1] = (out[-1][0], end)
        else:
            out.append((start, end))
    return out
