from typing import Sequence


def find_in_ring(ring: Sequence[int], target: int) -> int:
    n = len(ring)
    if n == 0:
        return -1
    last = ring[n - 1]
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if ring[mid] > last:
            lo = mid + 1
        else:
            hi = mid
    lo, hi = (lo, n - 1) if target <= last else (0, lo - 1)
    while lo <= hi:
        mid = (lo + hi) // 2
        value = ring[mid]
        if value == target:
            return mid
        if value < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
