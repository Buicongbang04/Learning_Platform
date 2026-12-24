from linuxkit import Miss, expect_text


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_thay_ten_mien(room, rng):
    new = rng.choice(["sach.moi.vn", "tiem-sach.vn", "shop.moi.vn"])
    rows = [
        '<a href="https://shop.cu.vn/">Trang chủ</a> <a href="https://shop.cu.vn/gio">Giỏ</a>',
        "<p>Thư gửi về lienhe@shop.cu.vn hoặc cskh@shop.cu.vn</p>",
        "<p>Đối tác: shopxcu.vn, shop-cu.vn</p>",
        f'<img src="https://shop.cu.vn/anh/{rng.randint(1, 99)}.jpg">',
        "<p>Cảm ơn bạn</p>",
    ]
    rng.shuffle(rows)
    room.put({"trang.html": _lines(rows)})
    return {"moi": new, "_dung": _lines(rows).replace("shop.cu.vn", new)}


def check_thay_ten_mien(room, facts, shell):
    if "shop.cu.vn" in room.read("trang.html"):
        raise Miss("trang.html vẫn còn chỗ ghi shop.cu.vn.")
    expect_text(room, "trang.html", facts["_dung"])


def setup_xoa_khoi(room, rng):
    before = [f"dong_{n} = {rng.randint(1, 99)}" for n in range(rng.randint(3, 9))]
    block = ["# TAM BAT DAU", *[f"thu_{n} = {rng.randint(1, 99)}" for n in range(rng.randint(2, 8))], "", "# TAM KET THUC"]
    after = ["", "# TAM thời giữ dòng này", *[f"sau_{n} = {rng.randint(1, 99)}" for n in range(rng.randint(3, 9))]]
    room.put({"cau-hinh.txt": _lines(before + block + after)})
    return {"_dung": _lines(before + after)}


def check_xoa_khoi(room, facts, shell):
    expect_text(room, "cau-hinh.txt", facts["_dung"])


def setup_sua_khoa(room, rng):
    old, new = rng.sample(range(1000, 9999), 2)
    rows = [f"# cong = {old} là giá trị mặc định", f"cong_phu = {old}", f"cong = {old}", "ten = may-1", f"du_phong = cong = {old}"]
    rng.shuffle(rows)
    room.put({"may-chu.conf": _lines(rows)})
    return {"so": new, "_dung": _lines(f"cong = {new}" if row == f"cong = {old}" else row for row in rows)}


def check_sua_khoa(room, facts, shell):
    expect_text(room, "may-chu.conf", facts["_dung"])


def setup_dang_ngay(room, rng):
    def day():
        return f"{rng.randint(1, 28):02}", f"{rng.randint(1, 12):02}", str(rng.randint(2024, 2029))

    old, new = [], []
    for text in ["Họp nhóm ngày {}.", "Nghỉ từ {} tới {}.", "Tỉ lệ 3/4, hạn {}", "Đi Huế {}", "Trực: {}, {}, {}", "Gọi lại sau"]:
        days = [day() for _ in range(text.count("{}"))]
        old.append(text.format(*["/".join(d) for d in days]))
        new.append(text.format(*["-".join(d[::-1]) for d in days]))
    room.put({"lich.txt": _lines(old)})
    return {"_dung": _lines(new)}


def check_dang_ngay(room, facts, shell):
    expect_text(room, "lich-moi.txt", facts["_dung"])


def setup_duong_dan(room, rng):
    rows = ["root /var/www/cu;", "alias /var/www/cu/anh/;", f"log /var/log/web-{rng.randint(1, 99)}.log;", "copy /var/www/cu/a /var/www/cu/b;", "old /var/www/khac;"]
    rng.shuffle(rows)
    text = _lines(rows)
    room.put({"web.conf": text})
    return {"_cu": text, "_dung": text.replace("/var/www/cu", "/srv/web")}


def check_duong_dan(room, facts, shell):
    expect_text(room, "web.conf", facts["_dung"])
    if not room.exists("web.conf.bak"):
        raise Miss("web.conf đã đúng, nhưng chưa có web.conf.bak.")
    if room.read("web.conf.bak") != facts["_cu"]:
        raise Miss("web.conf.bak không giống bản chưa sửa. Gõ redo để làm lại.")


def setup_giua_hai_moc(room, rng):
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    key = ["-----BEGIN KEY-----", *["".join(rng.choice(letters) for _ in range(48)) for _ in range(rng.randint(5, 14))], "-----END KEY-----"]
    rows = ["Chào bạn,", "", "Khoá của bạn ở dưới, giữ kín nhé.", *key, "", "Thân,", "Phòng kỹ thuật"]
    room.put({"thu.txt": _lines(rows)})
    return {"_dung": _lines(key)}


def check_giua_hai_moc(room, facts, shell):
    expect_text(room, "khoa.txt", facts["_dung"])
