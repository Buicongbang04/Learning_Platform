import unicodedata


def group_names(names: list[str]) -> list[list[str]]:
    groups = []
    for name in names:
        chars = sorted(unicodedata.normalize("NFC", name))
        for group in groups:
            if sorted(unicodedata.normalize("NFC", group[0])) == chars:
                group.append(name)
                break
        else:
            groups.append([name])
    return groups
