def pick_features(features: list[tuple[str, int, int]], budget: int) -> tuple[int, list[str]]:
    if budget < 0:
        raise ValueError(f"ngân sách âm: {budget}")
    if len({name for name, _d, _v in features}) != len(features):
        raise ValueError("tên tính năng bị trùng")
    if any(days <= 0 for _n, days, _v in features):
        raise ValueError("ngày công phải > 0")
    best, best_mask = 0, 0
    for mask in range(1 << len(features)):
        days = value = 0
        for i, (_name, d, v) in enumerate(features):
            if mask >> i & 1:
                days += d
                value += v
        if days <= budget and value > best:
            best, best_mask = value, mask
    return best, [name for i, (name, _d, _v) in enumerate(features) if best_mask >> i & 1]
