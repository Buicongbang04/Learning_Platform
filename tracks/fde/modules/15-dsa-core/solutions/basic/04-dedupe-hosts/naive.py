def dedupe_hosts(names: list[str]) -> list[str]:
    keys = []
    out = []
    for name in names:
        name = name.strip()
        key = name.rstrip(".").lower()
        if name and key not in keys:
            keys.append(key)
            out.append(name)
    return out
