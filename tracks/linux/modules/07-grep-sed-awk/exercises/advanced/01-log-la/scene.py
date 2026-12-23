from collections import Counter

from linuxkit import expect_text

DRIVERS = ["Lê Văn Hùng", "Trần Minh", "Phạm Quốc Huy", "Đỗ Thị Hà", "Vũ An", "Ngô Bá Khá", "Bùi Thu Lan", "Hồ Sỹ"]


def _trips(rng, count=170):
    cars = [f"29C-{n}" for n in rng.sample(range(100, 999), 7)]
    minute, trips = 0, []
    for code in rng.sample(range(1000, 9999), count):
        minute += rng.randint(1, 7)
        cancelled = rng.random() < 0.2
        trips.append(
            {
                "luc": minute,
                "don": f"GH{code}",
                "xe": rng.choice(cars),
                "tt": "HUY" if cancelled else "XONG",
                "phut": 0 if cancelled else rng.choice([rng.randint(5, 60), rng.randint(5, 60), 60, rng.randint(61, 140)]),
                "tx": rng.choice(DRIVERS),
                "ghi": rng.choice(["-", "khach-HUY-hen", "goi-truoc", "tt-cu-HUY", "-"]),
            }
        )
    return trips


def _write(room, rng, trips):
    rows = []
    for trip in trips:
        fields = [f"don={trip['don']}", f"xe={trip['xe']}", f"tt={trip['tt']}", f"phut={trip['phut']}", f'tx="{trip["tx"]}"', f"ghi={trip['ghi']}"]
        rng.shuffle(fields)
        clock = 7 * 60 + trip["luc"]
        rows.append(f"[2026-04-{2 + clock // 1440:02} {clock // 60 % 24:02}:{clock % 60:02}:{rng.randint(0, 59):02}] {' '.join(fields)}")
    room.put({"giao.log": "".join(f"{row}\n" for row in rows)})


def _lines(rows):
    return "".join(f"{row}\n" for row in rows)


def setup_bao_nhieu_huy(room, rng):
    trips = _trips(rng)
    _write(room, rng, trips)
    return {"_dung": sum(trip["tt"] == "HUY" for trip in trips)}


def check_bao_nhieu_huy(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_xe_tre(room, rng):
    trips = _trips(rng)
    late = [trip for trip in trips if trip["phut"] > 60]
    counts = Counter(trip["xe"] for trip in late)
    top = min(counts, key=lambda car: (counts[car], car))
    done = [trip for trip in trips if trip["tt"] == "XONG" and trip["phut"] <= 60]
    for trip in rng.sample(done, max(counts.values()) - counts[top] + 2):
        trip.update(xe=top, phut=rng.randint(61, 140))
    busy = next(car for car in counts if car != top)
    for trip in rng.sample([trip for trip in done if trip["phut"] <= 60], 30):
        trip["xe"] = busy
    for trip in rng.sample([trip for trip in trips if trip["tt"] == "HUY"], 12):
        trip.update(xe=busy, phut=99)
    _write(room, rng, trips)
    return {"_dung": top}


def check_xe_tre(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_trung_binh(room, rng):
    trips = _trips(rng)
    done = [trip for trip in trips if trip["tt"] == "XONG"]
    while sum(trip["phut"] for trip in done) * 100 // len(done) % 10 in (4, 5):
        done[0]["phut"] += 1
    _write(room, rng, trips)
    return {"_dung": f"{sum(trip['phut'] for trip in done) / len(done):.1f}"}


def check_trung_binh(room, facts, shell):
    expect_text(room, "tb.txt", facts["_dung"] + "\n")


def setup_giao_lai(room, rng):
    trips = _trips(rng)
    for trip in rng.sample(trips[:80], 12):
        trip.update(tt="HUY", phut=0)
    for trip in rng.sample(trips[80:], 6):
        trip.update(tt="HUY", phut=0)
    cancelled = rng.sample([n for n, trip in enumerate(trips[:80]) if trip["tt"] == "HUY"], 6)
    later = rng.sample([n for n, trip in enumerate(trips) if n >= 80 and trip["tt"] == "XONG"], 6)
    for first, second in zip(cancelled, later):
        trips[second]["don"] = trips[first]["don"]
    done = rng.sample([n for n, trip in enumerate(trips[:80]) if trip["tt"] == "XONG"], 3)
    undone = rng.sample([n for n, trip in enumerate(trips) if n >= 80 and trip["tt"] == "HUY"], 3)
    for first, second in zip(done, undone):
        trips[second]["don"] = trips[first]["don"]
    _write(room, rng, trips)
    return {"_dung": _lines(sorted(trips[n]["don"] for n in cancelled))}


def check_giao_lai(room, facts, shell):
    expect_text(room, "giao-lai.txt", facts["_dung"])


def setup_gio_ban(room, rng):
    trips = _trips(rng)
    hours = Counter((7 * 60 + trip["luc"]) // 60 for trip in trips)
    hour = rng.choice(sorted(hours)[1:-1])
    trips += [dict(rng.choice(trips), luc=(hour - 7) * 60 + rng.randint(0, 59), don=f"GX{n}") for n in range(max(hours.values()) - hours[hour] + 3)]
    trips.sort(key=lambda trip: trip["luc"])
    _write(room, rng, trips)
    return {"_dung": f"{hour % 24:02}"}


def check_gio_ban(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_tai_xe_sach(room, rng):
    trips = _trips(rng)
    clean = rng.sample(DRIVERS, 3)
    others = [name for name in DRIVERS if name not in clean]
    for trip in trips:
        if trip["tt"] == "HUY" and trip["tx"] in clean:
            trip["tx"] = rng.choice(others)
    cancelled = [trip for trip in trips if trip["tt"] == "HUY"]
    for name, trip in zip(others, cancelled):
        trip["tx"] = name
    _write(room, rng, trips)
    seen = {trip["tx"] for trip in trips}
    return {"_dung": _lines(sorted(seen - {trip["tx"] for trip in cancelled}))}


def check_tai_xe_sach(room, facts, shell):
    expect_text(room, "tai-xe.txt", facts["_dung"])
