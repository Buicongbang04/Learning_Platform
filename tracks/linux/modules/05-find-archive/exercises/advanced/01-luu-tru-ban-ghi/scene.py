from linuxkit import Miss, expect_text, tree


def _months(rng, count):
    start = rng.randint(2023, 2026) * 12 + rng.randint(0, 11)
    return [f"{n // 12}-{n % 12 + 1:02}" for n in range(start, start + count)]


def _compare(have, want, place, source=True):
    """`source`: `place` là dữ liệu gốc, mất nội dung ở đó thì chỉ còn cách làm lại."""
    lost = source and any(value != "d" and value not in have.values() for value in want.values())
    again = " Có dữ liệu đã mất, gõ redo để làm lại." if lost else ""
    missing, extra = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    if missing:
        raise Miss(f"{place} thiếu {len(missing)} mục, ví dụ \"{missing[0]}\"" + (f", trong khi có \"{extra[0]}\"." if extra else ".") + again)
    if extra:
        raise Miss(f"{place} có {len(extra)} mục không nên có, ví dụ \"{extra[0]}\".{again}")
    changed = sorted(name for name in want if have[name] != want[name])
    if changed:
        raise Miss(f"\"{changed[0]}\" trong {place} không đúng nội dung.{again}")


def setup_gom_theo_thang(room, rng):
    days = [f"{month}-{day:02}_ca-{shift}.log" for month in _months(rng, 7) for day in rng.sample(range(1, 29), 12) for shift in (1, 2)]
    keep = ["doc toi.txt", "mau_ca-1.log"]
    room.put({f"ban-ghi/{name}": f"{name} {rng.random()}\n" for name in days + keep})
    before = tree(room, "ban-ghi")
    want = {"": "d"} | {name: before[name] for name in keep}
    for name in days:
        want |= {name[:7]: "d", f"{name[:7]}/{name}": before[name]}
    return {"_can": want}


def check_gom_theo_thang(room, facts, shell):
    _compare(tree(room, "ban-ghi"), facts["_can"], "ban-ghi")


def setup_nen_thang_cu(room, rng):
    months = _months(rng, 8)
    cut = rng.randint(3, 5)
    room.put({f"ban-ghi/{month}/ngay {day}.log": f"{rng.random()}\n" * 20 for month in months for day in rng.sample(range(1, 29), 4)})
    room.run("mkdir luu", user="hoc")
    before = tree(room, "ban-ghi")
    old = {month: {name: value for name, value in before.items() if name.startswith(month)} for month in months[:cut]}
    keep = {name: value for name, value in before.items() if name[:7] not in months[:cut]}
    return {"moc": months[cut], "_cu": old, "_giu": keep}


def check_nen_thang_cu(room, facts, shell):
    want = {f"{month}.tar.gz" for month in facts["_cu"]}
    have = set(tree(room, "luu")) - {""}
    if have != want:
        name = min(have ^ want)
        raise Miss(f"luu có thừa {name}." if name in have else f"luu chưa có {name}.")
    for month, files in facts["_cu"].items():
        script = 'rm -rf /run/mo; mkdir /run/mo; gzip -t "$1" && tar xzf "$1" -C /run/mo && echo xong'
        if room.run(script, f"/home/hoc/luu/{month}.tar.gz", check=False) != "xong\n":
            raise Miss(f"luu/{month}.tar.gz không phải gói tar nén gzip dùng được.")
        _compare(tree(room, "/run/mo"), {"": "d"} | files, f"luu/{month}.tar.gz", source=False)
    _compare(tree(room, "ban-ghi"), facts["_giu"], "ban-ghi")


def setup_goi_hong(room, rng):
    names = [f"goi {n}.tar.gz" if n % 4 == 0 else f"goi-{n}.tar.gz" for n in rng.sample(range(10, 99), 14)]
    names[0] = f"goi {rng.randint(100, 199)}.tar.gz"
    bad = [names[0], *rng.sample(names[1:], 3)]
    script = """
    mkdir -p goi /run/tam && head -c 30000 /dev/urandom > /run/tam/du-lieu
    tar -czf /run/tam/tot.tar.gz -C /run/tam du-lieu
    head -c 20000 /run/tam/tot.tar.gz > /run/tam/hong
    for ten; do cp /run/tam/tot.tar.gz "goi/$ten"; done
    chown -R hoc: goi
    """
    room.run(script, *names)
    for name in bad:
        room.run('cat /run/tam/hong > "goi/$1"', name)
    room.run("rm -r /run/tam")
    return {"_hong": bad, "_truoc": tree(room, "goi")}


