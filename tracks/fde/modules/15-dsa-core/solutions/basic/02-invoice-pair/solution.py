def find_pair(amounts: list[int], target: int) -> tuple[int, int] | None:
    first = {}
    for j, amount in enumerate(amounts):
        i = first.get(target - amount)
        if i is not None:
            return i, j
        first.setdefault(amount, j)
    return None
