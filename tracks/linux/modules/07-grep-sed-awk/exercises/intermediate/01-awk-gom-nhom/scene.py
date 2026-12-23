from linuxkit import expect_text

PEOPLE = ["Lan Anh", "Quốc Bình", "Minh Đức", "Thu Hoà", "Khánh Linh", "Tuấn Minh", "Bảo Ngọc"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_theo_khach(room, rng):
    small, *others = rng.sample(PEOPLE, len(PEOPLE))
    rows = [(rng.choice(others), rng.randint(5, 400) * 1000) for _ in range(90)]
    rows += [(name, 1000000) for name in others] + [(small, 400000), (small, rng.randint(510, 590) * 1000)]
    rng.shuffle(rows)
    totals = {name: 0 for name, _ in rows}
    for name, amount in rows:
        totals[name] += amount
    while len(set(totals.values())) != len(totals):
        name = rng.choice(others)
        rows.append((name, 1000))
        totals[name] = totals.get(name, 0) + 1000
    room.put({"ban.csv": _lines(f"{name},{amount}" for name, amount in rows)})
    return {"_dung": _lines(f"{name},{total}" for name, total in sorted(totals.items(), key=lambda item: -item[1]))}


def check_theo_khach(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_dat_nhat(room, rng):
    kinds = rng.sample(["áo", "bút", "cốc", "giày", "mũ", "sách", "túi"], 5)
    prices = [9, 95, 990, *rng.sample(range(100, 900), 27)]
    top = sorted(prices, reverse=True)[:2]
    rest = [price for price in prices if price not in top]
    rng.shuffle(rest)
    prices = [top[0], *rest[:4], top[1], *rest[4:]]
    rows = [(kinds[n % 5], f"món {n + 1}", price) for n, price in enumerate(prices)]
    best = {kind: max((row for row in rows if row[0] == kind), key=lambda row: row[2]) for kind in kinds}
    rng.shuffle(rows)
    room.put({"hang.csv": _lines(",".join(map(str, row)) for row in rows)})
    return {"_dung": _lines(sorted(",".join(map(str, row)) for row in best.values()))}


def check_dat_nhat(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_noi_gia(room, rng):
    prices = {f"H{n}": rng.randint(5, 90) * 1000 for n in rng.sample(range(100, 999), 15)}
    orders = [(f"D{n}", rng.choice(list(prices)), rng.randint(1, 9)) for n in rng.sample(range(1000, 9999), 40)]
    room.put({"gia.csv": _lines(f"{code},{price}" for code, price in prices.items()), "don.csv": _lines(",".join(map(str, row)) for row in orders)})
    return {"_dung": _lines(f"{order},{prices[code] * count}" for order, code, count in orders)}


def check_noi_gia(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_bo_trung(room, rng):
    pages = [f"/{word}" for word in ["gio-hang", "trang-chu", "sach/12", "sach/7", "tim?q=thơ", "lien-he", "sach/40", "khuyen-mai"]]
    seen = rng.sample(pages, 8)
    while seen == sorted(seen):
        rng.shuffle(seen)
    rows = [seen[0]]
    for page in seen[1:]:
        rows += [page, *rng.choices(seen[: seen.index(page) + 1], k=rng.randint(1, 5))]
    room.put({"xem.txt": _lines(rows)})
    return {"_dung": _lines(seen)}


def check_bo_trung(room, facts, shell):
    expect_text(room, "kq.txt", facts["_dung"])


def setup_ti_le(room, rng):
    counts = dict(zip(rng.sample(["xong", "huy", "cho", "dang_giao", "tra_lai"], 4), [9, 108, *rng.sample([12, 25, 47, 63], 2)]))
    rows = [name for name, count in counts.items() for _ in range(count)]
    rng.shuffle(rows)
    room.put({"trang-thai.txt": _lines(rows)})
    order = sorted(counts, key=lambda name: -counts[name])
    room.run("awk '{d[$1]++} END {for (k in d) printf \"%s %.1f\\n\", k, 100 * d[k] / NR}' trang-thai.txt > /run/dung")
    shares = dict(line.split() for line in room.read("/run/dung").splitlines())
    room.run("rm /run/dung")
    return {"_dung": _lines(f"{name} {shares[name]}" for name in order)}


def check_ti_le(room, facts, shell):
    expect_text(room, "kq.txt", facts["_dung"])
