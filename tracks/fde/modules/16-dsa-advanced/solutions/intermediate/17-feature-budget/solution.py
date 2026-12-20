def pick_features(features: list[tuple[str, int, int]], budget: int) -> tuple[int, list[str]]:
    if budget < 0:
        raise ValueError(f"ngân sách âm: {budget}")
    if len({name for name, _d, _v in features}) != len(features):
        raise ValueError("tên tính năng bị trùng")
    rows = [[0] * (budget + 1)]
    for name, days, value in features:
        if days <= 0:
            raise ValueError(f"{name}: ngày công phải > 0")
        prev = rows[-1]
        row = prev[:days] + [max(prev[b], prev[b - days] + value) for b in range(days, budget + 1)]
        rows.append(row)
    chosen, b = [], budget
    for i in range(len(features), 0, -1):
        if rows[i][b] != rows[i - 1][b]:
            name, days, _value = features[i - 1]
            chosen.append(name)
            b -= days
    return rows[-1][budget], chosen[::-1]
