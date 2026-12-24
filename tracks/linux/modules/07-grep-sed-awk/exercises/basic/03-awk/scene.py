from linuxkit import expect_text

NAMES = ["Lan", "Bình", "Đức", "Hoà", "Khánh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo"]
ITEMS = ["bút", "vở", "thước", "tẩy", "giấy", "keo", "ghim", "mực", "bảng", "kéo", "hộp", "túi"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_dao_cot(room, rng):
    rows = [(f"NV{n}", rng.choice(NAMES), rng.choice(["kho", "bán", "kế-toán", "kỹ-thuật"])) for n in rng.sample(range(1, 999), 16)]
    room.put({"nhan-vien.txt": _lines(a + " " * rng.randint(1, 6) + b + " " * rng.randint(1, 6) + c for a, b, c in rows)})
    return {"_dung": _lines(f"{c} {a}" for a, _, c in rows)}


def check_dao_cot(room, facts, shell):
    expect_text(room, "kq.txt", facts["_dung"])


def setup_loc_so(room, rng):
    limit = rng.randint(12, 40)
    stocks = [*rng.sample(range(limit), 4), limit, *rng.sample(range(100, 999), 5), 9, 1000]
    rng.shuffle(stocks)
    rows = [f"SP{n},{rng.choice(ITEMS)},{rng.randint(5, 90)}000,{stock}" for n, stock in zip(rng.sample(range(100, 999), 12), stocks)]
    room.put({"kho.csv": "ma,ten,gia,ton\n" + _lines(rows)})
    return {"so": limit, "_dung": _lines(row for row, stock in zip(rows, stocks) if stock < limit)}


def check_loc_so(room, facts, shell):
    expect_text(room, "it.csv", facts["_dung"])


def setup_tong_tien(room, rng):
    rows = [(f"D{n}", rng.randint(1, 9), rng.randint(5, 60) * 500) for n in rng.sample(range(100, 999), 35)]
    room.put({"ban.csv": "ma,so_luong,don_gia\n" + _lines(",".join(map(str, row)) for row in rows)})
    return {"_dung": sum(row[1] * row[2] for row in rows)}


def check_tong_tien(room, facts, shell):
    expect_text(room, "tong.txt", f"{facts['_dung']}\n")


def setup_trung_binh(room, rng):
    values = [round(rng.uniform(18, 39), 1) for _ in range(rng.choice([17, 23, 31]))]
    rows = values + ["NA"] * rng.randint(3, 7)
    while f"{sum(values) / len(values) * 1000:.3f}"[-5] in "45" or f"{sum(values) / len(values):.6g}" == f"{sum(values) / len(values):.2f}" or f"{sum(values) / len(values):.2f}" == f"{sum(values) / len(rows):.2f}":
        values[0] = round(values[0] + 0.1, 1)
        rows = values + rows[len(values) :]
    rng.shuffle(rows)
    room.put({"do.txt": _lines(f"{n // 60:02}:{n % 60:02} {value}" for n, value in enumerate(rows))})
    return {"_dung": f"{sum(values) / len(values):.2f}"}


def check_trung_binh(room, facts, shell):
    expect_text(room, "tb.txt", facts["_dung"] + "\n")


def setup_cot_cuoi(room, rng):
    words = ["cp", "-r", "mv", "anh", "luu", "tar", "-czf", "goi.tgz", "ls", "-la", "web", "/tmp", "a.txt", "grep", "-n"]
    rows = [rng.choices(words, k=rng.randint(1, 8)) for _ in range(22)]
    room.put({"lenh.txt": _lines(" ".join(row) for row in rows)})
    return {"_dung": _lines(row[-1] for row in rows)}


def check_cot_cuoi(room, facts, shell):
    expect_text(room, "cuoi.txt", facts["_dung"])


def setup_thieu_cot(room, rng):
    sizes = [5] * 60
    for number, size in zip(rng.sample(range(60), 7), [3, 6, 4, 6, *rng.choices([3, 4, 6], k=3)]):
        sizes[number] = size
    room.put({"nhap.csv": _lines(",".join(str(rng.randint(1, 999)) for _ in range(size)) for size in sizes)})
    return {"_dung": _lines(number for number, size in enumerate(sizes, 1) if size != 5)}


def check_thieu_cot(room, facts, shell):
    expect_text(room, "loi.txt", facts["_dung"])
