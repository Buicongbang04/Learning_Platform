import csv
import json
from collections import Counter

from linuxkit import Miss, expect_text

BOOKS = ["Tắt đèn", "Số đỏ", 'Truyện "Kiều"', "Mắt biếc", "Tuổi thơ dữ dội", "Đất rừng phương Nam", "Dế Mèn", "Lão Hạc"]
PEOPLE = ["Lan Anh", "Công ty Sao, Mai", "Minh Đức", "Hợp tác xã Hoà, Bình", "Khánh Linh", "Bảo Ngọc", "Nhà sách 24, Huế"]


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def _json(data):
    return json.dumps(data, ensure_ascii=False)


def setup_lay_truong(room, rng):
    books = [{"ma": n, "ten": name, "gia": rng.randint(20, 200) * 1000} for n, name in enumerate(rng.sample([BOOKS[2], *rng.sample(BOOKS[:2] + BOOKS[3:], 6)], 7), 1)]
    room.put({"sach.json": _json(books)})
    return {"_dung": _lines(book["ten"] for book in books)}


def check_lay_truong(room, facts, shell):
    expect_text(room, "ten.txt", facts["_dung"])


def setup_het_hang(room, rng):
    items = [{"ma": f"SP{n}", "ton": rng.choice([0, 0, 1, 10, 100]), "ngung_ban": rng.random() < 0.4} for n in rng.sample(range(100, 999), 22)]
    for item, (stock, stopped) in zip(items, [(0, False), (0, True), (10, False), (0, False)]):
        item.update(ton=stock, ngung_ban=stopped)
    rng.shuffle(items)
    room.put({"kho.json": _json({"cap_nhat": "2026-05-01", "hang": items})})
    return {"_dung": _lines(item["ma"] for item in items if item["ton"] == 0 and not item["ngung_ban"])}


def check_het_hang(room, facts, shell):
    expect_text(room, "het.txt", facts["_dung"])


def setup_ra_csv(room, rng):
    orders = [{"khach": name, "tien": rng.randint(10, 900) * 1000, "ma": f"D{n}"} for n, name in zip(rng.sample(range(100, 999), 7), rng.sample(PEOPLE, 7))]
    room.put({"don.json": _json(orders)})
    return {"_dung": [[order["ma"], order["khach"], str(order["tien"])] for order in orders]}


def check_ra_csv(room, facts, shell):
    try:
        got = [row for row in csv.reader(room.read("don.csv").splitlines(), strict=True) if row]
    except csv.Error as error:
        raise Miss(f"don.csv không đúng chuẩn CSV: {error}.") from error
    if len(got) != len(facts["_dung"]):
        raise Miss(f"don.csv có {len(got)} dòng, còn don.json có {len(facts['_dung'])} đơn.")
    for number, (row, want) in enumerate(zip(got, facts["_dung"]), 1):
        if row != want:
            raise Miss(f"Dòng {number} của don.csv đọc ra thành {row}, chưa đúng.")


def setup_log_json(room, rng):
    services = rng.sample(["gio-hang", "thanh-toan", "tim-kiem", "giao-hang", "kho"], 4)
    counts = dict(zip(services, [rng.randint(100, 120), *rng.sample(range(5, 10), 1), *rng.sample(range(11, 60), 2)]))
    rows = [{"muc": "error", "dich_vu": name, "tin": "hỏng"} for name, count in counts.items() for _ in range(count)]
    rows += [{"muc": "info", "dich_vu": rng.choice(services), "tin": 'hết "error" cũ'} for _ in range(90)]
    rng.shuffle(rows)
    room.put({"app.jsonl": _lines(map(_json, rows))})
    return {"_dung": [f"{count} {name}" for name, count in Counter(row["dich_vu"] for row in rows if row["muc"] == "error").most_common()]}


def check_log_json(room, facts, shell):
    got = [" ".join(line.replace('"', "").split()) for line in room.read("loi.txt").splitlines() if line.strip()]
    if len(got) != len(facts["_dung"]):
        raise Miss(f"loi.txt có {len(got)} dòng, chưa đúng số dịch vụ có lỗi.")
    for number, (line, want) in enumerate(zip(got, facts["_dung"]), 1):
        if line != want:
            raise Miss(f"Dòng {number} của loi.txt là {line!r}, chưa đúng.")


def setup_sua_cau_hinh(room, rng):
    old, new = rng.sample(range(10, 999), 2)
    data = {"ten": "cua-hang", "gioi_han": {"toi_da": old, "toi_thieu": 1}, "du_phong": {"toi_da": old}, "bat": True, "ghi_chu": None}
    room.put({"cai-dat.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n"})
    return {"so": new, "_dung": data | {"gioi_han": {"toi_da": new, "toi_thieu": 1}}}


def check_sua_cau_hinh(room, facts, shell):
    text = room.read("cai-dat.json")
    if not text.strip():
        raise Miss("cai-dat.json đang trống. Gõ redo để làm lại.")
    try:
        got = json.loads(text)
    except ValueError as error:
        raise Miss(f"cai-dat.json không phải JSON hợp lệ: {error}.") from error
    want = facts["_dung"]
    if got == want:
        return
    limit = got.get("gioi_han") if isinstance(got, dict) else None
    if not isinstance(limit, dict) or limit.get("toi_da") != facts["so"] or isinstance(limit.get("toi_da"), str):
        raise Miss(f"gioi_han trong cai-dat.json đang là {limit!r}.")
    raise Miss("gioi_han.toi_da đã đúng, nhưng phần khác của cai-dat.json bị đổi.")


def setup_tong_long_nhau(room, rng):
    orders = []
    for n in rng.sample(range(100, 999), 9):
        orders.append({"ma": f"G{n}", "hang": [{"sl": rng.randint(1, 5), "gia": rng.randint(5, 90) * 1000} for _ in range(rng.randint(1, 5))]})
    room.put({"gio.json": _json(orders)})
    return {"_dung": _lines(f"{order['ma']} {sum(item['sl'] * item['gia'] for item in order['hang'])}" for order in orders)}


def check_tong_long_nhau(room, facts, shell):
    expect_text(room, "tong.txt", facts["_dung"])
