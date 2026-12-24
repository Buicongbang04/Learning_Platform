from linuxkit import Miss, expect_text

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


NAMES = ["web", "kho", "thu", "bao-mat", "luu-tru", "tim-kiem", "anh", "thong-ke"]


def _config(rng, names, host="10.0.0.5"):
    """{tên mục: các dòng của mục, kể cả dòng [tên]}"""
    sections = {}
    for name in names:
        rows = [f"[{name}]", f"may = {host}", f"cong = {rng.randint(1000, 9999)}"]
        rows += [f"khoa_{n} = {rng.randint(1, 99)}" for n in range(rng.randint(12, 22))]
        rows += [f"du_phong = {host}:{rng.randint(1000, 9999)}"]
        sections[name] = rows
    return sections


def _text(sections, order=None):
    return _lines(row for name in order or sections for row in sections[name])


def setup_chuyen_muc(room, rng):
    names = rng.sample(NAMES, 8)
    sections = _config(rng, names)
    source, target = rng.randint(4, 6), rng.randint(1, 3)
    order = [name for name in names if name != names[source]]
    order.insert(target, names[source])
    room.put({"may-chu.conf": _text(sections)})
    return {"muc": names[source], "truoc": names[target], "_truoc": _text(sections), "_dung": _text(sections, order)}


def check_chuyen_muc(room, facts, shell):
    _edited(room, "may-chu.conf", facts["_truoc"], facts["_dung"])


def setup_doi_dia_chi(room, rng):
    names = rng.sample([name for name in NAMES if name != "luu-tru"], 7)
    names.insert(rng.randint(2, 5), "luu-tru")
    old, new = "10.0.0.5", f"10.0.{rng.randint(1, 9)}.{rng.randint(10, 99)}"
    sections = _config(rng, names, old)
    sections[names[0]].append("dai_dien = 10.0.045")
    want = {name: rows if name == "luu-tru" else [row.replace(old, new) for row in rows] for name, rows in sections.items()}
    room.put({"may-chu.conf": _text(sections)})
    return {"cu": old, "moi": new, "_truoc": _text(sections), "_dung": _text(want)}


def check_doi_dia_chi(room, facts, shell):
    _edited(room, "may-chu.conf", facts["_truoc"], facts["_dung"])


def setup_don_chu_thich(room, rng):
    sections = _config(rng, rng.sample(NAMES, 8))
    keep, rows = [], []
    for row in _text(sections).splitlines():
        for extra in rng.sample(["", "# TODO: xem lại", "   # TODO sửa sau", "# giữ nguyên dòng dưới", "nhan = TODO # chưa đặt", "  ", ""], rng.choice([0, 0, 1, 2])):
            rows.append(extra)
            if extra.strip() and not ("TODO" in extra and extra.strip().startswith("#")):
                keep.append(extra)
        rows.append(row)
        keep.append(row)
    rows = ["# TODO: đầu tệp", "", *rows]
    room.put({"may-chu.conf": _lines(rows)})
    return {"_truoc": _lines(rows), "_dung": _lines(keep)}


def check_don_chu_thich(room, facts, shell):
    _edited(room, "may-chu.conf", facts["_truoc"], facts["_dung"])


def setup_canh_dau_bang(room, rng):
    sections = _config(rng, rng.sample(NAMES, 7))
    rows, want = ["# viết theo dạng khoá=giá trị"], ["# viết theo dạng khoá=giá trị"]
    for row in _text(sections).splitlines():
        want.append(row)
        rows.append(row.replace(" = ", rng.choice(["=", " =", "= ", "   =   ", " = "])) if " = " in row else row)
        if rng.random() < 0.1:
            query = f"a=1&b={rng.randint(1, 9)}"
            want.append(f"truy_van = {query}")
            rows.append(f"truy_van{rng.choice(['=', '  = '])}{query}")
    want.append("cuoi = x=y")
    rows.append("cuoi=x=y")
    room.put({"may-chu.conf": _lines(rows)})
    return {"_truoc": _lines(rows), "_dung": _lines(want)}


def check_canh_dau_bang(room, facts, shell):
    _edited(room, "may-chu.conf", facts["_truoc"], facts["_dung"])


def setup_chen_tep(room, rng):
    names = rng.sample(NAMES, 8)
    sections = _config(rng, names)
    target = names[rng.randint(2, 6)]
    limits = [f"gioi_han_{n} = {rng.randint(1, 999)}" for n in range(rng.randint(5, 9))]
    room.put({"may-chu.conf": _text(sections), "gioi-han.txt": _lines(limits)})
    want = {name: [rows[0], *limits, *rows[1:]] if name == target else rows for name, rows in sections.items()}
    return {"muc": target, "_them": _lines(limits), "_truoc": _text(sections), "_dung": _text(want)}


def check_chen_tep(room, facts, shell):
    if room.read("gioi-han.txt") != facts["_them"]:
        raise Miss("gioi-han.txt đã bị thay đổi. Gõ redo để làm lại.")
    _edited(room, "may-chu.conf", facts["_truoc"], facts["_dung"])
