from linuxkit import Miss, expect_text

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


def setup_sua_gia_tri(room, rng):
    old, new = rng.sample(range(2, 60), 2)
    rows = ["ten = may-in-1", f"so_ban = {old}", "hai_mat = co", f"so_ban_toi_da = {old}"]
    room.put({"may-in.conf": _lines(rows)})
    return {"so": new, "_lui": len(str(old)), "_truoc": _lines(rows), "_dung": _lines(row if row != f"so_ban = {old}" else f"so_ban = {new}" for row in rows)}


def check_sua_gia_tri(room, facts, shell):
    _edited(room, "may-in.conf", facts["_truoc"], facts["_dung"])


def setup_tim_sua(room, rng):
    names = [f"dv-{n}" for n in rng.sample(range(100, 999), 45)]
    target = names[rng.randint(20, 40)]
    new = rng.randint(10, 99)

    def text(value):
        return _lines(row for name in names for row in (f"[{name}]", f"cong = {9000 + int(name[3:])}", f"han_cho = {value if name == target else 30}", "bat = co", ""))

    room.put({"dich-vu.conf": text(0)})
    return {"muc": target, "so": new, "_truoc": text(0), "_dung": text(new)}


def check_tim_sua(room, facts, shell):
    _edited(room, "dich-vu.conf", facts["_truoc"], facts["_dung"])


def setup_thay_het(room, rng):
    old, new = rng.choice([("Sao Mai", "Bình Minh"), ("Hoa Sen", "Hoa Cúc"), ("Sông Xanh", "Núi Biếc")])
    rows = [rng.choice([f"{old} mở cửa từ 2015.", f"Khách của {old} quay lại {old} nhiều lần.", "Chúng tôi bán sách cũ.", f"Gọi {old} khi cần."]) for _ in range(30)]
    rows[0], rows[-1] = f"Giới thiệu {old}", f"Cảm ơn bạn đã đọc về {old}."
    room.put({"gioi-thieu.txt": _lines(rows)})
    return {"cu": old, "moi": new, "_truoc": _lines(rows), "_dung": _lines(rows).replace(old, new)}


def check_thay_het(room, facts, shell):
    _edited(room, "gioi-thieu.txt", facts["_truoc"], facts["_dung"])


def setup_chuyen_khoi(room, rng):
    block = ["Phụ lục", f"  Bảng tra trang {rng.randint(200, 300)}", "  Lời cảm ơn"]
    rest = [row for n in range(1, rng.randint(5, 9)) for row in (f"Chương {n}", f"  Trang {n * 20 + rng.randint(1, 9)}")]
    room.put({"mucluc.txt": _lines(block + rest)})
    return {"_truoc": _lines(block + rest), "_dung": _lines(rest + block)}


def check_chuyen_khoi(room, facts, shell):
    _edited(room, "mucluc.txt", facts["_truoc"], facts["_dung"])


def setup_dong_so(room, rng):
    rows = [f"K{n},{rng.randint(1, 99)},{rng.choice(['Huế', 'Vinh', ''])}" for n in range(1000, 1240)]
    line = rng.randint(60, 230)
    rows[line - 1] = f"K{999 + line},{rng.randint(1, 99)},Vinh,"
    want = list(rows)
    want[line - 1] = want[line - 1][:-1]
    room.put({"ds.csv": _lines(rows)})
    return {"dong": line, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_dong_so(room, facts, shell):
    _edited(room, "ds.csv", facts["_truoc"], facts["_dung"])


def setup_luu_ten_khac(room, rng):
    name = f"quay-{rng.randint(2, 99)}"
    rows = ["ten = mau", "mo_cua = 8", "dong_cua = 21"]
    room.put({"mau.conf": _lines(rows)})
    return {"ten": name, "_mau": _lines(rows), "_dung": _lines([f"ten = {name}", *rows[1:]])}


def check_luu_ten_khac(room, facts, shell):
    if room.read("mau.conf") != facts["_mau"]:
        raise Miss("mau.conf đã bị thay đổi. Gõ redo để làm lại.")
    expect_text(room, f"{facts['ten']}.conf", facts["_dung"])
