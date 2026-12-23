import posixpath

from linuxkit import Miss, tree


def _versions(room, rng):
    major = rng.randint(1, 4)
    old, new = f"{major}.{rng.randint(0, 4)}", f"{major}.{rng.randint(5, 9)}"
    for version in (old, new):
        room.put({f"ung-dung/ban-{version}/chay.sh": f"echo {version}\n"})
    return old, new


def _points_to(room, link, target):
    if not room.exists(link):
        raise Miss(f"Chưa có {link}.")
    if room.run('[ -L "$1" ] && echo co || echo khong', link).strip() != "co":
        raise Miss(f"{link} không phải soft link.")
    text = room.run('readlink -- "$1"', link).strip()
    real = room.run('readlink -e -- "$1" || true', link).strip()
    if not real:
        raise Miss(f"{link} trỏ tới '{text}', nhưng từ chỗ của link thì không có gì ở đó.")
    if real != f"/home/hoc/{target}":
        raise Miss(f"{link} đang trỏ tới {real}.")
    return text


def setup_ban_dang_dung(room, rng):
    old, new = _versions(room, rng)
    return {"ban": rng.choice([old, new])}


def check_ban_dang_dung(room, facts, shell):
    _points_to(room, "ung-dung/hien-tai", f"ung-dung/ban-{facts['ban']}")


def setup_doi_ban(room, rng):
    old, new = _versions(room, rng)
    room.run('ln -s "ban-$1" ung-dung/hien-tai', old, user="hoc")
    return {"cu": old, "moi": new, "_truoc": {v: tree(room, f"ung-dung/ban-{v}") for v in (old, new)}}


def check_doi_ban(room, facts, shell):
    for version, before in facts["_truoc"].items():
        now = tree(room, f"ung-dung/ban-{version}")
        extra = sorted(set(now) - set(before))
        if extra:
            raise Miss(f"Trong ban-{version} có thêm {extra[0]}: link mới rơi vào bên trong thư mục.")
        if now != before:
            raise Miss(f"ban-{version} đã bị thay đổi. Gõ redo để làm lại.")
    _points_to(room, "ung-dung/hien-tai", f"ung-dung/ban-{facts['moi']}")


def setup_hai_ten_mot_tep(room, rng):
    name = f"thu-chi-{rng.randint(2019, 2026)}.csv"
    room.put({f"so-sach/{name}": f"thu,chi\n{rng.randint(10, 99)},{rng.randint(10, 99)}\n"})
    room.run("mkdir du-phong", user="hoc")
    return {"ten": name}


def check_hai_ten_mot_tep(room, facts, shell):
    first, second = f"so-sach/{facts['ten']}", f"du-phong/{facts['ten']}"
    for path in (first, second):
        if not room.exists(path):
            raise Miss(f"Không có {path}.")
    if room.run('[ -L "$1" ] && echo co || echo khong', second).strip() == "co":
        raise Miss(f"{second} là soft link, đề cần hard link.")
    inodes = room.run('stat -c %i -- "$1" "$2"', first, second).split()
    if inodes[0] != inodes[1]:
        raise Miss(f"Hai tên có inode khác nhau ({inodes[0]} và {inodes[1]}), tức là hai tệp riêng.")


def setup_link_gay(room, rng):
    names = rng.sample(["thuc-don", "bang-gia", "khach-quen", "lich-truc", "nha-cung-cap", "khuyen-mai", "cong-no"], 7)
    count = rng.randint(2, 3)
    dead, alive = names[:count], names[count:]
    room.put({f"tai-lieu/{name}.txt": f"{name}\n" for name in alive} | {"loi-tat/doc-toi.txt": "Lối tắt tới tài liệu.\n"})
    for name in names:
        room.run('ln -s "../tai-lieu/$1.txt" "loi-tat/$1"', name, user="hoc")
    return {"_gay": dead, "_con": [*alive, "doc-toi.txt"], "_tai_lieu": tree(room, "tai-lieu")}


def check_link_gay(room, facts, shell):
    have = tree(room, "loi-tat")
    lost = [name for name in facts["_con"] if name not in have]
    if lost:
        raise Miss(f"Bạn xoá nhầm loi-tat/{lost[0]}. Gõ redo để làm lại.")
    if tree(room, "tai-lieu") != facts["_tai_lieu"]:
        raise Miss("Thư mục tai-lieu đã bị thay đổi. Gõ redo để làm lại.")
    left = [name for name in facts["_gay"] if name in have]
    if left:
        raise Miss(f"Còn {len(left)} link gãy trong loi-tat.")


def setup_link_di_theo(room, rng):
    picture = f"logo-{rng.randint(10, 99)}.png"
    room.put({f"web/kho/{picture}": f"ảnh {rng.random()}\n", "web/trang/index.html": f"<img src={picture}>\n"})
    return {"anh": picture}


def check_link_di_theo(room, facts, shell):
    link = f"web/trang/{facts['anh']}"
    text = _points_to(room, link, f"web/kho/{facts['anh']}")
    if text.startswith("/"):
        raise Miss(f"Link chứa đường dẫn tuyệt đối {text}. Sang máy khác nó sẽ gãy.")
    if posixpath.normpath(text) != f"../kho/{facts['anh']}":
        raise Miss(f"Link chứa {text}, đường này đi vòng qua tên thư mục web. Sang máy kia mà web mang tên khác thì link gãy.")


def setup_ten_thu_hai(room, rng):
    content = f"Hợp đồng số {rng.randint(100, 999)}\n"
    names = [f"ban-{code}.txt" for code in rng.sample(range(10, 99), 7)]
    room.put({"goc.txt": content} | {f"kho/{name}": content for name in names[1:]})
    room.run('ln goc.txt "kho/$1"', names[0], user="hoc")
    return {"_link": names[0], "_khac": names[1:]}


def check_ten_thu_hai(room, facts, shell):
    have = tree(room, "kho")
    lost = [name for name in facts["_khac"] if name not in have]
    if lost or not room.exists("goc.txt"):
        raise Miss(f"Bạn xoá nhầm {f'kho/{lost[0]}' if lost else 'goc.txt'}. Gõ redo để làm lại.")
    if facts["_link"] in have:
        raise Miss("goc.txt vẫn còn một tên thứ hai trong kho.")
