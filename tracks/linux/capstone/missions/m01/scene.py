from linuxkit import Miss, expect_text, tree

BOOKS = ["Truyen Kieu", "Tat Den", "So Do", "Lao Hac", "De Men", "Dat Rung", "Vang Bong", "Chi Pheo", "Mat Biec", "Tuoi Tho"]
TABLES = ["don-hang", "khach-hang", "kho", "nhap-hang", "tra-hang", "gia-ban"]


def _compare(have, want, place, source=True):
    """`source`: `place` là dữ liệu gốc, mất nội dung ở đó thì chỉ còn cách làm lại."""
    lost = source and any(value != "d" and value not in have.values() for value in want.values())
    again = " Có dữ liệu đã mất, gõ redo để làm lại." if lost else ""
    missing, extra = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    if missing:
        raise Miss(f"{place} thiếu {len(missing)} mục, ví dụ \"{missing[0]}\"" + (f", trong khi có \"{extra[0]}\"." if extra else ".") + again)
    if extra:
        raise Miss(f"{place} có {len(extra)} mục không nên có, ví dụ \"{extra[0]}\".{again}")
    changed = sorted(name for name in want if have[name] != want[name])
    if changed:
        raise Miss(f"\"{changed[0]}\" trong {place} không đúng như mong đợi.{again}")


def _unpack(room, archive):
    if not room.exists(archive):
        raise Miss(f"Chưa có {archive}.")
    script = 'rm -rf /run/mo; mkdir /run/mo; gzip -t "$1" && tar xzf "$1" -C /run/mo && echo xong'
    if room.run(script, f"/home/hoc/{archive}", check=False) != "xong\n":
        raise Miss(f"{archive} không phải gói tar nén gzip dùng được.")
    return tree(room, "/run/mo")


def setup_dung_khung(room, rng):
    books = rng.sample(BOOKS, 8)
    places = {
        "web": ["index.html", "gio hang.html", "mau.css", "chinh.js", f"trang-{rng.randint(1, 99)}.html"],
        "anh": [f"{books[0]}.jpg", f"{books[1]}.png", f"-{books[2]}.jpg", f"bia-{rng.randint(100, 999)}.png"],
        "du-lieu": ["don-hang.csv", "khach hang.csv", f"kho-{rng.randint(2020, 2026)}.sql"],
        "nhat-ky": [f"app-{n}.log" for n in rng.sample(range(100, 999), 4)],
    }
    keep = ["README.md", ".env", "ghi chu.txt", "mau.css.bak", "log", f"{books[3]}.jpg.txt"]
    files = {name: place for place, names in places.items() for name in names}
    room.put({f"shop/{name}": f"{name} {rng.random()}\n" for name in [*files, *keep]})
    before = tree(room, "shop")
    want = {"": "d"} | {place: "d" for place in places} | {name: before[name] for name in keep}
    return {"_can": want | {f"{place}/{name}": before[name] for name, place in files.items()}}


def check_dung_khung(room, facts, shell):
    _compare(tree(room, "shop"), facts["_can"], "shop")


def setup_ten_anh(room, rng):
    folders = ["", "bia/", "bia/Ban Cu/", "tac gia/", "Su Kien/2026/"]
    renames = {}
    for number in rng.sample(range(10, 99), 40):
        folder, book = rng.choice(folders), rng.choice(BOOKS)
        stem = rng.choice([book, book.upper(), book.lower(), book.replace(" ", "-"), f"Anh  {book}"])
        name = f"{stem} {number}.{rng.choice(['JPG', 'jpg', 'jpeg', 'JPEG', 'png', 'PNG'])}"
        new = name.lower().replace(" ", "-")
        renames[folder + name] = folder + (new.removesuffix(".jpeg") + ".jpg" if new.endswith(".jpeg") else new)
    renames |= {f"bia/Ban Cu/Phu Ban {rng.randint(100, 999)}.PNG": None, "bia/san-sang.jpg": "bia/san-sang.jpg"}
    renames = {old: new or "bia/Ban Cu/" + old.rsplit("/", 1)[1].lower().replace(" ", "-") for old, new in renames.items()}
    room.put({f"shop/anh/{name}": f"{name} {rng.random()}\n" for name in renames})
    before = tree(room, "shop/anh")
    return {"_can": {renames.get(name, name): value for name, value in before.items()}}


