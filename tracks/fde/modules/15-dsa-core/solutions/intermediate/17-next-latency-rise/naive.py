def next_rise(latencies: list[int]) -> list[int]:
    out = []
    for i, value in enumerate(latencies):
        wait = 0
        for j in range(i + 1, len(latencies)):
            if latencies[j] > value:
                wait = j - i
                break
        out.append(wait)
    return out
