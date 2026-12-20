from typing import Sequence


def _kth(a: Sequence[int], b: Sequence[int], k: int) -> int:
    i = j = 0
    m, n = len(a), len(b)
    while True:
        if i == m:
            return b[j + k - 1]
        if j == n:
            return a[i + k - 1]
        if k == 1:
            x, y = a[i], b[j]
            return x if x <= y else y
        step = k // 2
        ia = min(i + step, m) - 1
        jb = min(j + step, n) - 1
        if a[ia] <= b[jb]:
            k -= ia - i + 1
            i = ia + 1
        else:
            k -= jb - j + 1
            j = jb + 1


def merged_median(a: Sequence[int], b: Sequence[int]) -> float:
    total = len(a) + len(b)
    if total == 0:
        raise ValueError("cả hai dãy đều rỗng")
    if total % 2:
        return float(_kth(a, b, total // 2 + 1))
    return (_kth(a, b, total // 2) + _kth(a, b, total // 2 + 1)) / 2
