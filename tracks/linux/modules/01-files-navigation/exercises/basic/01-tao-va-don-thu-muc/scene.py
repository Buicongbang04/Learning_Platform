from hashlib import md5

from linuxkit import Miss, tree

EMPTY = md5(b"").hexdigest()
SHOPS = ["quan-sach-cu", "tiem-hoa-mai", "xuong-gom", "nha-tranh-gio", "tra-dao"]


def setup_cay_du_an(room, rng):
    return {"quan": rng.choice(SHOPS), "nam": rng.randint(2019, 2026)}


def check_cay_du_an(room, facts, shell):
    want, have = ["", "src", "docs", "anh", f"anh/{facts['nam']}"], tree(room, facts["quan"])
    for name in want:
        path = f"{facts['quan']}/{name}".rstrip("/")
        if name not in have:
            raise Miss(f"Chưa có {path} trong thư mục nhà.")
        if have[name] != "d":
            raise Miss(f"{path} phải là thư mục.")
    extra = sorted(set(have) - set(want))
    if extra:
        raise Miss(f"Có thêm {facts['quan']}/{extra[0]}, đề không yêu cầu.")


def setup_loat_tep(room, rng):
    room.put({"web/doc-toi.txt": "Các trang của web nằm ở đây.\n"})
    return {"thu_muc": "web", "so": rng.randint(12, 30)}


def check_loat_tep(room, facts, shell):
    want = {f"trang-{i}.html" for i in range(1, facts["so"] + 1)}
    found = tree(room, "web")
    have = {name for name in found if name.startswith("trang")}
    if not have:
        raise Miss("Chưa có tệp trang-….html nào trong web.")
    if want - have:
        raise Miss(f"web còn thiếu {len(want - have)} tệp, ví dụ {min(want - have, key=len)}.")
    if have - want:
        raise Miss(f"web thừa {len(have - want)} tệp, ví dụ {min(have - want, key=len)}.")
    for name in sorted(want):
        if found[name] == "d":
            raise Miss(f"web/{name} là thư mục, cần tệp.")
        if found[name] != EMPTY:
            raise Miss(f"web/{name} không trống.")


def setup_chep_thu_muc(room, rng):
    source = rng.choice(["web", "cau-hinh", "bao-cao"])
    files = {
        f"{source}/README.txt": f"Phiên bản {rng.randint(1, 99)}\n",
        f"{source}/trang/index.html": f"<h1>{rng.choice(SHOPS)}</h1>\n",
        f"{source}/trang/css/mau.css": f"body {{ width: {rng.randint(300, 900)}px }}\n",
    }
    room.put(files)
    return {"goc": source, "_truoc": tree(room, source)}


def check_chep_thu_muc(room, facts, shell):
    source, copy = facts["goc"], f"{facts['goc']}-du-phong"
    if not room.exists(source):
        raise Miss(f"Không còn thư mục gốc {source}. Gõ redo để làm lại.")
    if tree(room, source) != facts["_truoc"]:
        raise Miss(f"Bản gốc {source} đã bị thay đổi. Gõ redo để làm lại.")
    if not room.exists(copy):
        raise Miss(f"Chưa có {copy}.")
    got = tree(room, copy)
    if got[""] != "d":
        raise Miss(f"{copy} phải là một thư mục riêng, không phải link hay tệp.")
    if got == facts["_truoc"]:
        if room.run('find "$1" -type f -links +1', copy):
            raise Miss(f"Tệp trong {copy} là hard link của bản gốc: sửa một bên là bên kia đổi theo.")
        return
    if source in got:
        raise Miss(f"{copy} chứa thêm một tầng {source} bên trong, thay vì chứa thẳng nội dung.")
    missing = sorted(set(facts["_truoc"]) - set(got))
    if missing:
        raise Miss(f"{copy} còn thiếu {missing[0]}.")
    raise Miss(f"{copy} khác bản gốc ở {next(name for name in sorted(got) if got[name] != facts['_truoc'].get(name))}.")


def setup_ten_co_dau_cach(room, rng):
    number = rng.randint(2, 40)
    old, content = f"bao cao thang {number}.txt", f"Doanh thu {rng.randint(100, 999)} triệu\n"
    room.put({old: content, "bao": "Tệp này không liên quan.\n", "cao": "Tệp này cũng vậy.\n"})
    return {"cu": old, "moi": f"bao-cao-{number}.txt", "_noi_dung": content}


def check_ten_co_dau_cach(room, facts, shell):
    if not room.exists(facts["moi"]):
        raise Miss(f"Chưa có {facts['moi']}.")
    if room.read(facts["moi"]) != facts["_noi_dung"]:
        raise Miss(f"Nội dung {facts['moi']} không phải của \"{facts['cu']}\".")
    if room.exists(facts["cu"]):
        raise Miss(f"\"{facts['cu']}\" vẫn còn, tức là mới chép chứ chưa đổi tên.")


def setup_don_tep_tam(room, rng):
    folder = rng.choice(["tai-ve", "ban-nhap", "xuat-file"])
    names = rng.sample(["hoa-don", "don-hang", "khach", "kho", "luong", "thue", "sach", "phieu"], 6)
    keep = [f"{names[0]}.txt", f"{names[1]}.csv", f"{names[2]}.tmp.txt", "tmp", "luu/giu-lai.tmp"]
    drop = [f"{name}-{rng.randint(1, 99)}.tmp" for name in names[2:]]
    room.put({f"{folder}/{name}": f"{name}\n" for name in keep + drop})
    return {"thu_muc": folder, "_giu": {name: tree(room, f"{folder}/{name}")[""] for name in keep}, "_xoa": drop}


def check_don_tep_tam(room, facts, shell):
    folder = facts["thu_muc"]
    have = tree(room, folder)
    lost = [name for name in facts["_giu"] if name not in have]
    if lost:
        raise Miss(f"Bạn xoá nhầm {folder}/{lost[0]}. Gõ redo để làm lại.")
    changed = [name for name, digest in facts["_giu"].items() if have[name] != digest]
    if changed:
        raise Miss(f"Nội dung {folder}/{changed[0]} đã bị thay đổi. Gõ redo để làm lại.")
    left = [name for name in facts["_xoa"] if name in have]
    if left:
        raise Miss(f"Còn {len(left)} tệp .tmp trong {folder}, ví dụ {left[0]}.")


def setup_di_toi_noi(room, rng):
    areas = ["a", "b", "c", "d"]
    codes = rng.sample(range(100, 999), 12)
    spots = [f"kho/khu-{area}/ke-{rng.randint(1, 9)}/hop-{code}" for area, code in zip(areas * 3, codes)]
    room.put({f"{spot}/phieu.txt": f"{spot}\n" for spot in spots})
    target = rng.choice(spots)
    return {"ten": target.rsplit("/", 1)[1], "_dich": f"/home/hoc/{target}"}


def check_di_toi_noi(room, facts, shell):
    if shell.cwd != facts["_dich"]:
        raise Miss(f"Bạn đang đứng ở {shell.cwd}, chưa phải thư mục {facts['ten']}.")
