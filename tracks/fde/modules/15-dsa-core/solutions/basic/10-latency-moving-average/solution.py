def moving_average(latencies: list[float], k: int) -> list[float]:
    if k <= 0:
        raise ValueError(f"k phải ≥ 1, đang là {k}")
    if k > len(latencies):
        return []
    total = sum(latencies[:k])
    out = [total / k]
    for i in range(k, len(latencies)):
        total += latencies[i] - latencies[i - k]
        out.append(total / k)
    return out