def check_ten_anh(room, facts, shell):
    _compare(tree(room, "shop/anh"), facts["_can"], "shop/anh")


def _one_digit_off(text, rng):
    """Bản khác đúng một chữ số, cùng độ dài, để so cỡ tệp không phát hiện được."""
    place = rng.choice([i for i, letter in enumerate(text) if letter.isdigit()])
    return text[:place] + str((int(text[place]) + rng.randint(1, 9)) % 10) + text[place + 1 :]


def setup_ban_trung(room, rng):
    texts = {name: "".join(f"{rng.randint(1, 9999)},{rng.random():.4f}\n" for _ in range(30)) for name in TABLES}
    files, drop = {f"{name}.csv": text for name, text in texts.items()}, []
    for index, name in enumerate(rng.sample(TABLES, 6)):
        for number in rng.sample(range(1, 12), rng.randint(2, 4)):
            copy = f"{name} ({number}).csv"
            same = index == 0 or (index > 1 and rng.random() < 0.6)
            files[copy] = texts[name] if same else _one_digit_off(texts[name], rng)
            drop += [copy] if same else []
    files["doc (ky).txt"] = "Đừng xoá don-hang.csv\n"
    room.put({f"shop/du-lieu/{name}": text for name, text in files.items()})
    return {"_can": {name: value for name, value in tree(room, "shop/du-lieu").items() if name not in drop}}


def check_ban_trung(room, facts, shell):
    _compare(tree(room, "shop/du-lieu"), facts["_can"], "shop/du-lieu")


def setup_link_gay(room, rng):
    folders = ["bia", "bia/2025", "tac gia", "bo suu tap/he"]
    names = [f"{book.lower()}.jpg" if n % 3 == 0 else f"{book.lower().replace(' ', '-')}.jpg" for n, book in enumerate(rng.sample(BOOKS, 10))]
    paths = {name: f"{rng.choice(folders)}/{name}" for name in names}
    room.put({f"shop/anh/{path}": f"{path}\n" for path in paths.values()})
    room.put({"shop/web/index.html": "<h1>Shop</h1>\n", "shop/web/noi-bat/README": "Ảnh trang đầu\n"})
    for index, (name, path) in enumerate(paths.items()):
        old = f"../../anh/{path}" if index < 3 else f"/home/nguoi-cu/web/shop/anh/{path.rsplit('/', 1)[0]}/{name}"
        room.run('ln -s -- "$1" "shop/web/noi-bat/$2"', old, name, user="hoc")
    before = tree(room, "shop")
    good = {f"web/noi-bat/{name}": before[f"web/noi-bat/{name}"] for name in names[:3]}
    return {"_anh": paths, "_tot": good, "_khac": {name: value for name, value in before.items() if not value.startswith("->")}}


def check_link_gay(room, facts, shell):
    have = tree(room, "shop")
    links = {name: value for name, value in have.items() if value.startswith("->")}
    _compare({name: value for name, value in have.items() if name not in links}, facts["_khac"], "shop (không kể link)")
    if odd := sorted(set(links) ^ {f"web/noi-bat/{name}" for name in facts["_anh"]}):
        raise Miss(f"{odd[0]} là link thừa." if odd[0] in links else f"Không còn link {odd[0]}.")
    if changed := [name for name, value in facts["_tot"].items() if links[name] != value]:
        raise Miss(f"Link {changed[0]} vốn vẫn tốt mà đã bị đổi. Gõ redo để làm lại.")
    room.run("rm -rf /run/noi-khac; mkdir /run/noi-khac; cp -a shop /run/noi-khac/shop")
    for name, path in facts["_anh"].items():
        link = f"web/noi-bat/{name}"
        for root, where in (("/home/hoc", ""), ("/run/noi-khac", " khi chuyển shop đi nơi khác")):
            real = room.run('readlink -f -- "$1" || true', f"{root}/shop/{link}").rstrip("\n")
            if real != f"{root}/shop/anh/{path}":
                raise Miss(f"{link} chứa '{links[link][3:]}', không tới được ảnh cùng tên trong shop/anh{where}.")


