from linuxkit import Miss, expect_text, tree


def _files(rng, folder, count=12):
    names = ["README.md", "web/index.html", "web/anh/bia 1.png", "web/anh/bia 2.png", ".cau-hinh", "app/chinh.py", "app/phu.py"]
    names += [f"tai-lieu/chuong-{i}.txt" for i in range(1, count - 5)]
    return {f"{folder}/{name}": f"{name} {rng.random()}\n" * rng.randint(1, 40) for name in names}


def _unpack(room, archive, flags="xf"):
    """Mở gói vào một chỗ riêng, trả về cây tệp bên trong."""
    if not room.exists(archive):
        raise Miss(f"Chưa có {archive}.")
    room.run("rm -rf /run/mo; mkdir /run/mo")
    out = room.run(f'tar {flags} "$1" -C /run/mo 2>&1; echo "ma=$?"', f"/home/hoc/{archive}")
    if not out.endswith("ma=0\n"):
        raise Miss(f"{archive} không mở được bằng tar.")
    return tree(room, "/run/mo")


def _kind(room, path):
    return room.run('file -b -- "$1"', path).split()[0]


def _inside(got, want, archive):
    missing, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want) - {""})
    if missing:
        raise Miss(f"{archive} thiếu {missing[0]}" + (f", mà có {extra[0]}." if extra else "."))
    if extra:
        raise Miss(f"{archive} có thừa {extra[0]}.")
    changed = [name for name in want if name and got[name] != want[name]]
    if changed:
        raise Miss(f"{changed[0]} trong {archive} khác bản gốc.")


def _pack(room, archive, folder, option="z"):
    room.run(f'tar c{option}f "$1" "$2" && rm -r "$2"', archive, folder, user="hoc")


def setup_dong_goi(room, rng):
    name = rng.choice(["quan-sach", "luan-van", "anh-cuoi"])
    room.put(_files(rng, name))
    return {"ten": name, "_truoc": {f"{name}/{path}".rstrip("/"): value for path, value in tree(room, name).items()}}


def check_dong_goi(room, facts, shell):
    archive = f"{facts['ten']}.tar.gz"
    got = _unpack(room, archive)
    if _kind(room, archive) != "gzip":
        raise Miss(f"{archive} chưa được nén gzip, chỉ mang tên .gz.")
    _inside(got, facts["_truoc"], archive)


def setup_xem_truoc(room, rng):
    count = rng.randint(15, 40)
    files = {f"la/{rng.choice(['a', 'b/c', 'd'])}/tep-{i}.txt": "x\n" for i in range(count)}
    files |= {f"la/khac/anh-{i}.txt.png": "x\n" for i in range(rng.randint(3, 9))}
    room.put(files)
    _pack(room, "la.tar.gz", "la")
    return {"_dung": count}


def check_xem_truoc(room, facts, shell):
    if room.exists("la"):
        raise Miss("Gói đã bị mở ra thư mục nhà (có thư mục la). Xoá nó đi rồi check lại.")
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_mo_dung_cho(room, rng):
    archive, option = rng.choice([("hang.tar.gz", "z"), ("hang.tar.xz", "J"), ("hang.tar", "")])
    room.put(_files(rng, "hang") | {"dich/co-san.txt": "giữ\n"})
    before = {f"hang/{path}".rstrip("/"): value for path, value in tree(room, "hang").items()}
    _pack(room, archive, "hang", option)
    return {"goi": archive, "_dung": before | {"": "d", "co-san.txt": tree(room, "dich")["co-san.txt"]}}


def check_mo_dung_cho(room, facts, shell):
    if room.exists("hang"):
        raise Miss("Thư mục hang đang nằm ở thư mục nhà.")
    _inside(tree(room, "dich"), facts["_dung"], "dich")


