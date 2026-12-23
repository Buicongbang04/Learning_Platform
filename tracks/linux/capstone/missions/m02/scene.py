from collections import Counter, defaultdict

from linuxkit import Miss, expect_text, tree

AGENTS = ["Mozilla/5.0 (X11; Linux x86_64)", "Mozilla/5.0 (iPhone; CPU iPhone OS 26_0)", "shop-app/3.2", "curl/8.5.0"]
LOG = "shop/log/truy-cap.log"


def _address(rng, used):
    while True:
        ip = f"{rng.choice(['203.0.113', '198.51.100', '192.0.2'])}.{rng.randint(2, 250)}"
        if ip not in used and not any(ip.startswith(other) or other.startswith(ip) for other in used):
            used.append(ip)
            return ip


def _days(rng, count):
    month, first = rng.randint(1, 12), rng.randint(1, 20)
    return [f"2027-{month:02}-{first + n:02}" for n in range(count)]


def _call(rng, day, second, ip, method="GET", path=None, status=None):
    path = path or rng.choice(["/", "/gio-hang", f"/sach/{rng.randint(1, 400)}", f"/sach/{rng.randint(1, 400)}", "/tim?q=sach", "/lien-he"])
    status = status or rng.choice([200] * 9 + [404])
    return (f"{day}T{second // 3600:02}:{second // 60 % 60:02}:{second % 60:02}", ip, method, path, status, f"{rng.uniform(0.01, 0.9):.3f}", rng.choice(AGENTS))


def _traffic(rng, days, visitors, count):
    return [_call(rng, rng.choice(days), rng.randint(7 * 3600, 23 * 3600 - 1), rng.choice(visitors)) for _ in range(count)]


def _write(room, calls):
    calls.sort(key=lambda call: call[0])
    text = "".join(f'{when} {ip} {method} {path} {status} {took} "{agent}"\n' for when, ip, method, path, status, took, agent in calls)
    room.put({LOG: text, "shop/README.md": "Shop sách\n"})
    return text


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_ke_cao(room, rng):
    used = []
    days = _days(rng, 3)
    visitors = [_address(rng, used) for _ in range(25)]
    thief, early, searcher = (_address(rng, used) for _ in range(3))
    day, hour = rng.choice(days), rng.randint(9, 21)
    calls = _traffic(rng, days, visitors, 1500)
    calls += [_call(rng, day, hour * 3600 + rng.randint(0, 3599), thief, path=f"/sach/{rng.randint(1, 400)}") for _ in range(120)]
    calls += [_call(rng, day, (hour + rng.choice([-1, 1])) * 3600 + rng.randint(0, 3599), early, path=f"/sach/{rng.randint(1, 400)}") for _ in range(260)]
    calls += [_call(rng, next(d for d in days if d != day), hour * 3600 + rng.randint(0, 3599), early, path=f"/sach/{rng.randint(1, 400)}") for _ in range(150)]
    calls += [_call(rng, day, hour * 3600 + rng.randint(0, 3599), searcher, path="/tim?q=/sach/") for _ in range(200)]
    _write(room, calls)
    return {"ngay": day, "gio": f"{hour:02}", "_dung": thief}


