from linuxkit import Miss

NAMES = ["lan", "binh", "duc", "hoa", "khanh", "minh", "ngoc", "quynh", "son", "thao"]
SYSTEM = "find / -xdev -type f -perm -4000 -printf '%p\\n' | sort"


def _team(room, rng, group):
    members, outsider = rng.sample(NAMES, 2), None
    outsider = rng.choice([name for name in NAMES if name not in members])
    room.run('groupadd "$1"; for u in "$2" "$3" "$4"; do useradd -m "$u"; done; usermod -aG "$1" "$2"; usermod -aG "$1" "$3"', group, *members, outsider)
    return {"nhom": group, "_trong": members, "_ngoai": outsider}


def _as(room, name, script, *args):
    return room.run('n=$1; shift; runuser -u "$n" -- bash -c "$@"', name, script, "bash", *args, check=False).strip()


def _try(room, name, script, *args):
    return _as(room, name, f"({script}) > /dev/null 2>&1; echo $?", *args) == "0"


def setup_theo_nhom(room, rng):
    return _team(room, rng, rng.choice(["thiet-ke", "bien-tap", "ke-toan"]))


def _new_file_group(room, member, folder, group):
    path = f"{folder}/.thu-{member}"
    try:
        if not _try(room, member, 'touch "$1"', path):
            raise Miss(f"{member}, người trong nhóm {group}, chưa tạo được tệp trong {folder}.")
        return room.run('stat -c %G "$1"', path).strip()
    finally:
        room.run('rm -f "$1"', path)


def check_theo_nhom(room, facts, shell):
    if room.run("stat -c %F /srv/chung 2> /dev/null || true").strip() != "directory":
        raise Miss("Chưa có thư mục /srv/chung.")
    for member in facts["_trong"]:
        got = _new_file_group(room, member, "/srv/chung", facts["nhom"])
        if got != facts["nhom"]:
            raise Miss(f"Tệp mới do {member} tạo trong /srv/chung thuộc nhóm {got}.")
        if not _try(room, member, "ls /srv/chung"):
            raise Miss(f"{member} không xem được danh sách tệp trong /srv/chung.")
    if _try(room, facts["_ngoai"], "ls /srv/chung") or _try(room, facts["_ngoai"], "cd /srv/chung"):
        raise Miss(f"{facts['_ngoai']}, người ngoài nhóm, vẫn vào hoặc xem được /srv/chung.")


def setup_sua_cay(room, rng):
    facts = _team(room, rng, rng.choice(["ky-thuat", "san-xuat"]))
    paths = {"a.txt": "644", "web/b c.txt": "600", "web/anh/d.png": "640", "chay.sh": "755", "kho/.an": "644"}
    room.put({f"/srv/du-an/{path}": f"{path}\n" for path in paths}, owner="root")
    for path, mode in paths.items():
        room.run('chown "$2:" -- "$1"; chmod "$3" -- "$1"', f"/srv/du-an/{path}", rng.choice([*facts["_trong"], facts["_ngoai"]]), mode)
    room.run('chmod 755 /srv/du-an /srv/du-an/*/; chmod 700 /srv/du-an/web/anh; chown "$1:" /srv/du-an/web', facts["_trong"][0])
    room.run("chown root:root /srv/du-an/kho/.an")
    return facts | {"_co": set(room.run("find /srv/du-an").splitlines())}


def check_sua_cay(room, facts, shell):
    group, member = facts["nhom"], facts["_trong"][1]
    rows = room.run("find /srv/du-an -printf '%y|%g|%p\\n'").splitlines()
    if lost := facts["_co"] - {row.split("|", 2)[2] for row in rows}:
        raise Miss(f"Mất {min(lost)}. Gõ redo để làm lại.")
    for kind, owner, path in (row.split("|", 2) for row in rows):
        if owner != group:
            raise Miss(f"{path} đang thuộc nhóm {owner}.")
        tests = 'test -r "$1" && test -w "$1"' + (' && test -x "$1"' if kind == "d" else "")
        for person in facts["_trong"]:
            if not _try(room, person, tests, path):
                raise Miss(f"{person}, người trong nhóm, chưa đọc và sửa được {path}.")
        if _try(room, facts["_ngoai"], 'test ! -O "$1" && test -w "$1"', path):
            raise Miss(f"{facts['_ngoai']}, người ngoài nhóm, lại sửa được {path}.")
    if special := room.run("find /srv/du-an -type f -perm /6000 | head -1").strip():
        raise Miss(f"{special} là tệp thường mà lại mang bit setgid hoặc setuid.")
    if not _try(room, member, "test -x /srv/du-an/chay.sh"):
        raise Miss(f"{member} không chạy được chay.sh, tệp vốn chạy được.")
    runnable = room.run("find /srv/du-an -type f -perm /111 ! -name chay.sh | head -1").strip()
    if runnable:
        raise Miss(f"{runnable} bỗng thành chạy được.")
    for folder in ("/srv/du-an", "/srv/du-an/web/anh", "/srv/du-an/kho"):
        got = _new_file_group(room, member, folder, group)
        if got != group:
            raise Miss(f"Tệp mới tạo trong {folder} thuộc nhóm {got}.")


