from typing import Callable


def first_broken(n: int, is_broken: Callable[[int], bool]) -> int:
    for i in range(n):
        if is_broken(i):
            return i
    return -1
