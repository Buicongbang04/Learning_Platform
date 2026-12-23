import json

from linuxkit import Miss, expect_text

def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _edited(room, path, before, want):
    if room.exists(path) and room.read(path).rstrip("\n") == before.rstrip("\n"):
        raise Miss(f"{path} vẫn y như lúc đầu. Nếu đã sửa trong trình soạn thảo thì có thể bạn chưa lưu.")
    expect_text(room, path, want)


def setup_thay_khoang(room, rng):
    rows = [f"- Chương {n}: Chương trình {rng.randint(1, 99)}" for n in range(1, 61)]
    start = rng.randint(8, 25)
    end = start + rng.randint(6, 25)
    room.put({"muc-luc.md": _lines(rows)})
    want = [row.replace("Chương", "Phần") if start <= n <= end else row for n, row in enumerate(rows, 1)]
    return {"a": start, "b": end, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_thay_khoang(room, facts, shell):
    _edited(room, "muc-luc.md", facts["_truoc"], facts["_dung"])


def setup_xoa_khop(room, rng):
    kinds = ["INFO xong", "DEBUG biến x", "WARN chậm", "INFO bật cờ NODEBUG", "INFO tắt DEBUG"]
    picks = kinds + rng.choices(kinds, k=70)
    rng.shuffle(picks)
    rows = [f"{n:03} {text}" for n, text in enumerate(picks)]
    room.put({"chay.log": _lines(rows)})
    return {"_truoc": _lines(rows), "_dung": _lines(row for row in rows if "DEBUG" not in row.split())}


def check_xoa_khop(room, facts, shell):
    _edited(room, "chay.log", facts["_truoc"], facts["_dung"])


def setup_chu_thich_khoi(room, rng):
    rows = [f"khoa_{n} = {rng.randint(1, 99)}" for n in range(1, 41)]
    start = rng.randint(5, 20)
    end = start + rng.randint(4, 12)
    room.put({"web.conf": _lines(rows)})
    want = [f"# {row}" if start <= n <= end else row for n, row in enumerate(rows, 1)]
    return {"a": start, "b": end, "_xuong": end - start, "_truoc": _lines(rows), "_dung": _lines(want)}


def check_chu_thich_khoi(room, facts, shell):
    _edited(room, "web.conf", facts["_truoc"], facts["_dung"])


def setup_macro(room, rng):
    names = ["Lan", "Bình", "Đức", "Hoà", "Khánh Linh", "Minh", "Ngọc", "Quỳnh", "Sơn", "Thảo"]
    rows = [(rng.choice(names), rng.randint(1, 999)) for _ in range(rng.randint(25, 40))]
    room.put({"ds.txt": _lines(f"{name},{number}" for name, number in rows)})
    return {"so": len(rows), "_nua": len(rows) - 1, "_truoc": _lines(f"{name},{number}" for name, number in rows), "_dung": [{"ten": name, "so": number} for name, number in rows]}


def check_macro(room, facts, shell):
    text = room.read("ds.txt")
    if text == facts["_truoc"]:
        raise Miss("ds.txt vẫn y như lúc đầu. Nếu đã sửa trong Vim thì có thể bạn chưa lưu.")
    rows = text.rstrip("\n").split("\n")
    if len(rows) != len(facts["_dung"]):
        raise Miss(f"ds.txt có {len(rows)} dòng, lúc đầu có {len(facts['_dung'])}.")
    for number, (row, want) in enumerate(zip(rows, facts["_dung"]), 1):
        try:
            good = row.rstrip().endswith(",") and json.loads(row.rstrip()[:-1]) == want
        except ValueError:
            good = False
        if not good:
            raise Miss(f"Dòng {number} đang là {row!r}, chưa đúng.")


def setup_xep_khoang(room, rng):
    items = rng.sample(["bánh mì", "cà phê", "đường", "gạo", "hành", "khoai", "muối", "nấm", "ớt", "sữa", "tỏi", "xoài"], rng.randint(8, 12))
    while items == sorted(items):
        rng.shuffle(items)
    head = ["# Đi chợ", "", *[f"Ghi chú {n}" for n in range(rng.randint(1, 5), 0, -1)], ""]
    tail = ["", "## Việc khác", "trả sách", "gọi thợ"]
    room.put({"mua.md": _lines(head + items + tail)})
    start = len(head) + 1
    return {"a": start, "b": start + len(items) - 1, "_truoc": _lines(head + items + tail), "_dung": _lines(head + sorted(items) + tail)}


def check_xep_khoang(room, facts, shell):
    _edited(room, "mua.md", facts["_truoc"], facts["_dung"])


def setup_danh_so(room, rng):
    texts = [f"{word} {rng.randint(1, 99)}" for word in rng.choices(["tháo ốc", "lau trục", "tra dầu", "đo lại", "ghi sổ"], k=rng.randint(12, 24))]
    room.put({"buoc.txt": _lines(f"0. {text}" for text in texts)})
    return {"so": len(texts), "_truoc": _lines(f"0. {text}" for text in texts), "_dung": _lines(f"{n}. {text}" for n, text in enumerate(texts, 1))}


def check_danh_so(room, facts, shell):
    _edited(room, "buoc.txt", facts["_truoc"], facts["_dung"])
