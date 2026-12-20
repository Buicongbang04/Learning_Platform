def dedupe_hosts(names: list[str]) -> list[str]:
    seen = set()
    out = []
    for name in names:
        name = name.strip()
        key = name.rstrip(".").lower()
        if name and key not in seen:
            seen.add(key)
            out.append(name)
    return out
