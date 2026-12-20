MOD = 1_000_000_007


def count_splits(n: int, sizes: list[int]) -> int:
    count = 0
    stack = [n]
    while stack:
        left = stack.pop()
        if left == 0:
            count += 1
            continue
        stack.extend(left - s for s in sizes if s <= left)
    return count % MOD
