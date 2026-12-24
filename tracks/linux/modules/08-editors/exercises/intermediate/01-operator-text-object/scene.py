from linuxkit import Miss, expect_text

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


def setup_trong_nhay(room, rng):
    new = rng.choice(["Hiệu sách Bình Minh", "Tiệm sách cũ số 9", "Góc đọc cuối tuần"])
    rows = ["const mau = \"đỏ\";", f"const tieuDe = \"Trang web chưa đặt tên, tạm dùng {rng.randint(1, 99)}\"; // hiện ở đầu trang", "const chan = \"Cảm ơn\";"]
    want = [rows[0], f"const tieuDe = \"{new}\"; // hiện ở đầu trang", rows[2]]
    room.put({"app.js": _lines(rows)})
    return {"moi": new, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_trong_nhay(room, facts, shell):
    _edited(room, "app.js", facts["_truoc"], facts["_dung"])


def setup_trong_ngoac(room, rng):
    number = rng.randint(10, 99)
    many = ", ".join(f"{word}={rng.randint(1, 999)}" for word in ["rong", "cao", "sau", "nang", "mau", "gia", "ton", "kho", "ke"])
    rows = [f"a = khoi_dong({rng.randint(1, 9)})", f"kq = ham_{number}({many}) + 1", "print(kq)"]
    room.put({"goi.py": _lines(rows)})
    return {"so": number, "_truoc": _lines(rows), "_dung": _lines([rows[0], f"kq = ham_{number}() + 1", rows[2]])}


def check_trong_ngoac(room, facts, shell):
    _edited(room, "goi.py", facts["_truoc"], facts["_dung"])


def setup_tu_thua(room, rng):
    word = rng.choice(["nhanh", "sách", "khách", "trong"])
    line = {"nhanh": "Giao hàng nhanh trong ngày.", "sách": "Kho có nhiều sách cũ và mới.", "khách": "Nhân viên gọi khách trước khi giao.", "trong": "Để thư trong hộp bên cửa."}
    rows = [text for key, text in line.items()]
    rng.shuffle(rows)
    broken = [row.replace(word, f"{word} {word}", 1) if row == line[word] else row for row in rows]
    room.put({"bai.txt": _lines(broken)})
    return {"tu": word, "_truoc": _lines(broken), "_dung": _lines(rows)}


def check_tu_thua(room, facts, shell):
    _edited(room, "bai.txt", facts["_truoc"], facts["_dung"])


def setup_xoa_doan(room, rng):
    good = [[f"Đoạn {n}: tin cần đọc.", *[f"Chi tiết {rng.randint(1, 99)}." for _ in range(rng.randint(1, 4))]] for n in range(1, 6)]
    junk = ["Quảng cáo: mua một tặng một.", *[f"Ưu đãi {rng.randint(10, 90)}%." for _ in range(rng.randint(3, 8))]]
    place = rng.randint(1, 3)

    def text(parts):
        return "\n".join(_lines(part) for part in parts)

    room.put({"thu.txt": text([*good[:place], junk, *good[place:]])})
    return {"_truoc": text([*good[:place], junk, *good[place:]]), "_dung": text(good)}


def check_xoa_doan(room, facts, shell):
    _edited(room, "thu.txt", facts["_truoc"], facts["_dung"])


def setup_the_html(room, rng):
    new = rng.choice(["Sách cũ giá mới", "Mở cửa trở lại", "Tuần lễ đổi sách"])
    rows = ["<body>", f'  <h1 class="to" id="t{rng.randint(1, 99)}">Tiêu đề mẫu, nhớ thay trước khi đăng</h1>', "  <h2>Tin mới</h2>", "</body>"]
    want = [rows[0], rows[1].split(">")[0] + f">{new}</h1>", *rows[2:]]
    room.put({"trang.html": _lines(rows)})
    return {"moi": new, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_the_html(room, facts, shell):
    _edited(room, "trang.html", facts["_truoc"], facts["_dung"])


def setup_lap_lai(room, rng):
    count = rng.randint(6, 9)
    rows = ["// khai báo", *[f"let bien{n} = {rng.randint(1, 99)}" for n in range(1, count + 1)], "// hết khai báo", "chay();"]
    room.put({"khai-bao.js": _lines(rows)})
    return {"so": count, "_lap": "j." * (count - 1), "_tim": "n." * (count - 1), "_truoc": _lines(rows), "_dung": _lines(f"{row};" if row.startswith("let ") else row for row in rows)}


def check_lap_lai(room, facts, shell):
    _edited(room, "khai-bao.js", facts["_truoc"], facts["_dung"])
