from linuxkit import Miss, tree

WORDS = ["bien", "nui", "song", "cho", "pho", "cau", "vuon", "ruong", "dao", "thuyen", "chua", "dinh"]


def setup_phan_loai(room, rng):
    words = rng.sample(WORDS, 10)
    jpg = [f"{words[0]}.jpg", f"{words[1]} chieu.jpg", f"-{words[2]}.jpg", f"{words[3]}  {rng.randint(1, 9)}.jpg"]
    png = [f"{words[4]}.png", f"{words[5]} sang.png", f"--{words[6]}.png"]
    other = [f"{words[7]}.gif", f"{words[8]} jpg.txt", f"{words[9]}.png.txt"]
    files = {name: f"{name} {rng.random()}\n" for name in jpg + png + other}
    room.put({f"anh/{name}": content for name, content in files.items()})
    before = tree(room, "anh")
    want = {"": "d", "jpg": "d", "png": "d"}
    want |= {f"jpg/{name}": before[name] for name in jpg} | {f"png/{name}": before[name] for name in png}
    want |= {name: before[name] for name in other}
    return {"_can": want}


def _same(room, folder, want):
    have = tree(room, folder)
    if not have:
        raise Miss(f"Không có thư mục {folder}.")
    missing, extra = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    if missing:
        raise Miss(f"Còn thiếu {len(missing)} mục, ví dụ \"{folder}/{missing[0]}\".")
    if extra:
        raise Miss(f"Còn {len(extra)} mục không đúng chỗ, ví dụ \"{folder}/{extra[0]}\".")
    changed = [name for name in want if want[name] != have[name]]
    if changed:
        raise Miss(f"\"{folder}/{changed[0]}\" không còn đúng nội dung. Gõ redo để làm lại.")


def check_phan_loai(room, facts, shell):
    _same(room, "anh", facts["_can"])


def setup_ten_nhu_tuy_chon(room, rng):
    words = rng.sample(WORDS, 5)
    keep = [f"{words[0]}.txt", f"{words[1]}-{rng.randint(1, 9)}.txt", f"album {words[2]}/{words[3]}.jpg", f"a-{words[4]}"]
    drop = ["-rf", "-i", f"-{rng.choice(WORDS)}.txt", f"-{rng.randint(1, 9)} nhap.txt"]
    room.put({f"lo-tay/{name}": f"{name}\n" for name in keep})
    before = tree(room, "lo-tay")
    room.put({f"lo-tay/{name}": "xoá\n" for name in drop})
    return {"_can": before}


def check_ten_nhu_tuy_chon(room, facts, shell):
    have = tree(room, "lo-tay")
    lost = sorted(set(facts["_can"]) - set(have))
    if lost:
        raise Miss(f"Bạn xoá nhầm \"lo-tay/{lost[0]}\". Gõ redo để làm lại.")
    _same(room, "lo-tay", facts["_can"])


def setup_gop_lai(room, rng):
    year = rng.randint(2020, 2024)
    names = [f"IMG_{code}.jpg" for code in rng.sample(range(1000, 9999), 14)]
    names[3], names[8] = names[3].replace("_", " "), f".{names[8]}"
    room.put({f"theo-ngay/{year + i % 3}/{rng.randint(1, 12):02}/{name}": f"{name}\n" for i, name in enumerate(names)})
    return {"_ten": names}


def check_gop_lai(room, facts, shell):
    have = tree(room, "tat-ca")
    if not have:
        raise Miss("Không có thư mục tat-ca.")
    missing = sorted(set(facts["_ten"]) - set(have))
    if missing:
        gone = "" if room.exists("theo-ngay") else " theo-ngay đã bị xoá, gõ redo để làm lại."
        raise Miss(f"tat-ca còn thiếu {len(missing)} ảnh, ví dụ \"{missing[0]}\".{gone}")
    extra = sorted(set(have) - set(facts["_ten"]) - {""})
    if extra:
        raise Miss(f"tat-ca thừa \"{extra[0]}\".")
    if room.exists("theo-ngay"):
        raise Miss("Ảnh đã đủ, nhưng theo-ngay vẫn còn.")


def setup_khung_nam_moi(room, rng):
    kinds = rng.sample(["cuoi", "du-lich", "san-pham", "chan-dung", "su-kien"], 3)
    return {"nam": rng.randint(2027, 2035), "k1": kinds[0], "k2": kinds[1], "k3": kinds[2]}


def check_khung_nam_moi(room, facts, shell):
    kinds = [facts["k1"], facts["k2"], facts["k3"]]
    want = {"": "d"} | {kind: "d" for kind in kinds} | {f"{kind}/{month:02}": "d" for kind in kinds for month in range(1, 13)}
    _same(room, str(facts["nam"]), want)


def setup_ban_moi_nhat(room, rng):
    names = rng.sample([f"ban-{word}" for word in WORDS], 6)
    room.put({f"xuat-ban/{name}/anh.txt": f"{name}\n" for name in names})
    for age, name in enumerate(names, 1):
        room.run('touch -d "$2 hours ago" "xuat-ban/$1"', name, str(age * 5))
        room.run('touch -d "$2 hours ago" "xuat-ban/$1/anh.txt"', name, str(200 - age))
    room.run("touch -d '1 minute ago' xuat-ban")
    return {"_dung": names[0], "_truoc": {name: _stamp(room, name) for name in names}}


def _stamp(room, name):
    return room.run('stat -c %y "xuat-ban/$1" 2>&1 || true', name), tree(room, f"xuat-ban/{name}")


def check_ban_moi_nhat(room, facts, shell):
    changed = [name for name, before in facts["_truoc"].items() if _stamp(room, name) != before]
    if changed:
        raise Miss(f"Thư mục xuat-ban/{changed[0]} đã bị thay đổi nên giờ sửa của nó cũng đổi theo. Gõ redo để làm lại.")
    link = "xuat-ban/moi-nhat"
    if not room.exists(link):
        raise Miss(f"Chưa có {link}.")
    text = room.run('readlink -- "$1" || true', link).strip()
    if not text:
        raise Miss(f"{link} không phải soft link.")
    real = room.run('readlink -e -- "$1" || true', link).strip()
    if not real:
        raise Miss(f"{link} trỏ tới '{text}', nhưng từ chỗ của link thì không có gì ở đó.")
    if real != f"/home/hoc/xuat-ban/{facts['_dung']}":
        raise Miss(f"{link} trỏ tới {real}, đó không phải bản sửa gần đây nhất.")
    if text.strip("/").removeprefix("./") != facts["_dung"] or text.startswith("/"):
        raise Miss(f"Link chứa '{text}'. Chuyển xuat-ban đi nơi khác và đổi tên nó thì link này gãy.")
