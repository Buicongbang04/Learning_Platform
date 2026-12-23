from linuxkit import Miss, expect_text

WORDS = ["trang", "menu", "ban-ve", "ghi chu", "so-lieu", "bia", "muc-luc", "thu-moi", "lich", "bang-gia"]
FOLDERS = ["", "web", "web/anh", "tai lieu", "tai lieu/2025", "app/nguon/loi", "luu-tru", "luu-tru/cu"]


def _spread(rng, suffixes, count):
    """{đường dẫn: đuôi} rải ngẫu nhiên trong cây thư mục."""
    found = {}
    while len(found) < count:
        suffix = rng.choice(suffixes)
        folder = rng.choice(FOLDERS)
        name = f"{rng.choice(WORDS)}-{rng.randint(1, 999)}.{suffix}"
        found["/".join(part for part in ("du-an", folder, name) if part)] = suffix
    return found


def _same_paths(room, want):
    lines = [line for line in room.read("ds.txt").split("\n") if line.strip()]
    got = {line.removeprefix("./").removeprefix("/home/hoc/") for line in lines}
    got = {line if line.startswith("du-an/") else f"du-an/{line}" for line in got}
    if not got:
        raise Miss("ds.txt đang trống.")
    if got - want:
        raise Miss(f"ds.txt có dòng không đúng: {min(got - want)!r}.")
    if want - got:
        raise Miss(f"ds.txt còn thiếu {len(want - got)} đường dẫn.")
    if len(lines) != len(got):
        raise Miss("ds.txt có dòng lặp lại.")


def setup_theo_ten(room, rng):
    suffix = rng.choice(["csv", "png", "conf"])
    files = _spread(rng, [suffix, suffix.upper(), "txt", f"{suffix}.bak", f"{suffix}x"], 40)
    room.put({path: "x\n" for path in files})
    return {"duoi": suffix, "_dung": {path for path, kind in files.items() if kind.lower() == suffix}}


def check_theo_ten(room, facts, shell):
    _same_paths(room, facts["_dung"])


def setup_chi_tep(room, rng):
    prefix = rng.choice(["ban-thao", "mau", "phu-luc"])
    folders = {f"du-an/{rng.choice(['web', 'app', 'kho/sau'])}/{prefix}-{n}" for n in rng.sample(range(10, 99), 5)}
    room.put({f"{folder}/x.txt": "x\n" for folder in folders})
    room.put({f"du-an/{rng.choice(['web', 'app'])}/{prefix}-{n}.txt": "x\n" for n in rng.sample(range(100, 999), 6)})
    return {"dau": prefix, "_dung": folders}


def check_chi_tep(room, facts, shell):
    _same_paths(room, facts["_dung"])


def setup_theo_co(room, rng):
    limit = rng.choice([50, 80, 120])
    files = _spread(rng, ["bin", "dat"], 16)
    sizes = {}
    for index, path in enumerate(files):
        big = index % 3 == 0
        sizes[path] = rng.randint(limit + 2, limit + 90) * 1024 if big else rng.randint(1, limit - 2) * 1024
    room.put({path: b"x" * size for path, size in sizes.items()})
    return {"co": limit, "_dung": {path for path, size in sizes.items() if size > limit * 1024}}


def check_theo_co(room, facts, shell):
    _same_paths(room, facts["_dung"])


def setup_theo_gio(room, rng):
    minutes = rng.choice([90, 120, 200])
    files = list(_spread(rng, ["txt", "md"], 18))
    room.put({path: "x\n" for path in files})
    recent = set(files[:5])
    for path in files:
        age = rng.randint(2, minutes // 3) if path in recent else rng.randint(minutes + 60, 9000)
        room.run('touch -d "$2 minutes ago" -- "$1"', path, str(age))
    return {"phut": minutes, "_dung": recent}


def check_theo_gio(room, facts, shell):
    _same_paths(room, facts["_dung"])


def setup_loai_tru(room, rng):
    files = _spread(rng, ["log", "tmp", "txt", "log.gz"], 45)
    room.put({path: "x\n" for path in [*files, "du-an/web/luu-tru-tam.log"]})
    want = {path for path, kind in files.items() if kind in ("log", "tmp") and not path.startswith("du-an/luu-tru/")}
    return {"_dung": want | {"du-an/web/luu-tru-tam.log"}}


def check_loai_tru(room, facts, shell):
    _same_paths(room, facts["_dung"])


def setup_mot_tang(room, rng):
    count = rng.randint(4, 9)
    names = rng.sample(["env", "gitignore", "npmrc", "eslintrc", "nvmrc", "profile", "hushlogin", "vimrc", "inputrc", "curlrc"], count)
    room.put({f"du-an/.{name}": "x\n" for name in names})
    room.put({"du-an/.bo-nho/x": "", "du-an/.git/config": "", "du-an/web/.an": "", "du-an/web/.kin": "", "du-an/hien.txt": ""})
    return {"_dung": count}


def check_mot_tang(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")