def setup_luu_nhat_ky(room, rng):
    start = rng.randint(2023, 2026) * 12 + rng.randint(0, 11)
    months = [f"{n // 12}-{n % 12 + 1:02}" for n in range(start, start + 7)]
    cut = rng.randint(3, 5)
    files = {}
    for month in months:
        for index, day in enumerate(rng.sample(range(1, 29), 9)):
            files[f"app-{month}-{day:02}.log"] = "" if index < 2 else f"{month} {rng.random()}\n" * rng.randint(1, 20)
    room.put({f"shop/nhat-ky/{name}": text for name, text in files.items()} | {"shop/nhat-ky/doc-toi.txt": "", "shop/README.md": "Shop\n"})
    before = tree(room, "shop")
    old = {name: text for name, text in files.items() if name[4:11] < months[cut]}
    keep = {path: value for path, value in before.items() if path.removeprefix("nhat-ky/") not in old}
    packed = {f"nhat-ky/{name}": before[f"nhat-ky/{name}"] for name, text in old.items() if text}
    return {"moc": months[cut], "_giu": keep, "_goi": packed}


def check_luu_nhat_ky(room, facts, shell):
    have = tree(room, "shop")
    packed = {name: value for name, value in _unpack(room, "shop/luu/nhat-ky-cu.tar.gz").items() if value != "d"}
    if gone := sorted(set(facts["_goi"].values()) - set(packed.values()) - set(have.values())):
        raise Miss(f"{len(gone)} tệp nhật ký có nội dung không còn trong shop/nhat-ky mà cũng không có trong gói. Nếu bạn không cất chúng ở chỗ khác thì dữ liệu đã mất, gõ redo để làm lại.")
    _compare({name.removeprefix("./"): value for name, value in packed.items()}, facts["_goi"], "nhat-ky-cu.tar.gz", source=False)
    archive = {name: have.pop(name) for name in ("luu", "luu/nhat-ky-cu.tar.gz")}
    if archive["luu"] != "d":
        raise Miss("shop/luu không phải thư mục.")
    _compare(have, facts["_giu"], "shop")


def setup_ban_giao(room, rng):
    keep = ["README.md", "web/index.html", "web/gio hang.html", "anh/bia/mat biec.jpg", ".gitignore", "web/.htaccess", "du-lieu/env.csv"]
    keep += [f"du-lieu/don-{n}.csv" for n in rng.sample(range(100, 999), 6)] + ["web/bak/cu.html", "web/bao-mat.env.md"]
    room.put({f"shop/{name}": f"{name} {rng.random()}\n" for name in keep})
    want = {f"shop/{name}".rstrip("/"): value for name, value in tree(room, "shop").items()} | {"": "d"}
    drop = [".env", "web/.env", "node_modules/a/index.js", "web/node_modules/b c/index.js", "web/index.html.bak", f"du-lieu/don {rng.randint(1, 9)}.bak"]
    room.put({f"shop/{name}": f"BÍ MẬT {rng.random()}\n" for name in drop})
    files = [name for name, value in want.items() if value != "d"]
    listing = room.run("printf '%s\\n' \"$@\" | sort", *files, user="hoc")
    return {"_can": want, "_ds": listing, "_truoc": tree(room, "shop")}


def check_ban_giao(room, facts, shell):
    if tree(room, "shop") != facts["_truoc"]:
        raise Miss("Thư mục shop không còn nguyên như lúc đầu. Gõ redo để làm lại.")
    _compare(_unpack(room, "ban-giao.tar.gz"), facts["_can"], "ban-giao.tar.gz", source=False)
    expect_text(room, "ds.txt", facts["_ds"])