def check_ke_cao(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_sach_bi_cao(room, rng):
    used = []
    days = _days(rng, 2)
    visitors = [_address(rng, used) for _ in range(20)]
    thief = _address(rng, used)
    numbers = sorted({*rng.sample(range(1, 10), 3), *rng.sample(range(10, 100), 12), *rng.sample(range(100, 1200), 25)})
    missing = [n for n in rng.sample(range(1200, 1900), 6)]
    calls = _traffic(rng, days, visitors, 900)
    for number in numbers * 2:
        calls.append(_call(rng, rng.choice(days), rng.randint(0, 86399), thief, path=f"/sach/{number}{rng.choice(['', '', '?ref=a', '?trang=2'])}", status=200))
    calls += [_call(rng, rng.choice(days), rng.randint(0, 86399), thief, path=f"/sach/{number}", status=404) for number in missing]
    calls += [_call(rng, days[0], rng.randint(0, 86399), thief, path="/gio-hang", status=200) for _ in range(5)]
    _write(room, calls)
    return {"ip": thief, "_dung": _lines(numbers)}


def check_sach_bi_cao(room, facts, shell):
    expect_text(room, "sach.txt", facts["_dung"])


def setup_don_hong(room, rng):
    used = []
    days = _days(rng, 3)
    visitors = [_address(rng, used) for _ in range(20)]
    calls = _traffic(rng, days, visitors, 700)
    hours = {(rng.choice(days), hour) for hour in rng.sample(range(24), 7)} | {(days[0], 9), (days[1], 9)}
    count = Counter()
    for day, hour in hours:
        for _ in range(rng.randint(3, 40)):
            calls.append(_call(rng, day, hour * 3600 + rng.randint(0, 3599), rng.choice(visitors), "POST", "/dat-hang", 503))
            count[day, hour] += 1
    for _ in range(120):
        method, path, status = rng.choice([("POST", "/dat-hang", 200), ("POST", "/dat-hang", 500), ("GET", "/dat-hang", 503), ("GET", "/sach/503", 200), ("POST", "/dat-hang-thu", 503)])
        calls.append(_call(rng, rng.choice(days), rng.randint(0, 86399), rng.choice(visitors), method, path, status))
    _write(room, calls)
    return {"_dung": _lines(f"{day} {hour:02} {count[day, hour]}" for day, hour in sorted(count))}


def check_don_hong(room, facts, shell):
    expect_text(room, "theo-gio.txt", facts["_dung"])


def setup_tach_ngay(room, rng):
    used = []
    days = _days(rng, 5)
    visitors = [_address(rng, used) for _ in range(15)]
    calls = _traffic(rng, days, visitors, 1200)
    calls += [_call(rng, days[1], 40000, visitors[0], path=f"/tim?q={days[3]}") for _ in range(4)]
    text = _write(room, calls)
    parts = defaultdict(str)
    for line in text.splitlines(True):
        parts[line[:10]] += line
    room.put({f"goc/{day}.log": part for day, part in parts.items()})
    want = tree(room, "goc")
    room.run("rm -r goc")
    return {"_can": want, "_goc": tree(room, LOG)[""]}


def check_tach_ngay(room, facts, shell):
    if tree(room, LOG).get("") != facts["_goc"]:
        raise Miss(f"{LOG} không còn nguyên như lúc đầu. Gõ redo để làm lại.")
    have, want = tree(room, "shop/log/ngay"), facts["_can"]
    if not have:
        raise Miss("Chưa có thư mục shop/log/ngay.")
    if odd := sorted(set(have) ^ set(want)):
        raise Miss(f"shop/log/ngay có thừa {odd[0]}." if odd[0] in have else f"shop/log/ngay chưa có {odd[0]}.")
    if changed := sorted(name for name in want if have[name] != want[name]):
        raise Miss(f"shop/log/ngay/{changed[0]} không đúng những dòng của ngày đó, hoặc sai thứ tự.")


def setup_gioi_han(room, rng):
    names = rng.sample(["trang-chu", "tim-kiem", "gio-hang", "dat-hang", "anh", "tai-khoan", "thu"], 6)
    names.insert(rng.randint(0, 6), "sach-noi")
    names.insert(rng.randint(2, 5), "sach")
    level = rng.choice([30, 45, 60])
    inside = f"10.{rng.randint(1, 200)}.0.0/16"
    before, after = ["# Giới hạn truy cập, xem README"], ["# Giới hạn truy cập, xem README"]
    for name in names:
        head = [f"[{name}]", f"# trang {name}", f"mau = /{name}/*"]
        old = ["bat = khong", f"doi = {rng.randint(1, 9)}", "moi_phut = 0", f"moi_gio = {rng.randint(100, 999)}"]
        tail = [f"khoa_{n} = {rng.randint(1, 99)}" for n in range(rng.randint(8, 15))] + [""]
        new = ["bat = co", old[1], f"moi_phut = {level}", f"ngoai_le = {inside}", old[3]] if name == "sach" else old
        before += head + old + tail
        after += head + new + tail
    room.put({"shop/cau-hinh/gioi-han.conf": _lines(before)})
    return {"muc": level, "noi_bo": inside, "_nb": inside.replace("/", "\\/"), "_truoc": _lines(before), "_dung": _lines(after)}


def check_gioi_han(room, facts, shell):
    path = "shop/cau-hinh/gioi-han.conf"
    if room.exists(path) and room.read(path) == facts["_truoc"]:
        raise Miss(f"{path} vẫn y như lúc đầu.")
    expect_text(room, path, facts["_dung"])


def setup_danh_sach_chan(room, rng):
    used = []
    days = _days(rng, 2)
    limit = rng.choice([25, 30, 40])
    visitors = [_address(rng, used) for _ in range(20)]
    calls = _traffic(rng, days, visitors, 900)
    bad = [_address(rng, used) for _ in range(5)]
    friends = [_address(rng, used) for _ in range(2)]
    steady, split, edge = (_address(rng, used) for _ in range(3))

    def burst(ip, day, minute, count):
        calls.extend(_call(rng, day, minute * 60 + rng.randint(0, 59), ip) for _ in range(count))

    peaks = dict(zip(bad, rng.sample(range(limit + 1, limit + 80), 5)))
    for ip, peak in peaks.items():
        minutes = rng.sample(range(500, 1300), 3)
        burst(ip, days[0], minutes[0], peak)
        burst(ip, days[1], minutes[1], rng.randint(limit // 2, peak - 1))
        burst(ip, days[1], minutes[2], 5)
    for ip in friends:
        burst(ip, days[1], rng.randint(500, 1300), limit + 90)
    for minute in range(600, 700):
        burst(steady, days[0], minute, 4)
    minute = rng.randint(500, 1300)
    burst(split, days[0], minute, limit - 5)
    burst(split, days[1], minute, limit - 5)
    burst(edge, days[0], rng.randint(500, 1300), limit)
    _write(room, calls)
    room.put({"shop/cau-hinh/cho-phep.txt": _lines(friends)})
    return {"nguong": limit, "_dung": _lines(f"chan {ip} {peak}" for ip, peak in sorted(peaks.items(), key=lambda item: -item[1]))}


def check_danh_sach_chan(room, facts, shell):
    expect_text(room, "chan.txt", facts["_dung"])
