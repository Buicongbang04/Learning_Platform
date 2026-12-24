from collections import Counter

from linuxkit import Miss, expect_text

PEOPLE = ["Lan Anh", "Quốc Bình", "Minh Đức", "Thu Hoà", "Khánh Linh", "Tuấn Minh", "Bảo Ngọc", "Như Quỳnh", "Trường Sơn", "Thanh Thảo", "Hải Vy", "Kim Yến"]
BOOKS = ["Tắt đèn", "Số đỏ", "Lão Hạc", "Mắt biếc", "Tuổi thơ", "Tuổi thơ dữ dội", "Số đỏ bản tranh", "Rừng xà nu"]
HEADER = "ngay,ma_don,khach,sach,so_luong\n"


def _months(rng):
    year, start = rng.randint(2024, 2026), rng.randint(1, 9)
    return [f"{year}-{start + n:02}" for n in range(4)]


def _ledger(room, rng, months, rows=260, people=PEOPLE):
    entries = []
    for code in rng.sample(range(10000, 99999), rows):
        entries.append([f"{rng.choice(months)}-{rng.randint(1, 28):02}", f"D{code}", rng.choice(people), rng.choice(BOOKS), rng.randint(1, 12)])
    return entries


def _write(room, rng, entries):
    if rng:
        rng.shuffle(entries)
    room.put({"so.csv": HEADER + "".join(",".join(map(str, row)) + "\n" for row in entries)})


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _untie(rng, entries, column):
    """Thêm dòng cho giá trị đứng đầu để không có hai giá trị đồng hạng nhất."""
    top = Counter(row[column] for row in entries).most_common(1)[0][0]
    model = next(row for row in entries if row[column] == top)
    entries.append([model[0], f"E{rng.randint(1000, 9999)}", *model[2:]])
    return top


def setup_khach_quen(room, rng):
    entries = _ledger(room, rng, _months(rng))
    top = _untie(rng, entries, 2)
    rng.shuffle(entries)
    other = rng.choice([name for name in PEOPLE if name != top])
    entries.sort(key=lambda row: row[2] == other)
    _write(room, None, entries)
    return {"_dung": top}


def check_khach_quen(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_khach_thang(room, rng):
    months = _months(rng)
    absent = rng.sample(PEOPLE, rng.randint(2, 5))
    entries = [row for row in _ledger(room, rng, months) if not (row[0].startswith(months[1]) and row[2] in absent)]
    _write(room, rng, entries)
    return {"thang": months[1], "_dung": len({row[2] for row in entries if row[0].startswith(months[1])})}


def check_khach_thang(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_khong_quay_lai(room, rng):
    months = _months(rng)
    gone, new = rng.sample(PEOPLE, 6)[:4], None
    new = rng.choice([name for name in PEOPLE if name not in gone])
    entries = [row for row in _ledger(room, rng, months) if not (row[0].startswith(months[2]) and row[2] in gone) and not (row[0].startswith(months[1]) and row[2] == new)]
    _write(room, rng, entries)
    before, after = ({row[2] for row in entries if row[0].startswith(month)} for month in months[1:3])
    return {"t1": months[1], "t2": months[2], "_dung": _lines(sorted(before - after))}


def check_khong_quay_lai(room, facts, shell):
    expect_text(room, "roi.txt", facts["_dung"])


def setup_ngay_dong(room, rng):
    months = _months(rng)
    entries = _ledger(room, rng, months)
    days = [f"{rng.choice(months)}-{day:02}" for day in rng.sample(range(1, 29), 3)]
    base = max(Counter(row[0] for row in entries).values())
    for extra, day in zip((9, 6, 3), days):
        have = sum(1 for row in entries if row[0] == day)
        codes = rng.sample(range(1000, 9999), base + extra - have)
        entries += [[day, f"E{code}", rng.choice(PEOPLE), rng.choice(BOOKS), 1] for code in codes]
    _write(room, rng, entries)
    return {"_dung": _lines(days)}


def check_ngay_dong(room, facts, shell):
    expect_text(room, "ngay.txt", facts["_dung"])


def setup_nhap_trung(room, rng):
    entries = _ledger(room, rng, _months(rng))
    twice = rng.sample(entries, 5)
    entries += [list(row) for row in twice[:3]] + [[*row[:4], row[4] + 1] for row in twice[3:]]
    _write(room, rng, entries)
    return {"_dung": _lines(sorted(row[1] for row in twice))}


def check_nhap_trung(room, facts, shell):
    expect_text(room, "trung.txt", facts["_dung"])


def setup_don_lon(room, rng):
    book, longer = rng.choice([("Tuổi thơ", "Tuổi thơ dữ dội"), ("Số đỏ", "Số đỏ bản tranh")])
    entries = _ledger(room, rng, _months(rng))
    best = next(row for row in entries if row[3] == book)
    best[4] = rng.randint(30, 60)
    next(row for row in entries if row[3] == longer)[4] = 99
    _write(room, rng, entries)
    return {"sach": book, "_dung": best[1]}


def check_don_lon(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
