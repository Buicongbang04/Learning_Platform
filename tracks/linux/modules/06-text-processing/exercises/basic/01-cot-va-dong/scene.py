import re

from linuxkit import Miss, expect_text

PEOPLE = ["Lan Anh", "Bình", "Đức", "Hoà", "Khánh Linh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo"]
CITIES = ["Hà Nội", "Huế", "Đà Nẵng", "Cần Thơ", "Hải Phòng"]
LINES = ["Trời mưa từ sáng", "Con đường vắng", "Tiếng rao xa dần", "Đèn vàng bật lên", "Quán nhỏ mở cửa", "Mùi cà phê thơm", "Người ta vội vã"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_hai_cot(room, rng):
    rows = [["ma", "khach", "thanh_pho", "so_tien"]]
    rows += [[f"DH{n}", rng.choice(PEOPLE), rng.choice(CITIES), str(rng.randint(20, 900) * 1000)] for n in rng.sample(range(100, 999), 30)]
    a, b = rng.choice([(1, 3), (2, 4), (1, 4)])
    room.put({"don.csv": _lines(",".join(row) for row in rows)})
    return {"a": a, "b": b, "_dung": _lines(f"{row[a - 1]},{row[b - 1]}" for row in rows)}


def check_hai_cot(room, facts, shell):
    expect_text(room, "kq.csv", facts["_dung"])


def setup_giua_tep(room, rng):
    rows = [f"{n}. {rng.choice(LINES)}" if n % 5 else "" for n in range(1, 201)]
    start = rng.randint(40, 120)
    end = start + rng.randint(8, 30)
    room.put({"truyen.txt": _lines(rows)})
    return {"tu": start, "den": end, "_dung": _lines(rows[start - 1 : end])}


def check_giua_tep(room, facts, shell):
    expect_text(room, "doan.txt", facts["_dung"])


def setup_bo_dau_cuoi(room, rng):
    values = [rng.randint(1, 99) for _ in range(rng.randint(15, 40))]
    body = _lines(f"quay-{n},{value}" for n, value in enumerate(values, 1))
    room.put({"bao-cao.csv": f"quay,so_don\n{body}tong,{sum(values)}\n"})
    return {"_dung": body}


def check_bo_dau_cuoi(room, facts, shell):
    expect_text(room, "ruot.csv", facts["_dung"])


def setup_vi_tri(room, rng):
    start = rng.randint(3, 6)
    end = start + rng.randint(2, 4)
    codes = ["".join(rng.choice("ABCDEFGHKLMNPQ0123456789") for _ in range(14)) for _ in range(25)]
    room.put({"ma-vach.txt": _lines(codes)})
    return {"tu": start, "den": end, "_dung": _lines(code[start - 1 : end] for code in codes)}


def check_vi_tri(room, facts, shell):
    expect_text(room, "kho.txt", facts["_dung"])


def setup_phan_cuoi(room, rng):
    folders = ["anh", "bia sach", "2026", "luu", "moi", "tam", "ban-ve"]
    paths = ["/".join([*rng.choices(folders, k=rng.randint(1, 5)), f"tep {n}.txt" if n % 3 == 0 else f"tep-{n}.txt"]) for n in rng.sample(range(100, 999), 25)]
    room.put({"duong-dan.txt": _lines(paths)})
    return {"_dung": _lines(path.rsplit("/", 1)[1] for path in paths)}


def check_phan_cuoi(room, facts, shell):
    expect_text(room, "ten.txt", facts["_dung"])


def setup_danh_so(room, rng):
    rows = [rng.choice(LINES) if n % 4 else "" for n in range(1, rng.randint(14, 30))]
    room.put({"tho.txt": _lines(rows)})
    return {"_dong": rows}


def check_danh_so(room, facts, shell):
    got = room.read("danh-so.txt").rstrip("\n").split("\n")
    want = facts["_dong"]
    if len(got) != len(want):
        raise Miss(f"danh-so.txt có {len(got)} dòng, còn tho.txt có {len(want)}.")
    for number, (line, text) in enumerate(zip(got, want), 1):
        found = re.match(r"\s*0*(\d+)[.:)]?(.*)$", line)
        if not found or int(found[1]) != number:
            raise Miss(f"Dòng {number} của danh-so.txt là {line!r}, không bắt đầu bằng số {number}.")
        if text not in (found[2].strip(), re.sub(r"^\s*[-.:)|]\s*", "", found[2]).strip()):
            raise Miss(f"Dòng {number} của danh-so.txt là {line!r}, phần chữ không giống tho.txt.")
