from linuxkit import Miss, tree

IMPORT = """#!/bin/bash
if [ $# -eq 0 ]; then echo "nhap-kho: cần ít nhất một mã" >&2; exit 1; fi
if [ $# -gt 5 ]; then echo "nhap-kho: quá nhiều mã ($#), tối đa 5" >&2; exit 1; fi
printf '%s\\n' "$@" >> ~/.da-nhap
echo "Đã nhập: $*"
"""


def _kept(room, folder, want):
    have = tree(room, folder)
    lost = sorted(set(want) - set(have))
    if lost:
        raise Miss(f"Mất {folder}/{lost[0]!r}. Gõ redo để làm lại.".replace("/'", "/").replace("'.", "."))
    if any(have[name] != want[name] for name in want):
        raise Miss(f"Có tệp trong {folder} bị đổi nội dung. Gõ redo để làm lại.")
    return sorted(set(have) - set(want))


def setup_xoa_rai_rac(room, rng):
    keep = {"index.html": "a", "css/mau.css": "b", "js/chinh.js": "c", "js/backup.js": "d", "ghi chu.bak.txt": "e", "sao luu/bak": "f"}
    room.put({f"web/{name}": f"{text}\n" for name, text in keep.items()})
    room.run("mkdir -p web/cu.bak web/js/a/b && touch web/cu.bak/giu.txt", user="hoc")
    before = tree(room, "web")
    drop = ["index.html.bak", "css/mau cu.bak", "js/a/b/c.bak", "cu.bak/xoa di.bak", f"sao luu/ban {rng.randint(1, 99)}.bak", ".an.bak"]
    room.put({f"web/{name}": "rác\n" for name in drop})
    return {"_giu": before}


def check_xoa_rai_rac(room, facts, shell):
    left = _kept(room, "web", facts["_giu"])
    rest = [name for name in left if name.endswith(".bak")]
    if rest:
        raise Miss(f"Còn {len(rest)} tệp .bak, ví dụ web/{rest[0]}.")
    if left:
        raise Miss(f"Trong web có thêm {left[0]}, lúc đầu không có.")


def setup_gom_ve(room, rng):
    names = [f"IMG_{n}.jpg" for n in rng.sample(range(100, 999), 9)] + [f"chieu bien {rng.randint(1, 99)}.jpg", f"nha  ba {rng.randint(1, 99)}.jpg"]
    files = {f"may-anh/{rng.choice(['DCIM/100', 'DCIM/101', 'the nho/cu', 'xuat'])}/{name}": f"{name} {rng.random()}\n" for name in names}
    room.put(files | {"may-anh/DCIM/100/phim.mov": "phim\n", "may-anh/doc.jpg.txt": "chữ\n"})
    room.run("mkdir album", user="hoc")
    before = tree(room, "may-anh")
    return {"_goc": before, "_dung": {path.rsplit("/", 1)[1]: before[path.removeprefix("may-anh/")] for path in files}}


def check_gom_ve(room, facts, shell):
    _kept(room, "may-anh", facts["_goc"])
    have = {name: value for name, value in tree(room, "album").items() if name}
    missing, extra = sorted(set(facts["_dung"]) - set(have)), sorted(set(have) - set(facts["_dung"]))
    if missing:
        raise Miss(f"album còn thiếu {len(missing)} ảnh, ví dụ \"{missing[0]}\".")
    if extra:
        raise Miss(f"album có thừa \"{extra[0]}\".")
    if have != facts["_dung"]:
        raise Miss("album có ảnh không giống bản gốc.")


def setup_ten_quai(room, rng):
    keep = ["quan trong.txt", "a", "b.txt", f"so {rng.randint(1, 9)}", "tmp", "it's.txt"]
    room.put({f"rac/{name}": f"{name}\n" for name in keep})
    before = tree(room, "rac")
    drop = ["a b.tmp", "it's.tmp", 'co "nhay".tmp', "hai\ndong.tmp", "quan trong.txt .tmp", f"sau/xa/{rng.randint(1, 99)}  .tmp", "-rf.tmp"]
    room.put({f"rac/{name}": "rác\n" for name in drop})
    return {"_giu": before}


