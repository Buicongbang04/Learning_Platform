from linuxkit import Miss, tree

WORDS = ["bien", "nui", "song", "cho", "pho", "cau", "vuon", "ruong", "dao", "thuyen", "chua", "dinh"]


def _scene(room, folder, renames, keep):
    """Tạo tệp trong `folder`: `renames` là {tên cũ: tên mới}, `keep` giữ nguyên tên. Trả về facts để chấm."""
    room.put({f"{folder}/{name}": f"{name}\n" for name in [*renames, *keep]})
    before = tree(room, folder)
    want = {renames.get(name, name): value for name, value in before.items()}
    return {"_doi": renames, "_truoc": before, "_can": want}


def _check(room, folder, facts):
    have = tree(room, folder)
    if not have:
        raise Miss(f"Không còn thư mục {folder}. Gõ redo để làm lại.")
    want, before = facts["_can"], facts["_truoc"]
    lost = sorted(name for name, value in before.items() if value not in have.values())
    if lost:
        raise Miss(f"Nội dung của \"{lost[0]}\" không còn trong {folder}. Gõ redo để làm lại.")
    waiting = sorted(name for name in facts["_doi"] if name in have and name not in want)
    extra = sorted(set(have) - set(want) - set(waiting))
    if extra:
        raise Miss(f"Trong {folder} có tên chưa đúng: \"{extra[0]}\".")
    if waiting:
        raise Miss(f"Còn {len(waiting)} tệp chưa đổi tên, ví dụ \"{waiting[0]}\".")
    if have != want:
        name = min(name for name in want if have.get(name) != want[name])
        raise Miss(f"\"{folder}/{name}\" thiếu hoặc mang nội dung của tệp khác.")


def setup_doi_duoi(room, rng):
    names = [f"trang {n}" if n % 3 == 0 else f"trang-{n}" for n in rng.sample(range(100, 999), 120)]
    names.append(f"ban.jpeg.{rng.randint(1, 9)}")
    return _scene(room, "anh-quet", {f"{name}.jpeg": f"{name}.jpg" for name in names}, ["ghi chu.txt", "jpeg", "mau.jpeg.txt", "san.jpg"])


def check_doi_duoi(room, facts, shell):
    _check(room, "anh-quet", facts)


def setup_bo_tien_to(room, rng):
    prefix = rng.choice(["Copy of ", "Ban sao - ", "[tai ve] "])
    words = rng.sample(WORDS, 9)
    names = [f"{word} {rng.randint(1, 99)}.pdf" for word in words[:6]] + [f"{words[6]} {prefix}{words[7]}.pdf"]
    facts = _scene(room, "tai-ve", {prefix + name: name for name in names}, [f"{words[8]} {prefix}cu.pdf", "bao-gia.pdf"])
    return facts | {"dau": prefix}


def check_bo_tien_to(room, facts, shell):
    _check(room, "tai-ve", facts)


def setup_dau_cach(room, rng):
    names = [f"{n:02} {rng.choice(WORDS)} {rng.choice(WORDS)}  live.mp3" for n in rng.sample(range(1, 60), 25)]
    names += [f"{rng.choice(WORDS)} {n}.mp3" for n in rng.sample(range(100, 999), 10)]
    return _scene(room, "nhac", {name: name.replace(" ", "-") for name in names}, ["khong-doi.mp3", "bia_dia.jpg"])


def check_dau_cach(room, facts, shell):
    _check(room, "nhac", facts)


def setup_chu_thuong(room, rng):
    numbers = rng.sample(range(100, 999), 30)
    names = [f"{rng.choice(['SCAN', 'Scan', 'HoaDon', 'HOA DON'])}_{n}.{rng.choice(['PDF', 'Pdf', 'TIF'])}" for n in numbers]
    return _scene(room, "may-quet", {name: name.lower() for name in names}, ["da-xong.pdf", "doc toi.txt"])


def check_chu_thuong(room, facts, shell):
    _check(room, "may-quet", facts)


def setup_them_so_0(room, rng):
    last = rng.randint(101, 130)
    renames = {f"chuong-{n}.txt": f"chuong-{n:03}.txt" for n in range(1, 100)}
    keep = [f"chuong-{n}.txt" for n in range(100, last + 1)]
    return _scene(room, "sach", renames, [*keep, "muc-luc.txt"]) | {"so": last}


def check_them_so_0(room, facts, shell):
    _check(room, "sach", facts)


def setup_khong_de(room, rng):
    names = [f"{word}-{rng.randint(10, 99)}" for word in rng.sample(WORDS, 11)]
    renames = {f"{name}.JPG": f"{name}.jpg" for name in names[:7]}
    keep = [f"{name}{suffix}" for name in names[7:] for suffix in (".JPG", ".jpg")]
    return _scene(room, "tron", renames, keep)


def check_khong_de(room, facts, shell):
    _check(room, "tron", facts)


def setup_nhieu_tang(room, rng):
    folders = ["", "tin/", "tin/2026/", "san pham/", "san pham/cu hon/", "san pham/cu.htm/"]
    names = [f"{rng.choice(folders)}{rng.choice(WORDS)}{rng.choice(['-', ' '])}{n}" for n in rng.sample(range(100, 999), 35)]
    names += ["san pham/cu.htm/x", "tin/2026/y y"]
    keep = ["index.html", "tin/anh.png", "san pham/htm", "san pham/mau.htm.txt"]
    return _scene(room, "trang-web", {f"{name}.htm": f"{name}.html" for name in names}, keep)


def check_nhieu_tang(room, facts, shell):
    _check(room, "trang-web", facts)
