from linuxkit import Miss, expect_text

PEOPLE = ["Lan Anh", "Quốc Bình", "Minh Đức", "Thu Hằng", "Khánh Linh"]

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


def setup_cuoi_dong(room, rng):
    rows = ["PHIẾU GIAO HÀNG", f"Mã: GH{rng.randint(1000, 9999)}", f"Người gửi: {rng.choice(PEOPLE)}", "Người nhận:", f"Số kiện: {rng.randint(1, 9)}", "Ghi chú: gọi trước"]
    name = rng.choice(PEOPLE)
    room.put({"phieu.txt": _lines(rows)})
    return {"ten": name, "_truoc": _lines(rows), "_dung": _lines(row if row != "Người nhận:" else f"Người nhận: {name}" for row in rows)}


def check_cuoi_dong(room, facts, shell):
    _edited(room, "phieu.txt", facts["_truoc"], facts["_dung"])


def setup_them_dong(room, rng):
    items = rng.sample(["gạo", "trứng", "sữa", "rau muống", "cà chua", "nước mắm", "đậu phụ", "bánh mì"], 7)
    new, rows = items[0], items[1:]
    place = rng.randint(1, 4)
    room.put({"cho.txt": _lines(rows)})
    return {"mon": new, "sau": rows[place], "_truoc": _lines(rows), "_dung": _lines(rows[: place + 1] + [new] + rows[place + 1 :])}


def check_them_dong(room, facts, shell):
    _edited(room, "cho.txt", facts["_truoc"], facts["_dung"])


def setup_xoa_dong(room, rng):
    todo = [f"việc {n}: {rng.choice(['gọi khách', 'gửi thư', 'dọn kho', 'in tem'])}" for n in range(1, 12)]
    start = rng.randint(1, 5)
    count = rng.randint(3, 5)
    rows = [f"{row} (xong)" if start <= n < start + count else row for n, row in enumerate(todo)]
    room.put({"viec.txt": _lines(rows)})
    return {"_so": count, "_dong": start, "_truoc": _lines(rows), "_dung": _lines(row for row in rows if "(xong)" not in row)}


def check_xoa_dong(room, facts, shell):
    _edited(room, "viec.txt", facts["_truoc"], facts["_dung"])


def setup_tep_moi(room, rng):
    first = f"Chào {rng.choice(PEOPLE)},"
    second = f"Mai {rng.randint(7, 11)} giờ mình họp nhé."
    return {"d1": first, "d2": second, "_dung": f"{first}\n{second}\n"}


def check_tep_moi(room, facts, shell):
    expect_text(room, "loi-nhan.txt", facts["_dung"])


def setup_doi_cho(room, rng):
    steps = [f"Bước {n}: {text}" for n, text in enumerate(["tắt máy", "tháo nắp", "lau bụi", "thay pin", "lắp nắp", "bật máy"], 1)]
    place = rng.randint(1, 3)
    rows = list(steps)
    rows[place], rows[place + 1] = rows[place + 1], rows[place]
    room.put({"buoc.txt": _lines(rows)})
    return {"b1": steps[place], "b2": steps[place + 1], "_dong": place + 1, "_truoc": _lines(rows), "_dung": _lines(steps)}


def check_doi_cho(room, facts, shell):
    _edited(room, "buoc.txt", facts["_truoc"], facts["_dung"])


def setup_nhan_dong(room, rng):
    head = [f"ten = may-{rng.randint(1, 99)}", *["# ghi chú"] * rng.randint(1, 3)]
    tail = ["am_luong = 5"]
    room.put({"kenh.conf": _lines([*head, "kenh 1 = bat", *tail])})
    return {"_truoc": _lines([*head, "kenh 1 = bat", *tail]), "_dung": _lines([*head, *[f"kenh {n} = bat" for n in range(1, 5)], *tail])}


def check_nhan_dong(room, facts, shell):
    _edited(room, "kenh.conf", facts["_truoc"], facts["_dung"])