def setup_lay_mot_tep(room, rng):
    files = _files(rng, "du-an")
    room.put(files)
    path = rng.choice(["du-an/web/index.html", "du-an/app/chinh.py", "du-an/tai-lieu/chuong-3.txt"])
    digest = tree(room, path)[""]
    _pack(room, "sao-luu.tar.gz", "du-an")
    return {"tep": path, "_dung": digest}


def check_lay_mot_tep(room, facts, shell):
    if not room.exists(facts["tep"]):
        raise Miss(f"Chưa có {facts['tep']} trong thư mục nhà.")
    if tree(room, facts["tep"])[""] != facts["_dung"]:
        raise Miss(f"{facts['tep']} khác bản trong gói.")
    others = [name for name, value in tree(room, "du-an").items() if value != "d" and f"du-an/{name}" != facts["tep"]]
    if others:
        raise Miss(f"Có {len(others)} tệp khác cũng bị mở ra, ví dụ du-an/{min(others)}.")


def setup_bo_qua(room, rng):
    room.put(_files(rng, "du-an"))
    want = {f"du-an/{path}".rstrip("/"): value for path, value in tree(room, "du-an").items()}
    room.put(
        {
            "du-an/node_modules/a/index.js": "x\n",
            "du-an/app/node_modules/b/index.js": "x\n",
            "du-an/loi.log": "x\n",
            "du-an/web/anh/truy-cap.log": "x\n",
        }
    )
    return {"_dung": want, "_truoc": tree(room, "du-an")}


def check_bo_qua(room, facts, shell):
    got = _unpack(room, "gon.tar.xz")
    if _kind(room, "gon.tar.xz") != "XZ":
        raise Miss("gon.tar.xz chưa được nén xz, chỉ mang tên .xz.")
    _inside(got, facts["_dung"], "gon.tar.xz")
    if tree(room, "du-an") != facts["_truoc"]:
        raise Miss("Gói đúng rồi, nhưng thư mục du-an không còn nguyên như lúc đầu. Đề chỉ yêu cầu bỏ khỏi gói. Gõ redo để làm lại.")


def setup_nen_tung_tep(room, rng):
    texts = {f"ngay-{day:02}.log": f"dòng {rng.random()}\n" * rng.randint(20, 200) for day in rng.sample(range(1, 31), 5)}
    room.put({f"nhat-ky/{name}": text for name, text in texts.items()} | {"nhat-ky/doc-toi.txt": "Nhật ký theo ngày\n"})
    return {"_ten": sorted(texts), "_goc": {name: tree(room, f"nhat-ky/{name}")[""] for name in texts}}


def check_nen_tung_tep(room, facts, shell):
    have = set(tree(room, "nhat-ky")) - {""}
    want = {f"{name}.gz" for name in facts["_ten"]} | {"doc-toi.txt"}
    raw = sorted(have & set(facts["_ten"]))
    if raw:
        raise Miss(f"nhat-ky vẫn còn bản chưa nén {raw[0]}.")
    if have != want:
        raise Miss(f"nhat-ky không đúng danh sách tệp: {min(have ^ want)}.")
    for name in facts["_ten"]:
        if room.run('gzip -dc -- "$1" 2>/dev/null | md5sum', f"nhat-ky/{name}.gz").split()[0] != facts["_goc"][name]:
            raise Miss(f"nhat-ky/{name}.gz không giải nén ra đúng nội dung cũ.")
    if not room.exists("nhat-ky.zip"):
        raise Miss("Chưa có nhat-ky.zip.")
    room.run("rm -rf /run/zip; mkdir /run/zip; cd /run/zip; unzip -q ~hoc/nhat-ky.zip", check=False)
    packed = set(tree(room, "/run/zip/nhat-ky")) - {""}
    if packed != want:
        odd = min(packed ^ want)
        raise Miss(f"nhat-ky.zip có thừa nhat-ky/{odd}." if odd in packed else f"nhat-ky.zip thiếu nhat-ky/{odd}.")
