from linuxkit import Miss, expect_text, tree

FAMILY = ["Nguyễn", "Trần", "Lê", "Phạm", "Võ", "Đặng"]
NAMES = ["Lan", "Bình", "Đức", "Hoà", "Khánh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo", "Vy", "Yến"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _customers(rng, count):
    return {f"K{n}": f"{rng.choice(FAMILY)} {rng.choice(NAMES)}" for n in rng.sample(range(100, 999), count)}


def _shuffled(rng, rows):
    rows = list(rows)
    while rows == sorted(rows):
        rng.shuffle(rows)
    return rng.sample(rows, len(rows))


def setup_noi_bang(room, rng):
    people = _customers(rng, 24)
    codes = list(people)
    points = {code: rng.randint(1, 500) for code in codes[:17]} | {f"K{n}": 5 for n in rng.sample(range(1000, 1999), 4)}
    room.put({"khach.csv": _lines(_shuffled(rng, [f"{c},{n}" for c, n in people.items()])), "diem.csv": _lines(_shuffled(rng, [f"{c},{p}" for c, p in points.items()]))})
    return {"_dung": _lines(f"{code},{people[code]},{points[code]}" for code in sorted(codes[:17]))}


def check_noi_bang(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_mo_coi(room, rng):
    people = _customers(rng, 25)
    ghosts = [f"{next(iter(people))}{rng.randint(0, 9)}", *[f"K{n}" for n in rng.sample(range(1000, 1999), 3)]]
    ghosts = sorted(set(ghosts))
    codes = rng.choices(list(people), k=30) + ghosts + ghosts[:2]
    room.put({"khach.csv": _lines(_shuffled(rng, [f"{c},{n}" for c, n in people.items()])), "don.csv": _lines(_shuffled(rng, [f"{c},{rng.randint(10, 900)}000" for c in codes]))})
    return {"_dung": _lines(sorted(ghosts))}


def check_mo_coi(room, facts, shell):
    expect_text(room, "mo-coi.txt", facts["_dung"])


def setup_giu_het(room, rng):
    people = _customers(rng, 18)
    points = {code: rng.randint(1, 500) for code in list(people)[:11]}
    room.put({"khach.csv": _lines(_shuffled(rng, [f"{c},{n}" for c, n in people.items()])), "diem.csv": _lines(_shuffled(rng, [f"{c},{p}" for c, p in points.items()]))})
    return {"_dung": _lines(f"{code},{people[code]},{points.get(code, 0)}" for code in sorted(people))}


def check_giu_het(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def _pieces(room, folder):
    found = {name: kind for name, kind in tree(room, folder).items() if name}
    if inner := sorted(name for name, kind in found.items() if kind == "d"):
        raise Miss(f"Trong {folder} có thư mục con {inner[0]}, đáng ra chỉ có các mảnh.")
    names = sorted(found)
    if not names:
        raise Miss(f"Thư mục {folder} đang trống.")
    return names


def setup_chia_dong(room, rng):
    size = rng.choice([200, 250, 300])
    room.put({"lon.csv": _lines(f"{n},{rng.randint(1, 10**6)}" for n in range(1, size * 7 + rng.randint(20, 150)))})
    room.run("mkdir phan", user="hoc")
    return {"so": size, "_bam": room.run("md5sum < lon.csv")}


def check_chia_dong(room, facts, shell):
    names = _pieces(room, "phan")
    if len(names) > 8:
        raise Miss(f"Có tới {len(names)} tệp trong phan, nhiều hơn mức cần thiết.")
    for name in names:
        count = int(room.run('wc -l < "phan/$1"', name))
        if count > facts["so"]:
            raise Miss(f"phan/{name} có {count} dòng.")
    if room.run("cat phan/* | md5sum", check=False) != facts["_bam"]:
        raise Miss("Ghép các tệp trong phan theo thứ tự tên thì không ra đúng lon.csv.")


def setup_rap_lai(room, rng):
    count = rng.randint(12, 18)
    script = """
    head -c $(($1 * 20000 - 777)) /dev/urandom > phim.bin && md5sum phim.bin > phim.md5
    mkdir manh && split -b 20000 -d phim.bin manh/phim.bin. && rm phim.bin
    for f in $(ls manh | shuf); do touch "manh/$f"; sleep 0.01; done
    """
    room.run(script, str(count), user="hoc")
    return {"_md5": room.read("phim.md5")}


def check_rap_lai(room, facts, shell):
    if room.read("phim.md5") != facts["_md5"]:
        raise Miss("phim.md5 đã bị thay đổi. Gõ redo để làm lại.")
    if not room.exists("phim.bin"):
        raise Miss("Chưa có phim.bin ở thư mục nhà.")
    if "OK" not in room.run("md5sum -c phim.md5 2>&1", check=False):
        raise Miss(f"phim.bin nặng {room.run('stat -c %s phim.bin').strip()} byte, mã băm chưa khớp với phim.md5.")


def setup_chia_co(room, rng):
    size = rng.choice([64, 100, 150])
    room.run('head -c "$1" /dev/urandom > sao-luu.bin; mkdir gui', str(size * 1024 * 11 + rng.randint(1000, 9000)), user="hoc")
    return {"co": size, "_bam": room.run("md5sum < sao-luu.bin")}


def check_chia_co(room, facts, shell):
    names = _pieces(room, "gui")
    if len(names) > 12:
        raise Miss(f"Có tới {len(names)} mảnh trong gui, nhiều hơn mức cần thiết.")
    for name in names:
        size = int(room.run('stat -c %s "gui/$1"', name))
        if size > facts["co"] * 1024:
            raise Miss(f"gui/{name} nặng {size} byte, vượt giới hạn {facts['co'] * 1024}.")
    if any(not name[-1].isdigit() for name in names):
        raise Miss(f"Tên mảnh gui/{names[0]} không kết thúc bằng số.")
    if room.run("cat gui/* | md5sum", check=False) != facts["_bam"]:
        raise Miss("Ghép các mảnh trong gui theo thứ tự tên thì không ra đúng sao-luu.bin.")
