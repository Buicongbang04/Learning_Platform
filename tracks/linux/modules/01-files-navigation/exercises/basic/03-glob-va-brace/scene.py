from linuxkit import Miss, tree

WORDS = ["bien", "nui", "song", "cho", "pho", "cau", "vuon", "ruong", "dao", "thuyen"]


def _exact(room, folder, want):
    found = tree(room, folder)
    links = sorted(name for name, value in found.items() if value.startswith("->"))
    if links:
        raise Miss(f"{folder}/{links[0]} là soft link, không phải tệp thật.")
    have = set(found) - {""}
    if want - have:
        raise Miss(f"{folder} còn thiếu {len(want - have)} tệp, ví dụ {min(want - have)}.")
    if have - want:
        raise Miss(f"{folder} thừa {len(have - want)} tệp, ví dụ {min(have - want)}.")


def setup_hai_duoi(room, rng):
    words = rng.sample(WORDS, 9)
    good = {f"{word}.jpg" for word in words[:3]} | {f"{word}.png" for word in words[3:5]}
    bad = {f"{words[5]}.gif", f"{words[6]}.jpg.bak", f"{words[7]}-png.txt", f"{words[8]}.jpgx"}
    room.put({f"anh/{name}": f"{name}\n" for name in good | bad})
    room.run("mkdir web", user="hoc")
    return {"_dung": good, "_tat_ca": good | bad}


def check_hai_duoi(room, facts, shell):
    _exact(room, "web", facts["_dung"])
    _exact(room, "anh", facts["_tat_ca"])


def setup_mot_chu_so(room, rng):
    last = rng.randint(14, 40)
    room.put({f"bao-cao/tuan-{i}.txt": f"Tuần {i}\n" for i in range(1, last + 1)})
    room.run("mkdir dau-nam", user="hoc")
    return {"so": last}


def check_mot_chu_so(room, facts, shell):
    _exact(room, "dau-nam", {f"tuan-{i}.txt" for i in range(1, 10)})
    _exact(room, "bao-cao", {f"tuan-{i}.txt" for i in range(10, facts["so"] + 1)})


def setup_bat_dau_bang_so(room, rng):
    words = rng.sample(WORDS, 8)
    drop = {f"{rng.randint(1, 999)}-{word}.txt" for word in words[:4]}
    keep = {f"{word}-{rng.randint(1, 999)}.txt" for word in words[4:7]} | {f"{words[7]}.txt"}
    room.put({f"nhap/{name}": "nháp\n" for name in drop | keep})
    return {"_giu": keep}


def check_bat_dau_bang_so(room, facts, shell):
    lost = facts["_giu"] - set(tree(room, "nhap"))
    if lost:
        raise Miss(f"Bạn xoá nhầm nhap/{min(lost)}. Gõ redo để làm lại.")
    _exact(room, "nhap", facts["_giu"])


def setup_tru_ra(room, rng):
    letter = rng.choice("tkmh")
    stay = {f"{letter}{word}-{rng.randint(1, 99)}" for word in rng.sample(WORDS, 3)}
    leave = {f"{other}{word}-{rng.randint(1, 99)}" for other in "tkmhbc" if other != letter for word in rng.sample(WORDS, 1)}
    room.put({f"hop-thu/{name}": "thư\n" for name in stay | leave})
    room.run("mkdir khac", user="hoc")
    return {"chu": letter, "_o_lai": stay, "_di": leave}


def check_tru_ra(room, facts, shell):
    _exact(room, "khac", facts["_di"])
    _exact(room, "hop-thu", facts["_o_lai"])


def setup_ban_sao_nhanh(room, rng):
    path = f"web/cau-hinh/moi-truong/{rng.choice(['that', 'thu'])}/may-chu-{rng.randint(10, 99)}.conf"
    room.put({path: f"port = {rng.randint(3000, 9000)}\n"})
    return {"tep": path, "_truoc": room.read(path)}


def check_ban_sao_nhanh(room, facts, shell):
    copy = f"{facts['tep']}.bak"
    if not room.exists(copy):
        raise Miss(f"Chưa có {copy}.")
    if room.read(copy) != facts["_truoc"]:
        raise Miss(f"{copy} khác bản gốc.")
    if not room.exists(facts["tep"]):
        raise Miss(f"{facts['tep']} không còn: bạn đã đổi tên thay vì chép.")


def setup_ten_la_dau_sao(room, rng):
    keep = {f"{word}.txt" for word in rng.sample(WORDS, 5)} | {"**", "a*b"}
    room.put({f"la/{name}": "giữ\n" for name in keep} | {"la/*": "xoá\n"})
    return {"_giu": keep}


def check_ten_la_dau_sao(room, facts, shell):
    lost = facts["_giu"] - set(tree(room, "la"))
    if lost:
        raise Miss(f"Bạn xoá nhầm {len(lost)} tệp, ví dụ {min(lost)}. Gõ redo để làm lại.")
    if room.exists("la/*"):
        raise Miss("Tệp tên * vẫn còn trong la.")