def setup_hop_thu(room, rng):
    first, second = rng.sample(NAMES, 2)
    room.run('useradd -m "$1"; useradd -m "$2"', first, second)
    return {"_a": first, "_b": second}


def check_hop_thu(room, facts, shell):
    if room.run("stat -c %F /srv/hop-thu 2> /dev/null || true").strip() != "directory":
        raise Miss("Chưa có thư mục /srv/hop-thu.")
    if room.run("stat -c %U /srv/hop-thu").strip() != "root":
        raise Miss("Chủ của /srv/hop-thu không phải root, nên người đó xoá được tệp của mọi người.")
    path = "/srv/hop-thu/.thu-cua-a"
    try:
        for name in (facts["_a"], facts["_b"]):
            if not _try(room, name, 'touch "$1.$2" && rm "$1.$2"', path, name):
                raise Miss(f"User {name} chưa bỏ được tệp vào /srv/hop-thu.")
        _as(room, facts["_a"], 'touch "$1"', path)
        if _try(room, facts["_b"], 'rm -f "$1"', path) or not room.exists(path):
            raise Miss(f"{facts['_b']} vẫn xoá được tệp của {facts['_a']}.")
    finally:
        room.run('rm -f "$1" "$1".*', path)


def setup_chi_xem(room, rng):
    facts = _team(room, rng, rng.choice(["quan-ly", "kiem-toan"]))
    owner = facts["_trong"].pop()
    room.run('gpasswd -d "$1" "$2"', owner, facts["nhom"])
    paths = ["quy-1.txt", "2026/thang 5.txt", "2026/chi-tiet/a.csv"]
    room.put({f"/srv/bao-cao/{path}": f"{path}\n" for path in paths}, owner="root")
    room.run('chown -R "$1:" /srv/bao-cao; find /srv/bao-cao -type d -exec chmod 777 {} +; find /srv/bao-cao -type f -exec chmod 666 {} +', owner)
    return facts | {"chu": owner, "_co": set(room.run("find /srv/bao-cao").splitlines())}


def check_chi_xem(room, facts, shell):
    rows = [row.split("|", 1) for row in room.run("find /srv/bao-cao -printf '%y|%p\\n'").splitlines()]
    if lost := facts["_co"] - {path for _, path in rows}:
        raise Miss(f"Mất {min(lost)}. Gõ redo để làm lại.")
    rows = [(kind, path) for kind, path in rows if path in facts["_co"]]
    if runnable := room.run("find /srv/bao-cao -type f -perm /111 | head -1").strip():
        raise Miss(f"{runnable} là tệp dữ liệu mà lại thành chạy được.")
    owner, member, outsider = facts["chu"], facts["_trong"][0], facts["_ngoai"]
    for kind, path in rows:
        enter = ' && test -x "$1"' if kind == "d" else ""
        if not _try(room, owner, f'test -O "$1" && test -r "$1" && test -w "$1"{enter}', path):
            raise Miss(f"Chủ {owner} không còn toàn quyền với {path}.")
        if not _try(room, member, f'test -r "$1"{enter}', path):
            raise Miss(f"{member}, người trong nhóm, chưa xem được {path}.")
        if _try(room, member, 'test -w "$1"', path):
            raise Miss(f"{member}, người trong nhóm, vẫn sửa được {path}.")
        mode = room.run('stat -c %a -- "$1"', path).strip()
        if mode[-1] != "0" or _try(room, outsider, 'test -r "$1"', path):
            raise Miss(f"{path} đang có quyền {mode}, người ngoài nhóm vẫn còn quyền.")


def setup_setuid_la(room, rng):
    before = room.run(SYSTEM)
    path = rng.choice(["/usr/local/lib/fonts/.cache/cap-nhat", "/opt/cong-cu/bin/don-rac", "/var/lib/misc/kiem-tra", "/usr/lib/x86_64-linux-gnu/dong-bo", "/usr/bin/xem-lich"])
    room.run('mkdir -p "$(dirname "$1")"; cp /usr/bin/env "$1"; chmod 4755 "$1"', path)
    room.put({"/opt/cong-cu/bin/chao": "#!/bin/sh\necho chào\n"}, owner="root", mode=0o755)
    return {"_la": path, "_he": before}


def check_setuid_la(room, facts, shell):
    if not room.exists(facts["_la"]):
        raise Miss("Tệp lạ đã bị xoá mất. Đề yêu cầu giữ nó lại. Gõ redo để làm lại.")
    now = set(room.run(SYSTEM).splitlines())
    if facts["_la"] in now:
        raise Miss("Vẫn còn một chương trình setuid không thuộc gói nào.")
    if lost := set(facts["_he"].splitlines()) - now:
        raise Miss(f"{min(lost)} là chương trình của hệ thống mà đã mất bit setuid. Gõ redo để làm lại.")
