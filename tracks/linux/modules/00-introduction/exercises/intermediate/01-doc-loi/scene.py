from linuxkit import Miss, expect_text

LETTERS = "abcdeghiklmnopqrstuvxy"


def setup_go_sai_ten(room, rng):
    wrong, right = rng.choice([("mkidr", "mkdir"), ("tuoch", "touch"), ("thouch", "touch"), ("mkdri", "mkdir")])
    name = f"ngan-{rng.randint(10, 99)}"
    room.put({"lenh.txt": f"{wrong} {name}\n"})
    return {"dich": name, "_dung": f"{right} {name}", "_loai": "thư mục" if right == "mkdir" else "tệp"}


def check_go_sai_ten(room, facts, shell):
    if not room.exists(facts["dich"]):
        raise Miss(f"Chưa có {facts['dich']} trong thư mục nhà.")
    kind = "thư mục" if room.run('[ -d "$1" ] && echo d || echo f', facts["dich"]).strip() == "d" else "tệp"
    if kind != facts["_loai"]:
        raise Miss(f"{facts['dich']} là {kind}, còn lệnh gốc định tạo {facts['_loai']}.")


def setup_khong_co_tep(room, rng):
    month = rng.randint(1, 12)
    real, wrong = rng.choice(
        [(f"Hoa-Don-{month}.txt", f"hoa-don-{month}.txt"), (f"hoa-don-{month}.TXT", f"hoa-don-{month}.txt"), (f"hoa_don_{month}.txt", f"hoa-don-{month}.txt")]
    )
    content = f"Hoá đơn tháng {month}: {rng.randint(100, 900)} nghìn\n"
    room.put({f"giay-to/{real}": content, "giay-to/hop-dong.txt": "Hợp đồng\n", f"giay-to/hoa-don-{month + 12}.txt": "Không phải tệp này\n"})
    room.run("mkdir nop", user="hoc")
    return {"thang": month, "sai": wrong, "_ten": real, "_noi_dung": content}


def check_khong_co_tep(room, facts, shell):
    names = room.run("ls -A nop").split()
    if not names:
        raise Miss("Thư mục nop đang trống.")
    if len(names) > 1:
        raise Miss(f"nop có {len(names)} tệp, chỉ cần một.")
    expect_text(room, f"nop/{names[0]}", facts["_noi_dung"])


def setup_quen_dau_cach(room, rng):
    room.put({"giay-to/ghi-chu.txt": "Bạn vào đúng chỗ rồi.\n"})
    return {}


def check_quen_dau_cach(room, facts, shell):
    if shell.cwd != "/home/hoc/giay-to":
        raise Miss(f"Bạn đang đứng ở {shell.cwd}.")


def setup_la_thu_muc(room, rng):
    name, greeting = rng.choice(["thu", "tin-nhan", "loi-nhan"]), f"Chào buổi {rng.choice(['sáng', 'trưa', 'tối'])} số {rng.randint(10, 99)}"
    room.put({f"{name}/loi-chao.txt": f"{greeting}\n"})
    return {"ten": name, "_chao": greeting}


def check_la_thu_muc(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_chao"] + "\n")


def setup_tuy_chon_la(room, rng):
    names = [f"{letter}-{rng.randint(10, 99)}.txt" for letter in rng.sample(LETTERS, 7)]
    sizes = rng.sample(range(100, 9000), 7)
    room.put({f"kho/{name}": "x" * size for name, size in zip(names, sizes)})
    word, order, option = rng.choice([("nguoc", "ngược của bảng chữ cái", "-r"), ("co", "cỡ tệp, lớn nhất trước", "-S")])
    by_size = [name for _, name in sorted(zip(sizes, names), reverse=True)]
    return {"ten": word, "y": order, "_opt": option, "_dung": by_size if option == "-S" else sorted(names, reverse=True)}


def check_tuy_chon_la(room, facts, shell):
    expect_text(room, "tra-loi.txt", "\n".join(facts["_dung"]) + "\n")


def setup_khong_duoc_phep(room, rng):
    names = [f"to-{code}.txt" for code in rng.sample(range(10, 99), 5)]
    texts = [f"Mật thư số {rng.randint(1000, 9999)}\n" for _ in names]
    room.put({f"bi-mat/{name}": text for name, text in zip(names[1:], texts[1:])}, owner="root", mode=0o600)
    room.put({f"bi-mat/{names[0]}": texts[0]}, owner="root", mode=0o644)
    return {"tep": names[1], "_tep": names[0], "_dung": texts[0]}


def check_khong_duoc_phep(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])
