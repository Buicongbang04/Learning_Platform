from typing import Callable


def first_broken(n: int, is_broken: Callable[[int], bool]) -> int:
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if is_broken(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo if lo < n else -1
