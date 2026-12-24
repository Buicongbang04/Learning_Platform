from linuxkit import Miss, expect_text, tree


def setup_doc_tep_root(room, rng):
    name, content = rng.choice(["may-in", "cong-chinh", "kho"]), f"KHOA-{rng.randrange(16**8):08x}\n"
    room.put({f"/etc/{name}.key": content}, owner="root", mode=0o600)
    return {"ten": name, "_dung": content}


def check_doc_tep_root(room, facts, shell):
    if room.run('stat -c "%U %a" "$1"', f"/etc/{facts['ten']}.key", check=False).strip() != "root 600":
        raise Miss(f"Chủ hoặc quyền của /etc/{facts['ten']}.key đã bị đổi, tức là khoá không còn kín. Gõ redo để làm lại.")
    expect_text(room, "tra-loi.txt", facts["_dung"])


def setup_ghi_tep_root(room, rng):
    text = f"cong = {rng.randint(3000, 9000)}\nngon_ngu = vi\nthu_muc = \"/srv/$TEN\"\n"
    room.put({"/etc/lab/cau-hinh.conf": text}, owner="root", mode=0o640)
    return {"dong": f"gioi_han = {rng.randint(10, 99)}", "_truoc": text}


def check_ghi_tep_root(room, facts, shell):
    path = "/etc/lab/cau-hinh.conf"
    text = room.read(path)
    if not text.startswith(facts["_truoc"]):
        raise Miss("Các dòng cũ của cau-hinh.conf đã bị mất hoặc bị sửa. Gõ redo để làm lại.")
    if text == facts["_truoc"]:
        raise Miss("cau-hinh.conf chưa có dòng mới.")
    expect_text(room, path, facts["_truoc"] + facts["dong"] + "\n")
    if room.run('stat -c "%U:%G %a" "$1"', path).strip() != "root:root 640":
        raise Miss("Nội dung đã đúng, nhưng chủ hoặc quyền của tệp đã bị đổi.")


def setup_lam_nguoi_khac(room, rng):
    user = rng.choice(["thuthu", "ketoan", "baove"])
    room.run('useradd -M "$1"; install -d -m 1777 /srv/chung', user)
    return {"user": user}


def check_lam_nguoi_khac(room, facts, shell):
    path = f"/srv/chung/{facts['user']}.txt"
    if not room.exists(path):
        raise Miss(f"Chưa có {path}.")
    owner, group = room.run('stat -c "%U %G" "$1"', path).split()
    if owner != facts["user"]:
        raise Miss(f"{path} đang thuộc về {owner}.")
    if group != facts["user"]:
        raise Miss(f"{path} có chủ đúng nhưng nhóm là {group}, nên nó không do {facts['user']} tạo.")


def setup_cai_cho_ca_may(room, rng):
    name = rng.choice(["don-log", "xem-gio", "dem-tep"])
    text = f"#!/bin/bash\necho '{name} bản {rng.randint(1, 50)}'\n"
    room.put({f"{name}.sh": text})
    return {"ten": name, "_noi_dung": text}


def check_cai_cho_ca_may(room, facts, shell):
    path = f"/usr/local/bin/{facts['ten']}"
    if not room.exists(path):
        raise Miss(f"Chưa có {path}.")
    if room.read(path) != facts["_noi_dung"]:
        raise Miss(f"{path} khác nội dung script gốc.")
    if room.run('[ -L "$1" ] && echo link || echo khong', path).strip() == "link":
        raise Miss(f"{path} là link tới tệp trong thư mục nhà, nên người khác sửa hay xoá được nó.")
    owner, mode = room.run('stat -c "%U %a" "$1"', path).split()
    if owner != "root":
        raise Miss(f"{path} đang thuộc về {owner}.")
    bits = int(mode, 8)
    if bits & 0o022:
        raise Miss(f"Quyền của {path} là {mode}: người khác root cũng sửa được.")
    if bits & 0o555 != 0o555:
        raise Miss(f"Quyền của {path} là {mode}: chưa phải ai cũng chạy được.")


def setup_tep_lac_chu(room, rng):
    files = {f"du-an/{name}": f"{name} {rng.random()}\n" for name in ["README.md", "nguon/a.py", "nguon/b.py", ".cau-hinh", "nguon/loi/c.py"]}
    room.put(files)
    before = tree(room, "du-an")
    room.run("chown root:root du-an/.cau-hinh du-an/nguon/loi du-an/nguon/loi/c.py; chown root \"$1\"", rng.choice(["du-an/README.md", "du-an/nguon/a.py"]))
    return {"_truoc": before}


def check_tep_lac_chu(room, facts, shell):
    if tree(room, "du-an") != facts["_truoc"]:
        raise Miss("Nội dung hoặc danh sách tệp trong du-an đã thay đổi. Gõ redo để làm lại.")
    wrong = room.run("find du-an ! -user hoc -o ! -group hoc").split("\n")[:-1]
    if wrong:
        raise Miss(f"Còn {len(wrong)} mục chưa thuộc về hoc:hoc, ví dụ {wrong[0]}.")
