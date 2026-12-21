import unicodedata


def group_names(names: list[str]) -> list[list[str]]:
    groups = {}
    for name in names:
        key = "".join(sorted(unicodedata.normalize("NFC", name)))
        groups.setdefault(key, []).append(name)
    return list(groups.values())
