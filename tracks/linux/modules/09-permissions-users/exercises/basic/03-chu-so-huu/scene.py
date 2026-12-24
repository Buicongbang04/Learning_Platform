from linuxkit import Miss

NAMES = ["lan", "binh", "duc", "hoa", "khanh", "minh", "ngoc", "quynh", "son", "thao"]


def _can(room, name, test, path):
    return room.run(f'runuser -u "$1" -- test {test} "$2"; echo $?', name, path) == "0\n"


def _stat(room, path, fields="%U %G %a"):
    return room.run('stat -c "$1" -- "$2" 2> /dev/null || true', fields, path).split()


def setup_giao_thu_muc(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"; groupadd web', name)
    room.put({f"/srv/web/{path}": "x\n" for path in ["index.html", "anh/bia 1.png", ".htaccess", "a/b/c.js"]}, owner="root")
    room.run("ln -s /etc/hostname /srv/web/ten-may")
    return {"ten": name, "nhom": "web"}


def check_giao_thu_muc(room, facts, shell):
    if not room.exists("/srv/web/a/b/c.js"):
        raise Miss("Nội dung của /srv/web không còn đủ. Gõ redo để làm lại.")
    wrong = room.run('find /srv/web ! -type l \\( ! -user "$1" -o ! -group "$2" \\) -printf "%p đang là %u:%g\\n" | sort | head -1', facts["ten"], facts["nhom"]).strip()
    if wrong:
        raise Miss(f"{wrong}.")
    if _stat(room, "/etc/hostname")[0] != "root":
        raise Miss("/etc/hostname, đích của một link trong /srv/web, đã bị đổi chủ. Gõ redo để làm lại.")


def setup_cho_nhom(room, rng):
    owner, member, outsider = rng.sample(NAMES, 3)
    room.run('for u; do useradd "$u"; done; groupadd mua-hang; usermod -aG mua-hang "$2"', owner, member, outsider)
    room.put({"/srv/gia.csv": "a,1\n"}, owner="root")
    room.run('chown "$1:" /srv/gia.csv; chmod "$2" /srv/gia.csv', owner, rng.choice(["644", "600", "664"]))
    return {"chu": owner, "nhom": "mua-hang", "_trong": member, "_ngoai": outsider}


def check_cho_nhom(room, facts, shell):
    if _stat(room, "/srv/gia.csv")[:1] != [facts["chu"]]:
        raise Miss(f"/srv/gia.csv không còn thuộc về {facts['chu']}.")
    for test, name in (("-r", "đọc"), ("-w", "sửa")):
        if not _can(room, facts["_trong"], test, "/srv/gia.csv"):
            raise Miss(f"{facts['_trong']}, một thành viên của nhóm {facts['nhom']}, chưa {name} được tệp.")
        if _can(room, facts["_ngoai"], test, "/srv/gia.csv"):
            raise Miss(f"{facts['_ngoai']}, người ngoài nhóm, vẫn {name} được tệp.")
    if not _can(room, facts["chu"], "-r", "/srv/gia.csv") or not _can(room, facts["chu"], "-w", "/srv/gia.csv"):
        raise Miss(f"Chính chủ {facts['chu']} không còn đọc và sửa được tệp.")


def setup_ai_doc_duoc(room, rng):
    owner, member, outsider = rng.sample(NAMES, 3)
    mode = rng.choice(["044", "240", "604", "704", "640", "404", "246"])
    room.run('for u; do useradd "$u"; done; groupadd doc-gia; usermod -aG doc-gia "$2"; usermod -aG doc-gia "$1"', owner, member, outsider)
    room.put({"/srv/thu.txt": "Chào\n"}, owner="root")
    room.run('chown "$1:doc-gia" /srv/thu.txt; chmod "$2" /srv/thu.txt', owner, mode)
    people = rng.sample([owner, member, outsider], 3)
    return {**dict(zip("abc", people)), "_quyen": _stat(room, "/srv/thu.txt"), "_dung": {name for name in people if _can(room, name, "-r", "/srv/thu.txt")}, "_ds": "\\n".join(name for name in people if _can(room, name, "-r", "/srv/thu.txt"))}


def check_ai_doc_duoc(room, facts, shell):
    if _stat(room, "/srv/thu.txt") != facts["_quyen"]:
        raise Miss("Quyền hoặc chủ của /srv/thu.txt đã bị thay đổi. Gõ redo để làm lại.")
    got = set(room.read("tra-loi.txt").split())
    if odd := got - {facts["a"], facts["b"], facts["c"]}:
        raise Miss(f"tra-loi.txt có tên lạ: {min(odd)!r}.")
    if got != facts["_dung"]:
        raise Miss("Danh sách trong tra-loi.txt chưa đúng.")


def setup_duong_di(room, rng):
    owner, name = rng.sample(NAMES, 2)
    room.run('useradd "$1"; useradd "$2"', owner, name)
    room.put({"/srv/kho/2026/bao-cao.txt": "Doanh thu\n", "/srv/kho/bi-mat.txt": "x\n"}, owner="root")
    room.run('chown -R "$1:" /srv/kho; chmod 644 /srv/kho/2026/bao-cao.txt; chmod 600 /srv/kho/bi-mat.txt; chmod 755 /srv/kho /srv/kho/2026; chmod "$3" "$2"', owner, rng.choice(["/srv/kho", "/srv/kho/2026"]), rng.choice(["700", "750", "744"]))
    return {"ten": name, "_chu": owner}


def check_duong_di(room, facts, shell):
    if not _can(room, facts["ten"], "-r", "/srv/kho/2026/bao-cao.txt"):
        raise Miss(f"{facts['ten']} vẫn chưa đọc được /srv/kho/2026/bao-cao.txt.")
    for path in ("/srv/kho", "/srv/kho/2026", "/srv/kho/2026/bao-cao.txt", "/srv/kho/bi-mat.txt"):
        if not _stat(room, path):
            raise Miss(f"Không còn {path}. Gõ redo để làm lại.")
        owner, _, mode = _stat(room, path)
        if owner != facts["_chu"]:
            raise Miss(f"{path} đã đổi chủ thành {owner}.")
        if int(mode, 8) & 0o022:
            raise Miss(f"{path} đang có quyền {mode}, cho người khác ghi.")
    if _can(room, facts["ten"], "-r", "/srv/kho/bi-mat.txt"):
        raise Miss(f"{facts['ten']} đọc được cả /srv/kho/bi-mat.txt, tệp vốn không ai khác được đọc.")


def _listing(room, folder):
    return room.run('cd "$1" 2> /dev/null && find . -printf "%P %u:%g %m %TY-%Tm-%Td %TH:%TM %l\\n" | sort || true', folder)


def setup_chep_giu(room, rng):
    first, second = rng.sample(NAMES, 2)
    room.run('useradd "$1"; useradd "$2"', first, second)
    paths = ["a.txt", "web/b c.html", "web/.an", "kho/d.sh"]
    room.put({f"/srv/goc/{path}": f"{path}\n" for path in paths}, owner="root")
    for path in [*paths, "web", "kho"]:
        room.run('chown "$2:" -- "$1"; chmod "$3" -- "$1"; touch -d "$4 days ago" -- "$1"', f"/srv/goc/{path}", rng.choice([first, second]), rng.choice(["750", "755", "711"]) if "." not in path else rng.choice(["640", "600", "755"]), str(rng.randint(5, 300)))
    room.run("ln -s web/.an /srv/goc/link; touch -d '3 days ago' /srv/goc")
    return {"_dung": _listing(room, "/srv/goc")}


def check_chep_giu(room, facts, shell):
    if _listing(room, "/srv/goc") != facts["_dung"]:
        raise Miss("/srv/goc không còn như lúc đầu. Gõ redo để làm lại.")
    got, want = _listing(room, "/srv/luu").splitlines(), facts["_dung"].splitlines()
    if not got:
        raise Miss("Chưa có /srv/luu.")
    drift = [row for row in got if row not in want and not row.startswith(" ")]
    if len(got) != len(want):
        raise Miss(f"/srv/luu có {len(got) - 1} mục, còn /srv/goc có {len(want) - 1}.")
    if drift:
        raise Miss(f"Trong /srv/luu, mục này không giống bản gốc (tên, chủ:nhóm, quyền, giờ): {drift[0].strip()}.")


def setup_khoa_ssh(room, rng):
    room.put({".ssh/id_ed25519": "-----BEGIN OPENSSH PRIVATE KEY-----\nmau\n-----END OPENSSH PRIVATE KEY-----\n", ".ssh/id_ed25519.pub": "ssh-ed25519 AAAA mau\n"})
    room.run('chmod "$1" .ssh; chmod "$2" .ssh/id_ed25519; chmod 644 .ssh/id_ed25519.pub', rng.choice(["755", "777", "775"]), rng.choice(["644", "664", "666"]))
    return {}


def check_khoa_ssh(room, facts, shell):
    for path, want in ((".ssh", ("700",)), (".ssh/id_ed25519", ("600",)), (".ssh/id_ed25519.pub", ("644",))):
        found = _stat(room, path)
        if not found:
            raise Miss(f"Không còn {path}. Gõ redo để làm lại.")
        if found[2] not in want:
            raise Miss(f"{path} đang có quyền {found[2]}.")
