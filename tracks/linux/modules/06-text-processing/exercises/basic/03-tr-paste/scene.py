from linuxkit import Miss, expect_text

NAMES = ["Lan Anh", "Bình", "Đức", "Hoà", "Khánh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo"]
WORDS = ["mua", "nang", "gio", "song", "nui", "pho", "cho", "thuyen", "cau", "vuon", "sach", "den"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_windows(room, rng):
    text = _lines(f"{name} {rng.randint(1, 99)}" for name in rng.sample(NAMES, 9))
    room.put({"ds.txt": text.replace("\n", "\r\n")})
    return {"_dung": text}


def check_windows(room, facts, shell):
    if "\r" in room.read("ds.txt"):
        raise Miss("ds.txt vẫn còn ký tự \\r.")
    expect_text(room, "ds.txt", facts["_dung"])


def setup_chu_hoa(room, rng):
    codes = ["".join(rng.choice("abcdefghkABCDEFGHK23456789-") for _ in range(10)) for _ in range(20)]
    room.put({"ma.txt": _lines(codes)})
    return {"_dung": _lines(code.upper() for code in codes)}


def check_chu_hoa(room, facts, shell):
    expect_text(room, "hoa.txt", facts["_dung"])


def setup_canh_cot(room, rng):
    rows = [(f"SP{n}", rng.choice(WORDS), str(rng.randint(1, 9999))) for n in rng.sample(range(1, 9999), 18)]
    room.put({"bang.txt": _lines(f"{a:<{rng.randint(8, 12)}}{b:<{rng.randint(8, 14)}}{c}" for a, b, c in rows)})
    return {"_dung": _lines(",".join(row) for row in rows)}


def check_canh_cot(room, facts, shell):
    expect_text(room, "bang.csv", facts["_dung"])


def setup_ghep_cot(room, rng):
    names = rng.sample(NAMES, 9)
    prices = [rng.randint(10, 500) * 1000 for _ in names]
    room.put({"ten.txt": _lines(names), "gia.txt": _lines(prices)})
    return {"_dung": _lines(f"{name},{price}" for name, price in zip(names, prices))}


def check_ghep_cot(room, facts, shell):
    expect_text(room, "bang-gia.csv", facts["_dung"])


def setup_mot_dong(room, rng):
    mails = [f"{word}{rng.randint(1, 99)}@vidu.vn" for word in rng.sample(WORDS, 8)]
    room.put({"email.txt": _lines(mails)})
    return {"_dung": ",".join(mails) + "\n"}


def check_mot_dong(room, facts, shell):
    expect_text(room, "gui.txt", facts["_dung"])


def setup_bo_tab(room, rng):
    rows = ["def tinh(ds):", "\ttong = 0", "\tfor x in ds:", f"\t\tif x > {rng.randint(2, 90)}:", "\t\t\ttong += x", "\treturn tong", "", "print(tinh([1, 2]))"]
    room.put({"chinh.py": _lines(rows)})
    return {"_dung": _lines(row.replace("\t", "    ") for row in rows)}


def check_bo_tab(room, facts, shell):
    if "\t" in room.read("sach.py"):
        raise Miss("sach.py vẫn còn Tab.")
    expect_text(room, "sach.py", facts["_dung"])


def setup_tu_nhieu_nhat(room, rng):
    top, *others = rng.sample(WORDS, 9)
    words = [top] * 5 + [top.capitalize()] * 7 + [others[0]] * 10 + [word for word in others[1:] for _ in range(rng.randint(3, 8))]
    rng.shuffle(words)
    text = "".join(word + rng.choice([", ", ". ", "; "] if word.lower() == top else [" ", " ", " ", "\n"]) for word in words)
    room.put({"bai.txt": text.rstrip() + ".\n"})
    return {"_dung": top}


def check_tu_nhieu_nhat(room, facts, shell):
    got = room.read("tu.txt").split()
    if got and got[0].isdigit():
        got = got[1:]
    if got != [facts["_dung"]]:
        raise Miss(f"tu.txt đang ghi {' '.join(got)[:80]!r}, chưa đúng.")
