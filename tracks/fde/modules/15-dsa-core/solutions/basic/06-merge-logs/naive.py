def merge_logs(a: list[tuple[str, str]], b: list[tuple[str, str]]) -> list[tuple[str, str]]:
    out = list(a)
    for line in b:
        pos = 0
        while pos < len(out) and out[pos][0] <= line[0]:
            pos += 1
        out.insert(pos, line)
    return out
