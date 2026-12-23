from linuxkit import Miss, expect_text

NAMES = ["Lan", "Bình", "Đức", "Hoà", "Khánh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_dem_muc(room, rng):
    texts = ["mã NOERROR trả về", "đọc ERROR_CODE từ bảng", "có 2 error cũ", "khách đăng nhập", "gửi thư xong"]
    levels = ["ERROR"] * rng.randint(11, 30) + ["INFO"] * 60 + ["WARN"] * 20
    rng.shuffle(levels)
    room.put({"app.log": _lines(f"{8 + n // 20:02}:{n % 60:02} {level} {rng.choice(texts)}" for n, level in enumerate(levels))})
    return {"_dung": levels.count("ERROR")}


def check_dem_muc(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_bo_chu_thich(room, rng):
    active = [f"cong = {rng.randint(1000, 9999)}", "mau = #ff8800", "  thut_vao = co", 'ten = "Kho # 1"', f"so_luong = {rng.randint(1, 99)}", "duong_dan = /srv/kho"]
    noise = ["# cổng mặc định là 80", "", "   ", "   # thụt đầu dòng", "#mau = xanh", "\t# chú thích sau Tab", ""]
    rows = active + noise
    rng.shuffle(rows)
    room.put({"app.conf": _lines(rows)})
    return {"_dung": _lines(row for row in rows if row in active)}


def check_bo_chu_thich(room, facts, shell):
    expect_text(room, "gon.conf", facts["_dung"])


def setup_so_dien_thoai(room, rng):
    def phone():
        return "0" + "".join(rng.choice("0123456789") for _ in range(9))

    rows, want = [], []
    for name in rng.sample(NAMES, 9):
        kind = rng.randrange(4)
        number, other = phone(), phone()
        if kind == 0:
            rows.append(f"{name} nhắn gọi lại số {number} nhé.")
            want += [number]
        elif kind == 1:
            rows.append(f"Số của {name}: {number}, số phụ {other}.")
            want += [number, other]
        elif kind == 2:
            rows.append(f"{name} chuyển khoản vào 0{rng.randrange(10**12, 10**13)}.")
        else:
            rows.append(f"Mã đơn 1{number} của {name}, tổng {rng.randint(100, 900)}000.")
    number = phone()
    rows += [f"Mã đơn 1{phone()}, mã kho {rng.randint(1, 9)}{phone()[1:]}", f"Gấp: {number}", f"Tài khoản 0{rng.randrange(10**12, 10**13)}"]
    room.put({"thu.txt": _lines(rows)})
    return {"_dung": _lines([*want, number])}


def check_so_dien_thoai(room, facts, shell):
    expect_text(room, "so.txt", facts["_dung"])


def setup_ngu_canh(room, rng):
    rows, want = [], []
    for block in range(rng.randint(4, 7)):
        rows += [f"nhiệt độ {rng.randint(40, 70)}, chạy đều" for _ in range(rng.randint(2, 9))]
        event = [f"SỰ CỐ {rng.randint(100, 999)}", f"  trục: {rng.randint(1, 5)}", f"  tải: {rng.randint(80, 120)}%", f"  người trực: {rng.choice(NAMES)}"]
        rows += event
        want += event
    rows += ["ghi chú: SỰ CỐ cũ đã xử lý", "chạy đều"]
    room.put({"may.log": _lines(rows)})
    return {"_dung": _lines(want)}


def check_ngu_canh(room, facts, shell):
    if "--" in room.read("su-co.txt").split("\n"):
        raise Miss("su-co.txt có những dòng -- không nằm trong may.log.")
    expect_text(room, "su-co.txt", facts["_dung"])


def setup_hai_chu(room, rng):
    first, second = rng.choice([("hợp đồng", "đặt cọc"), ("bảo hành", "đổi trả"), ("giao hàng", "tận nơi")])
    want = []
    files = {}
    for number in rng.sample(range(10, 99), 14):
        kind = len(files) % 4
        path = f"ghi-chu/{rng.choice(['', 'cu/', '2026/'])}tep-{number}.txt"
        rows = ["Gặp khách lúc 9 giờ", "Nhớ gọi lại"]
        rows += [f"Bàn về {first}"] if kind in (0, 1) else []
        rows += [f"Hỏi thêm chuyện {second}"] if kind in (0, 2) else []
        rng.shuffle(rows)
        files[path] = _lines(rows)
        want += [path] if kind == 0 else []
    room.put(files)
    return {"a": first, "b": second, "_dung": set(want)}


def check_hai_chu(room, facts, shell):
    got = {line.removeprefix("./").removeprefix("/home/hoc/") for line in room.read("ds.txt").split("\n") if line}
    if got - facts["_dung"]:
        raise Miss(f"ds.txt có dòng không đúng: {min(got - facts['_dung'])!r}.")
    if facts["_dung"] - got:
        raise Miss(f"ds.txt còn thiếu {len(facts['_dung'] - got)} tệp.")


def setup_ket_thuc(room, rng):
    endings = ["thất bại", "hết giờ", "thành công", "thất bại rồi gửi lại", "thành công sau khi hết giờ chờ"]
    picks = endings + rng.choices(endings, k=25)
    rng.shuffle(picks)
    rows = [f"đơn {rng.randint(1000, 9999)}: {text}" for text in picks]
    room.put({"giao.log": _lines(rows)})
    return {"_dung": _lines(row for row, text in zip(rows, picks) if text in endings[:2])}


def check_ket_thuc(room, facts, shell):
    expect_text(room, "hong.txt", facts["_dung"])
