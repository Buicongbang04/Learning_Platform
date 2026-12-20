def top_talkers(lines: list[str], k: int) -> list[tuple[str, int]]:
    if k <= 0:
        return []
    ips = [line.split()[0] for line in lines if line.strip()]
    unique = list(dict.fromkeys(ips))
    counted = [(ip, ips.count(ip)) for ip in unique]
    return sorted(counted, key=lambda item: (-item[1], item[0]))[:k]


def first_unique_code(codes: list[str]) -> int:
    for i, code in enumerate(codes):
        if codes.count(code) == 1:
            return i
    return -1


def has_close_pair(timestamps: list[int], gap: int) -> bool:
    if gap < 0:
        raise ValueError(f"gap phải ≥ 0, đang là {gap}")
    for i in range(len(timestamps)):
        for j in range(i + 1, len(timestamps)):
            if abs(timestamps[i] - timestamps[j]) <= gap:
                return True
    return False
