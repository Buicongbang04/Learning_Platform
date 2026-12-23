from linuxkit import Miss, expect_text

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


def setup_dong_so(room, rng):
    rows = []
    for n in range(1, 90):
        rows += [f"def buoc_{n}(x):", f"    # nhớ gõ return, đừng gõ retrun" if n % 9 == 0 else f"    y = x + {n}", "    return y" if n % 9 else "    return x", ""]
    line = 4 * rng.randint(30, 80) + 3
    rows[line - 1] = rows[line - 1].replace("return", "retrun")
    want = list(rows)
    want[line - 1] = want[line - 1].replace("retrun", "return")
    room.put({"chuong-trinh.py": _lines(rows)})
    return {"dong": line, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_dong_so(room, facts, shell):
    _edited(room, "chuong-trinh.py", facts["_truoc"], facts["_dung"])


def setup_tim_tu(room, rng):
    names = [f"{a}{b}" for a in ["an", "binh", "chi", "dung", "giang", "ha", "khoa", "minh"] for b in range(100, 150)]
    rng.shuffle(names)
    rows = [f"{name} 09{rng.randrange(10**8):08}" for name in names]
    line = rng.randint(150, 390)
    number = f"03{rng.randrange(10**8):08}"
    want = list(rows)
    want[line] = f"{names[line]} {number}"
    room.put({"danh-ba.txt": _lines(rows)})
    return {"ten": names[line], "so": number, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_tim_tu(room, facts, shell):
    _edited(room, "danh-ba.txt", facts["_truoc"], facts["_dung"])


def setup_cuoi_tep(room, rng):
    rows = [f"{8 + n // 60:02}:{n % 60:02} nhiệt độ {rng.randint(20, 35)}" for n in range(rng.randint(200, 300))]
    new = f"{rng.randint(20, 23)}:{rng.randint(10, 59)} tắt máy"
    room.put({"nhat-ky.txt": _lines(rows)})
    return {"dong_moi": new, "_truoc": _lines(rows), "_dung": _lines([*rows, new])}


def check_cuoi_tep(room, facts, shell):
    _edited(room, "nhat-ky.txt", facts["_truoc"], facts["_dung"])


def setup_toi_het(room, rng):
    keep = [f"Đoạn {n}: nội dung cần giữ" for n in range(1, rng.randint(40, 90))]
    junk = ["=== RÁC ===", *[f"nháp {rng.randint(1, 999)}" for _ in range(rng.randint(60, 200))]]
    room.put({"ban-nhap.txt": _lines(keep + junk)})
    return {"_truoc": _lines(keep + junk), "_dung": _lines(keep)}


def check_toi_het(room, facts, shell):
    _edited(room, "ban-nhap.txt", facts["_truoc"], facts["_dung"])


def setup_tron_ham(room, rng):
    def function(name, size):
        body = [line for n in range(size) for line in (f"  if (x > {rng.randint(1, 99)}) {{", f"    x -= {n};", "  }")]
        return [f"function {name}(x) {{", *body, "  return x;", "}"]

    names = ["tinhMoi", "tinhCuoi", "lamTron", "inRa"]
    rng.shuffle(names)
    groups = [function(name, rng.randint(1, 6)) for name in names]
    place = rng.randint(1, 3)
    before = [line for group in groups[:place] for line in (*group, "")]
    after = ["", *[line for group in groups[place:] for line in (*group, "")]]
    old = function("tinhCu", rng.randint(5, 12))
    room.put({"kho.js": _lines(before + old + after)})
    return {"_truoc": _lines(before + old + after), "_dung": _lines(before + after)}


def check_tron_ham(room, facts, shell):
    _edited(room, "kho.js", facts["_truoc"], facts["_dung"])


def setup_lan_ba(room, rng):
    word, new = rng.choice([("sớm", "muộn"), ("đỏ", "xanh"), ("cũ", "mới")])
    rows = [f"Câu số {n}, chưa có gì đặc biệt." for n in range(1, 120)]
    places = sorted(rng.sample(range(5, 118), 6))
    for place in places:
        rows[place] = f"Câu số {place + 1} có chữ {word} ở giữa."
    want = list(rows)
    want[places[2]] = want[places[2]].replace(word, new)
    room.put({"thu.txt": _lines(rows)})
    return {"chu": word, "moi": new, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_lan_ba(room, facts, shell):
    _edited(room, "thu.txt", facts["_truoc"], facts["_dung"])
