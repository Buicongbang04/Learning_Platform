from typing import Sequence


def merged_median(a: Sequence[int], b: Sequence[int]) -> float:
    total = len(a) + len(b)
    if total == 0:
        raise ValueError("cả hai dãy đều rỗng")
    i = j = 0
    previous = current = None
    for _ in range(total // 2 + 1):
        previous = current
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            current = a[i]
            i += 1
        else:
            current = b[j]
            j += 1
    return float(current) if total % 2 else (previous + current) / 2
