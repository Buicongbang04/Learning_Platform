def moving_average(latencies: list[float], k: int) -> list[float]:
    if k <= 0:
        raise ValueError(f"k phải ≥ 1, đang là {k}")
    return [sum(latencies[i:i + k]) / k for i in range(len(latencies) - k + 1)]
