MOD = 1_000_000_007


def count_splits(n: int, sizes: list[int]) -> int:
    ways = [1] + [0] * n
    for total in range(1, n + 1):
        ways[total] = sum(ways[total - s] for s in sizes if s <= total) % MOD
    return ways[n]
