def slot_combos(slots: list[int], target: int) -> list[tuple[int, ...]]:
    if any(s <= 0 for s in slots):
        raise ValueError("thời lượng khung phải > 0")
    found = set()
    for mask in range(1 << len(slots)):
        chosen = [s for i, s in enumerate(slots) if mask >> i & 1]
        if sum(chosen) == target:
            found.add(tuple(sorted(chosen)))
    return sorted(found)
