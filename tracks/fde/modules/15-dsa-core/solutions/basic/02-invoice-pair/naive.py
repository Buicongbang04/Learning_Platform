def find_pair(amounts: list[int], target: int) -> tuple[int, int] | None:
    for j in range(len(amounts)):
        for i in range(j):
            if amounts[i] + amounts[j] == target:
                return i, j
    return None