def check_goi_hong(room, facts, shell):
    got = [line for line in room.read("hong.txt").split("\n") if line.strip()]
    if not got:
        raise Miss("hong.txt đang trống.")
    if wrong := sorted(set(got) - set(facts["_hong"])):
        raise Miss(f"hong.txt có dòng không đúng: \"{wrong[0]}\".")
    if len(set(got)) != len(facts["_hong"]):
        raise Miss(f"hong.txt còn thiếu {len(facts['_hong']) - len(set(got))} gói.")
    if len(got) != len(set(got)):
        raise Miss("hong.txt có dòng lặp lại.")
    _compare(tree(room, "goi"), facts["_truoc"], "goi")


def setup_xoa_khi_da_co(room, rng):
    names = [f"don {n}.txt" if n % 3 == 0 else f"don-{n}.txt" for n in rng.sample(range(100, 999), 24)]
    saved, changed, new = names[:15], names[15:20], names[20:]
    room.put({f"goc/{name}": f"{name} {rng.random()}\n" for name in saved + changed})
    room.run("tar -czf luu.tar.gz goc", user="hoc")
    room.put({f"goc/{name}": f"{name} {rng.random()}\n" for name in changed + new})
    before = tree(room, "goc")
    return {"_can": {name: value for name, value in before.items() if name not in saved}, "_goi": tree(room, "luu.tar.gz")}


def check_xoa_khi_da_co(room, facts, shell):
    if tree(room, "luu.tar.gz") != facts["_goi"]:
        raise Miss("luu.tar.gz đã bị thay đổi hoặc bị xoá. Gõ redo để làm lại.")
    _compare(tree(room, "goc"), facts["_can"], "goc")


def setup_tim_trong_goi(room, rng):
    code = f"DH{rng.randint(1000, 9999)}"
    months = _months(rng, 6)
    rng.shuffle(months)
    lots = [f"lo-{n}" for n in rng.sample(range(1, 60), 6)]
    target, decoy = rng.sample(range(6), 2)
    for index, (lot, month) in enumerate(zip(lots, months)):
        days = rng.sample(range(1, 29), 8)
        texts = {f"{month}/ngay-{day}.log": "".join(f"DH{rng.randint(10000, 99999)}9 xong\n" for _ in range(30)) for day in days}
        chosen = f"{month}/ngay-{days[3]}.log"
        if index == target:
            texts[chosen] += f"{code} xong\n"
            answer = f"{lot}.tar.gz {chosen}"
        if index == decoy:
            texts[chosen] += f"{code}7 xong\nX{code} huỷ\n"
        room.put({f"/tmp/nguon/{path}": text for path, text in texts.items()})
        room.run('mkdir -p luu && tar -czf "luu/$1.tar.gz" -C /tmp/nguon "$2" && rm -r /tmp/nguon/*', lot, month)
    room.run("rm -r /tmp/nguon; chown -R hoc: luu")
    return {"ma": code, "_dung": answer}


def check_tim_trong_goi(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_giu_ban_moi(room, rng):
    count = rng.randint(4, 6)
    names = [f"ban {n}.sql" if n % 2 else f"ban-{n}.sql" for n in rng.sample(range(100, 999), 15)]
    room.put({f"kho/{name}": f"{name}\n" for name in names})
    for age, name in enumerate(names, 1):
        room.run('touch -d "$2 hours ago" -- "kho/$1"', name, str(age * 7))
    before = tree(room, "kho")
    return {"so": count, "_can": {name: before[name] for name in ["", *names[:count]]}}


def check_giu_ban_moi(room, facts, shell):
    _compare(tree(room, "kho"), facts["_can"], "kho")
