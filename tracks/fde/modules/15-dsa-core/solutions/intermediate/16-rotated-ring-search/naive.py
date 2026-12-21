from typing import Sequence


def find_in_ring(ring: Sequence[int], target: int) -> int:
    for i in range(len(ring)):
        if ring[i] == target:
            return i
    return -1
