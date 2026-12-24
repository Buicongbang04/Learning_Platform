from collections import Counter

from linuxkit import Miss, expect_text

BOOKS = ["Đất rừng", "Tắt đèn", "Số đỏ", "Lão Hạc", "Dế Mèn", "Mắt biếc", "Chí Phèo", "Vợ nhặt", "Tuổi thơ", "Nhật ký", "Rừng xà nu", "Sông Đông"]
NAMES = ["An", "Bảo", "Chi", "Dung", "Giang", "Hà", "Khoa", "Lam", "Mai", "Nam", "Oanh", "Phong", "Quân", "Sơn", "Tú", "Uyên"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_cot_so(room, rng):
    counts = rng.sample(range(2, 10), 3) + rng.sample(range(10, 100), 4) + rng.sample(range(100, 2000), 5)
    rows = list(zip(rng.sample(BOOKS, 12), rng.sample(counts, 12)))
    room.put({"ton.csv": _lines(f"{name},{count}" for name, count in rows)})
    return {"_dung": _lines(f"{name},{count}" for name, count in sorted(rows, key=lambda row: -row[1]))}


def check_cot_so(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_hai_cot(room, rng):
    rows = []
    for group in ("A", "B", "C"):
        scores = [100, *rng.sample(range(5, 10), 2), *rng.sample(range(10, 99), 3)]
        rows += [(group, name, score) for name, score in zip(rng.sample(NAMES, 6), scores)]
    rng.shuffle(rows)
    room.put({"diem.txt": _lines(" ".join(map(str, row)) for row in rows)})
    return {"_dung": _lines(" ".join(map(str, row)) for row in sorted(rows, key=lambda row: (row[0], -row[2])))}


def check_hai_cot(room, facts, shell):
    expect_text(room, "kq.txt", facts["_dung"])


def setup_dung_luong(room, rng):
    big = [f"{rng.randint(3, 9)}.{rng.randint(1, 9)}G", f"{rng.randint(1, 2)}.{rng.randint(1, 9)}G", f"{rng.randint(700, 990)}M"]
    small = [f"{n}M" for n in rng.sample(range(10, 600), 5)] + [f"{n}K" for n in rng.sample(range(100, 999), 6)] + [f"9.{rng.randint(1, 9)}M"]
    names = [f"/srv/{word}" for word in rng.sample(["anh", "log", "luu", "tam", "web", "thu", "db", "cu", "moi", "video", "nhac", "goi", "bao-cao", "ban-ve", "kho"], 15)]
    rows = dict(zip(names, big + small))
    order = rng.sample(names, len(names))
    room.put({"du.txt": _lines(f"{rows[name]}\t{name}" for name in order)})
    return {"_dung": _lines(f"{rows[name]}\t{name}" for name in names[:3])}


def check_dung_luong(room, facts, shell):
    expect_text(room, "kq.txt", facts["_dung"])


def setup_bi_lap(room, rng):
    codes = [f"T{n}" for n in rng.sample(range(1000, 9999), 40)]
    twice = codes[:6]
    rows = codes + twice + twice[:2]
    rng.shuffle(rows)
    while any(a == b for a, b in zip(rows, rows[1:])):
        rng.shuffle(rows)
    room.put({"the.txt": _lines(rows)})
    return {"_dung": _lines(sorted(twice))}


def check_bi_lap(room, facts, shell):
    expect_text(room, "lap.txt", facts["_dung"])


def setup_mot_lan(room, rng):
    names = [f"{a} {b}" for a in rng.sample(NAMES, 6) for b in rng.sample(NAMES, 4)]
    stay = rng.sample(names, 5)
    rows = names + [name for name in names if name not in stay]
    rng.shuffle(rows)
    room.put({"vao-ra.txt": _lines(rows)})
    return {"_dung": _lines(sorted(stay))}


def check_mot_lan(room, facts, shell):
    expect_text(room, "con-lai.txt", facts["_dung"])


def setup_dem_loai(room, rng):
    kinds = rng.sample(["truyện tranh", "văn học", "kỹ năng", "thiếu nhi", "giáo khoa", "lịch sử"], 5)
    counts = [rng.randint(100, 130), *rng.sample(range(4, 10), 2), *rng.sample(range(10, 60), 2)]
    rows = [kind for kind, count in zip(kinds, counts) for _ in range(count)]
    rng.shuffle(rows)
    room.put({"ban.csv": _lines(f"B{n},{kind},{rng.randint(20, 300)}000" for n, kind in enumerate(rows, 1000))})
    return {"_dung": [f"{count} {kind}" for kind, count in Counter(rows).most_common()]}


def check_dem_loai(room, facts, shell):
    got = [" ".join(line.split()) for line in room.read("loai.txt").splitlines() if line.strip()]
    if len(got) != len(facts["_dung"]):
        raise Miss(f"loai.txt có {len(got)} dòng, chưa đúng số loại.")
    for number, (line, want) in enumerate(zip(got, facts["_dung"]), 1):
        if line != want:
            raise Miss(f"Dòng {number} của loai.txt là {line!r}, chưa đúng.")
