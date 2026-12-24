from linuxkit import Miss, tree


def setup_duong_tuyet_doi(room, rng):
    shop = rng.choice(["quan-sach-cu", "tiem-hoa-mai", "xuong-gom"])
    rooms = ["thu-ngan", "nha-kho", "giao-hang", "ke-toan"]
    room.put({f"/srv/{shop}/{name}/ghi-chu.txt": f"{name}\n" for name in rooms})
    return {"quan": shop, "phong": rng.choice(rooms)}


def check_duong_tuyet_doi(room, facts, shell):
    if shell.cwd != f"/srv/{facts['quan']}/{facts['phong']}":
        raise Miss(f"Bạn đang đứng ở {shell.cwd}.")


def setup_chep_ve_day(room, rng):
    here, there = rng.sample("abcde", 2)
    number = rng.randint(100, 999)
    content = f"Phiếu xuất {number}, {rng.randint(2, 90)} thùng\n"
    room.put(
        {
            f"kho/khu-{here}/ke-1/ghi-chu.txt": "Kệ một\n",
            f"kho/khu-{there}/ke-2/phieu-{number}.txt": content,
            f"kho/khu-{there}/ke-2/phieu-{number + 1}.txt": "Phiếu khác\n",
        }
    )
    return {"a": here, "b": there, "so": number, "_noi_dung": content}


def check_chep_ve_day(room, facts, shell):
    here, name = f"kho/khu-{facts['a']}/ke-1", f"phieu-{facts['so']}.txt"
    found = tree(room, here)
    if name not in found:
        raise Miss(f"Chưa có {name} trong {here}.")
    if room.read(f"{here}/{name}") != facts["_noi_dung"]:
        raise Miss(f"Nội dung {name} trong {here} không giống bản ở khu-{facts['b']}.")
    if not room.exists(f"kho/khu-{facts['b']}/ke-2/{name}"):
        raise Miss(f"{name} không còn ở khu-{facts['b']}: bạn đã chuyển nó đi thay vì chép. Gõ redo để làm lại.")
    extra = sorted(set(found) - {"", "ghi-chu.txt", name})
    if extra:
        raise Miss(f"{here} có thêm {extra[0]}, đề chỉ yêu cầu một tệp.")
    if shell.cwd != f"/home/hoc/{here}":
        raise Miss(f"Tệp đã đúng, nhưng bạn đang đứng ở {shell.cwd} chứ không phải {here}.")


def setup_tep_an(room, rng):
    word = rng.choice(["mau-giao-dien", "ngon-ngu", "phim-tat", "may-in"])
    content = f"gia_tri = {rng.randint(1000, 9999)}\n"
    room.put({f"cau-hinh/.{word}-{rng.randint(1, 99)}": content, "cau-hinh/doc-toi.txt": "Có một tệp ẩn ở đây.\n"})
    return {"moi": f"{word}.txt", "_noi_dung": content}


def check_tep_an(room, facts, shell):
    found = tree(room, "cau-hinh")
    if facts["moi"] not in found:
        raise Miss(f"Chưa có cau-hinh/{facts['moi']}.")
    if room.read(f"cau-hinh/{facts['moi']}") != facts["_noi_dung"]:
        raise Miss(f"cau-hinh/{facts['moi']} không có nội dung của tệp ẩn.")
    if "doc-toi.txt" not in found:
        raise Miss("cau-hinh/doc-toi.txt đã biến mất. Gõ redo để làm lại.")
    if any(name.startswith(".") for name in found):
        raise Miss("Tệp ẩn vẫn còn trong cau-hinh, tức là bạn mới chép nó.")


def _sent(room, folder, wanted, digest):
    found = tree(room, folder)
    have = sorted(set(found) - {""})
    if not have:
        raise Miss(f"Chưa có tệp nào trong {folder}.")
    if wanted not in have:
        raise Miss(f"{folder} đang có {have[0]}, không phải tệp cần tìm với tên gốc của nó.")
    if len(have) > 1:
        raise Miss(f"{folder} có {len(have)} tệp, chỉ cần một.")
    if found[wanted] != digest:
        raise Miss(f"{folder}/{wanted} không phải là bản chép đầy đủ của tệp gốc.")


def setup_moi_nhat(room, rng):
    names = [f"ca-{code}.log" for code in rng.sample(range(100, 999), 9)]
    room.put({f"nhat-ky/{name}": "ghi chép\n" * rng.randint(1, 60) for name in names})
    room.run("mkdir gui-di", user="hoc")
    order = rng.sample(names, len(names))
    for age, name in enumerate(order, 1):
        room.run('touch -d "$2 hours ago" -- "nhat-ky/$1"', name, str(age * 7))
    return {"_dung": order[0], "_truoc": tree(room, "nhat-ky")}


def check_moi_nhat(room, facts, shell):
    _sent(room, "gui-di", facts["_dung"], facts["_truoc"][facts["_dung"]])
    if not room.exists(f"nhat-ky/{facts['_dung']}"):
        raise Miss(f"{facts['_dung']} không còn trong nhat-ky: đề chỉ yêu cầu chép. Gõ redo để làm lại.")


def setup_nang_nhat(room, rng):
    names = rng.sample(["phim.txt", "anh-nho.zip", "nhac.iso", "sach.pdf", "ban-do.img", "video.mp4", "ghi-chu.md"], 7)
    sizes = [2_400_000, 990_000, 87_000, 9_900, 860_000, 512, 1_100_000]
    room.put({f"tai-ve/{name}": b"x" * (size + rng.randint(0, 9)) for name, size in zip(names, sizes)})
    room.run("mkdir luu-tru", user="hoc")
    return {"_dung": names[0], "_truoc": tree(room, "tai-ve")}


def check_nang_nhat(room, facts, shell):
    _sent(room, "luu-tru", facts["_dung"], facts["_truoc"][facts["_dung"]])
    left = tree(room, "tai-ve")
    if facts["_dung"] in left:
        raise Miss(f"{facts['_dung']} vẫn còn trong tai-ve, nên ổ chưa nhẹ đi.")
    lost = sorted(set(facts["_truoc"]) - set(left) - {facts["_dung"]})
    if lost:
        raise Miss(f"tai-ve/{lost[0]} đã biến mất, đề chỉ yêu cầu chuyển một tệp. Gõ redo để làm lại.")


def setup_quay_lai(room, rng):
    branch = f"nhanh-{rng.randint(10, 99)}/giao-dien/trang-chu"
    room.put({f"du-an/{branch}/index.html": "<h1>Trang chủ</h1>\n"})
    return {"nhanh": branch}


def check_quay_lai(room, facts, shell):
    if shell.cwd != f"/home/hoc/du-an/{facts['nhanh']}":
        raise Miss(f"Bạn đang đứng ở {shell.cwd}.")
    if shell.vars.get("OLDPWD") != "/usr/share/doc":
        raise Miss("Bạn không về đây thẳng từ /usr/share/doc bằng một lệnh.")
