def next_rise(latencies: list[int]) -> list[int]:
    out = [0] * len(latencies)
    waiting = []
    for i, value in enumerate(latencies):
        while waiting and latencies[waiting[-1]] < value:
            j = waiting.pop()
            out[j] = i - j
        waiting.append(i)
    return out
