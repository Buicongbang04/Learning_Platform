def slot_combos(slots: list[int], target: int) -> list[tuple[int, ...]]:
    if any(s <= 0 for s in slots):
        raise ValueError("thời lượng khung phải > 0")
    if target < 0:
        return []
    ordered = sorted(slots)
    out = []
    picked = []

    def extend(start, left):
        if left == 0:
            out.append(tuple(picked))
            return
        for i in range(start, len(ordered)):
            value = ordered[i]
            if value > left:
                break
            if i > start and value == ordered[i - 1]:
                continue
            picked.append(value)
            extend(i + 1, left - value)
            picked.pop()

    extend(0, target)
    return out
