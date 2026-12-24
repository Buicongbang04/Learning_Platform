from linuxkit import Miss

NAMES = ["lan", "binh", "duc", "hoa", "khanh", "minh", "ngoc", "quynh", "son", "thao"]


def _users(room, *names):
    for name in names:
        room.run('useradd -m -s /bin/bash "$1"', name)


def _account(room, name):
    row = room.run('getent passwd "$1" || true', name).strip()
    if not row:
        raise Miss(f"Không có user {name}.")
    return row.split(":")


def _groups(room, name):
    return set(room.run('id -nG "$1"', name).split())


def setup_tao_user(room, rng):
    return {"ten": rng.choice(NAMES)}


def check_tao_user(room, facts, shell):
    name = facts["ten"]
    row = _account(room, name)
    if row[5] != f"/home/{name}":
        raise Miss(f"Thư mục nhà của {name} được ghi là {row[5]}.")
    if row[6] not in ("/bin/bash", "/usr/bin/bash"):
        raise Miss(f"Shell của {name} là {row[6] or '/bin/sh (mặc định)'}.")
    if room.run('stat -c %U "/home/$1" 2> /dev/null || true', name).strip() != name:
        raise Miss(f"Chưa có thư mục /home/{name} thuộc về {name}.")


def setup_tao_nhom(room, rng):
    first, second = rng.sample(NAMES, 2)
    _users(room, first, second)
    return {"nhom": rng.choice(["kho", "ke-toan", "bien-tap"]), "a": first, "b": second}


def check_tao_nhom(room, facts, shell):
    if not room.run('getent group "$1" || true', facts["nhom"]):
        raise Miss(f"Chưa có nhóm {facts['nhom']}.")
    for name in (facts["a"], facts["b"]):
        if facts["nhom"] not in _groups(room, name):
            raise Miss(f"{name} chưa thuộc nhóm {facts['nhom']}.")
        if name not in _groups(room, name):
            raise Miss(f"{name} không còn thuộc nhóm riêng của mình: nhóm chính đã bị thay.")


def setup_them_nhom(room, rng):
    name = rng.choice(NAMES)
    _users(room, name)
    room.run('for g in kho ban-hang in-an thiet-ke; do groupadd $g; done')
    have = rng.sample(["kho", "ban-hang", "in-an"], 2)
    room.run('usermod -aG "$1" "$2"', ",".join(have), name)
    return {"ten": name, "nhom": "thiet-ke", "_co": {name, *have}}


def check_them_nhom(room, facts, shell):
    _account(room, facts["ten"])
    have = _groups(room, facts["ten"])
    if lost := sorted(facts["_co"] - have):
        raise Miss(f"{facts['ten']} không còn thuộc nhóm {lost[0]}. Gõ redo để làm lại, hoặc thêm lại nhóm đó.")
    if facts["nhom"] not in have:
        raise Miss(f"{facts['ten']} chưa thuộc nhóm {facts['nhom']}.")


def setup_khoa(room, rng):
    name = rng.choice(NAMES)
    _users(room, name)
    room.run('echo "$1:mat-khau-$2" | chpasswd', name, str(rng.randint(1000, 9999)))
    return {"ten": name}


def check_khoa(room, facts, shell):
    _account(room, facts["ten"])
    if not room.exists(f"/home/{facts['ten']}"):
        raise Miss(f"Thư mục nhà của {facts['ten']} đã mất. Gõ redo để làm lại.")
    if room.run('passwd -S "$1"', facts["ten"]).split()[1] != "L":
        raise Miss(f"Mật khẩu của {facts['ten']} chưa bị khoá.")


def setup_dang_nhap_duoc(room, rng):
    names = rng.sample(NAMES, 8)
    for name in names[:4]:
        room.run('useradd -s "$2" "$1"', name, rng.choice(["/bin/bash", "/bin/sh"]))
    room.run('useradd -s /usr/sbin/nologin "$1"; useradd -s /bin/false "$2"; useradd -s /sbin/nologin "$3"', *names[4:7])
    room.run('useradd -r -s /bin/bash "$1"', names[7])
    return {"_dung": {"hoc", *names[:4]}}


def check_dang_nhap_duoc(room, facts, shell):
    got = [line.strip() for line in room.read("ds.txt").splitlines() if line.strip()]
    if extra := sorted(set(got) - facts["_dung"]):
        raise Miss(f"ds.txt có dòng không đúng: {extra[0]!r}.")
    if missing := facts["_dung"] - set(got):
        raise Miss(f"ds.txt còn thiếu {len(missing)} tài khoản.")
    if len(got) != len(set(got)):
        raise Miss("ds.txt có dòng lặp lại.")


def setup_ban_giao(room, rng):
    old, new, other = rng.sample(NAMES, 3)
    _users(room, old, new, other)
    files = {f"/srv/du-an/{folder}tep {n}.txt": rng.choice([old, old, other]) for n, folder in enumerate(["", "web/", "web/anh/", "kho/", "kho/", "", "web/", "kho/cu/"])}
    files["/srv/du-an/tep 0.txt"], files["/srv/du-an/kho/tep 3.txt"] = old, other
    for path, owner in files.items():
        room.put({path: f"{path}\n"}, owner="root")
        room.run('chown "$2:" -- "$1"', path, owner)
    room.run('chown "$1:" /srv/du-an/web; chown "$2:" /srv/du-an/kho', old, other)
    owners = {**files, "/srv/du-an/web": old, "/srv/du-an/kho": other}
    return {"cu": old, "moi": new, "_dung": {path: new if owner == old else owner for path, owner in owners.items()}}


def check_ban_giao(room, facts, shell):
    for path, want in facts["_dung"].items():
        owner = room.run('stat -c %U -- "$1" 2> /dev/null || true', path).strip()
        if not owner:
            raise Miss(f"Mất {path}. Gõ redo để làm lại.")
        if owner != want:
            raise Miss(f"{path} đang thuộc về {'một UID không còn tên' if owner == 'UNKNOWN' else owner}.")
    if room.run('getent passwd "$1" || true', facts["cu"]):
        raise Miss(f"Vẫn còn user {facts['cu']}.")
    if room.exists(f"/home/{facts['cu']}"):
        raise Miss(f"Vẫn còn thư mục /home/{facts['cu']}.")
