from linuxkit import Miss, expect_text, tree

OPTIONS = [
    ("ls", "--group-d", "--group-directories-first"),
    ("tar", "--strip-c", "--strip-components"),
    ("cp", "--no-t", "--no-target-directory"),
    ("sort", "--field-s", "--field-separator"),
    ("mkdir", "--par", "--parents"),
]


def _hex(rng, length=6):
    return f"{rng.randrange(16**length):0{length}x}"


def setup_ten_dai(room, rng):
    clients = rng.sample(["anh-duong", "binh-minh", "cuu-long", "dai-nam", "phuong-dong", "truong-son"], 5)
    files = {f"hop-dong/{name}-{_hex(rng)}-phu-luc-{_hex(rng)}-ban-ky-{_hex(rng)}.txt": f"Hợp đồng {name} số {_hex(rng)}\n" for name in clients}
    room.put(files)
    room.run("mkdir nha", user="hoc")
    path = next(iter(files))
    return {"khach": clients[0], "_noi_dung": files[path], "_tep": path}


def check_ten_dai(room, facts, shell):
    expect_text(room, "nha/moi.txt", facts["_noi_dung"])
    if not room.exists(facts["_tep"]):
        raise Miss("Tệp gốc trong hop-dong không còn: đề yêu cầu chép.")


def setup_giong_nhau(room, rng):
    codes = [f"{a}{b}" for a in rng.sample("bcdghkm", 5) for b in rng.sample("0123456789", 6)]
    texts = {code: f"Mã {code}, kết quả {_hex(rng)}\n" for code in codes}
    room.put({f"log/may-chu-san-xuat-{code}-2026-{rng.randint(1, 12):02}-{rng.randint(1, 28):02}.log": text for code, text in texts.items()})
    code = rng.choice(codes)
    return {"ma": code, "_dung": texts[code]}


def check_giong_nhau(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])


def setup_duong_sau(room, rng):
    path = "cay"
    for _ in range(6):
        room.put({f"{path}/{letter}-{_hex(rng)}.txt": "" for letter in rng.sample("abcdefgh", 3)})
        path += f"/{rng.choice('abcdefgh')}-{_hex(rng, 5)}"
    room.put({f"{path}/tan-cung.txt": "Hết đường.\n"})
    return {"_dich": f"/home/hoc/{path}"}


def check_duong_sau(room, facts, shell):
    if shell.cwd != facts["_dich"]:
        raise Miss(f"Bạn đang đứng ở {shell.cwd}, bên trong vẫn còn thư mục nữa." if "/cay" in shell.cwd else f"Bạn đang đứng ở {shell.cwd}.")


def setup_ten_kho_go(room, rng):
    name = f"[{rng.choice(['Sưu tầm', 'Bản đẹp'])}] Truyện (tập {rng.randint(1, 9)}) & phụ lục; giá $5 'cuối'.txt"
    content = f"Nội dung {_hex(rng)}\n"
    room.put({f"tai-ve/{name}": content, "tai-ve/khac.txt": "khác\n"})
    return {"_cu": name, "_noi_dung": content}


def check_ten_kho_go(room, facts, shell):
    expect_text(room, "tai-ve/sach.txt", facts["_noi_dung"])
    if facts["_cu"] in tree(room, "tai-ve"):
        raise Miss("Tệp tên cũ vẫn còn trong tai-ve.")


def setup_ten_lenh(room, rng):
    prefix = rng.choice(["xuatkho", "lichtruc", "quetanh"])
    name = f"{prefix}-{_hex(rng)}-{_hex(rng)}"
    mark = _hex(rng, 8)
    room.put({f"/usr/local/bin/{name}": f"#!/bin/bash\necho {mark} > ~/.da-chay\necho 'Tìm thấy rồi!'\n"}, owner="root", mode=0o755)
    return {"dau": prefix, "_ten": name, "_dau_vet": mark}


def check_ten_lenh(room, facts, shell):
    if not room.exists(".da-chay") or room.read(".da-chay").strip() != facts["_dau_vet"]:
        raise Miss(f"Chương trình {facts['dau']}… chưa được chạy.")


def setup_tuy_chon_dai(room, rng):
    command, start, full = rng.choice(OPTIONS)
    return {"lenh": command, "dau": start, "_dung": full}


def check_tuy_chon_dai(room, facts, shell):
    answer = room.read("tra-loi.txt").strip().removeprefix(facts["lenh"]).strip().split("=")[0]
    if answer != facts["_dung"]:
        raise Miss(f"{answer[:80]!r} không phải tên đầy đủ của tuỳ chọn đó.")