def check_ten_quai(room, facts, shell):
    left = [name for name in _kept(room, "rac", facts["_giu"]) if name.endswith(".tmp")]
    if left:
        raise Miss(f"Còn {len(left)} tệp .tmp trong rac.")


def setup_tim_chu(room, rng):
    word = rng.choice(["cong_cu = 8080", "che_do = thu", "mat_khau"])
    folders = ["cau-hinh", "cau-hinh/web", "cau-hinh/du lieu", "cau-hinh/a/b"]
    want, files = set(), {}
    for index in range(16):
        path = f"{folders[2] if index == 5 else rng.choice(folders)}/{rng.choice(['chinh', 'phu', 'mau'])}-{index}.{'conf' if index % 4 else 'txt'}"
        hit = index % 3 == 0 or index == 5
        files[path] = f"ten = {index}\n" + (f"{word}\n" if hit else "che_do_khac = 1\n") + "het = co\n"
        if hit and path.endswith(".conf"):
            want.add(path)
    room.put(files)
    return {"chu": word, "_dung": want}


def check_tim_chu(room, facts, shell):
    got = {line.removeprefix("./").removeprefix("/home/hoc/") for line in room.read("ds.txt").split("\n") if line}
    got = {line if line.startswith("cau-hinh/") else f"cau-hinh/{line}" for line in got}
    if not got:
        raise Miss("ds.txt đang trống.")
    if got - facts["_dung"]:
        raise Miss(f"ds.txt có dòng không đúng: {min(got - facts['_dung'])!r}.")
    if facts["_dung"] - got:
        raise Miss(f"ds.txt còn thiếu {len(facts['_dung'] - got)} tệp.")


def setup_moi_lan_mot_it(room, rng):
    codes = [f"SP{n}" for n in rng.sample(range(1000, 9999), rng.randint(23, 48))]
    room.put({"/usr/local/bin/nhap-kho": IMPORT}, owner="root", mode=0o755)
    room.put({"ma.txt": "".join(f"{code}\n" for code in codes)})
    return {"so": len(codes), "_dung": codes}


def check_moi_lan_mot_it(room, facts, shell):
    if not room.exists(".da-nhap"):
        raise Miss("Chưa mã nào được nhập.")
    got = room.read(".da-nhap").split()
    if len(got) != len(facts["_dung"]):
        raise Miss(f"Đã nhập {len(got)} mã trên {len(facts['_dung'])}. Nếu nhập thừa, gõ redo để làm lại.")
    if got != facts["_dung"]:
        raise Miss("Nhập đủ mã nhưng sai thứ tự. Gõ redo để làm lại.")


def setup_sua_quyen(room, rng):
    room.put({f"trang/{name}": "x\n" for name in ["index.html", "css/mau.css", "anh/bia 1.png", "anh/lon/2.png", ".htaccess"]})
    room.run("chmod 600 trang/index.html trang/.htaccess; chmod 777 'trang/anh/bia 1.png' trang/css; chmod 700 trang/anh trang/anh/lon trang; chmod 640 trang/css/mau.css", user="hoc")
    return {}


def check_sua_quyen(room, facts, shell):
    if len(tree(room, "trang")) != 9:
        raise Miss("Trong trang bị thêm hoặc mất tệp. Gõ redo để làm lại.")
    for kind, name, mode in (("d", "Thư mục", "755"), ("f", "Tệp", "644")):
        wrong = room.run(f"find trang -type {kind} ! -perm {mode} -printf '%p đang là %m\\n' | sort | head -1").strip()
        if wrong:
            raise Miss(f"{name} {wrong}.")
