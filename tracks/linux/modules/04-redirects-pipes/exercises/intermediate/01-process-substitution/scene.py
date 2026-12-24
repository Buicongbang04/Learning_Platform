from linuxkit import Miss, expect_text, tree

NAMES = ["An", "Bảo", "Chi", "Dung", "Giang", "Hà", "Khoa", "Lam", "Mai", "Nam", "Oanh", "Phong", "Quân", "Sơn", "Tú", "Uyên", "Vinh", "Yến"]
PACKAGES = ["acl", "bash", "curl", "dash", "ed", "file", "gawk", "htop", "jq", "less", "mawk", "nano", "openssl", "patch", "rsync", "sed", "tar", "vim", "wget", "xz", "zip"]
LOOP = """#!/bin/bash
n=0
cat kq.txt | while read -r dong; do
  if [[ $dong == *OK* ]]; then
    n=$((n + 1))
  fi
done
echo "$n"
"""
SCANNER = """#!/bin/bash
if [ -s /var/tmp/.lan-quet ]; then echo "may-quet: chỉ quét được một lần, gõ redo để làm lại" >&2; exit 1; fi
echo x > /var/tmp/.lan-quet
{lines}
"""


def _lines(items):
    return "".join(f"{item}\n" for item in items)


def _sorted(room, items):
    return room.run("printf '%s\\n' \"$@\" | sort", *items, user="hoc")


def _shuffled(rng, items):
    return rng.sample(items, len(items))


def _program(room, name, text):
    room.put({f"/usr/local/bin/{name}": text}, owner="root", mode=0o755)


def setup_khac_nhau_gi(room, rng):
    people = [f"{a} {b}" for a in rng.sample(NAMES, 8) for b in rng.sample(NAMES, 8)]
    room.put({"cu.txt": _lines(_shuffled(rng, people[1:])), "moi.txt": _lines(_shuffled(rng, people))})
    return {"_dung": people[0], "_truoc": sorted(tree(room, "."))}


def check_khac_nhau_gi(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
    extra = sorted(set(tree(room, ".")) - set(facts["_truoc"]) - {"tra-loi.txt"})
    extra = [name for name in extra if not name.startswith(".")]
    if extra:
        raise Miss(f"Câu trả lời đúng, nhưng thư mục nhà còn tệp tạm {extra[0]}.")


def setup_chung_nhau(room, rng):
    both, only_a, only_b = [], [], []
    for index, name in enumerate(_shuffled(rng, NAMES)):
        [both, only_a, only_b][index % 3].append(name)
    room.put({"lop-a.txt": _lines(_shuffled(rng, both + only_a)), "lop-b.txt": _lines(_shuffled(rng, both + only_b))})
    return {"_dung": _sorted(room, both)}


def check_chung_nhau(room, facts, shell):
    expect_text(room, "chung.txt", facts["_dung"])


def setup_hai_lenh(room, rng):
    items = _shuffled(rng, PACKAGES)
    missing, extra, common = items[:4], items[4:7], items[7:]
    _program(room, "may-a", "#!/bin/bash\nprintf '%s\\n' " + " ".join(_shuffled(rng, common + missing)) + "\n")
    _program(room, "may-b", "#!/bin/bash\nprintf '%s\\n' " + " ".join(_shuffled(rng, common + extra)) + "\n")
    return {"_dung": _sorted(room, missing)}


def check_hai_lenh(room, facts, shell):
    expect_text(room, "thieu.txt", facts["_dung"])


def _results(rng):
    lines = [f"bài {i}: {rng.choice(['OK', 'OK', 'HỎNG'])}" for i in range(1, rng.randint(15, 40))]
    return lines, sum("OK" in line for line in lines)


def setup_vong_lap_mat_bien(room, rng):
    lines, count = _results(rng)
    room.put({"kq.txt": _lines(lines), "dem.sh": LOOP})
    other, other_count = _results(rng)
    while other_count == count:
        other, other_count = _results(rng)
    return {"_dung": count, "_khac": _lines(other), "_dem_khac": other_count}


def check_vong_lap_mat_bien(room, facts, shell):
    script = room.read("dem.sh")
    if "while" not in script:
        raise Miss("dem.sh không còn vòng lặp while.")
    out = room.run("timeout 5 bash dem.sh 2>&1 < /dev/null", user="hoc", check=False).strip()
    if out != str(facts["_dung"]):
        raise Miss(f"bash dem.sh in ra {out[:80]!r}, chưa đúng.")
    room.put({"/tmp/thu-dem/kq.txt": facts["_khac"], "/tmp/thu-dem/dem.sh": script})
    out = room.run("cd /tmp/thu-dem && timeout 5 bash dem.sh 2>&1 < /dev/null", user="hoc", check=False).strip()
    if out != str(facts["_dem_khac"]):
        raise Miss(f"Với một tệp kq.txt khác, dem.sh in ra {out[:80]!r}, chưa đúng.")


def setup_hai_luong(room, rng):
    good = [f"{code} đạt" for code in rng.sample(range(100, 999), 12)]
    kinds = [f"lỗi {rng.choice(['mờ', 'rách', 'ngược'])} khay {tray}" for tray in rng.sample(range(1, 9), 3)]
    bad = kinds + rng.choices(kinds, k=5)
    lines = [f"echo '{text}'" for text in good] + [f"echo '{text}' >&2" for text in bad]
    room.run("install -m 666 /dev/null /var/tmp/.lan-quet")
    _program(room, "may-quet", SCANNER.format(lines="\n".join(_shuffled(rng, lines))))
    return {"_ra": _sorted(room, good), "_loi": _sorted(room, sorted(set(bad)))}


def check_hai_luong(room, facts, shell):
    if not room.read("/var/tmp/.lan-quet"):
        raise Miss("may-quet chưa được chạy.")
    if room.exists("ket-qua.txt") and "lỗi" in room.read("ket-qua.txt"):
        raise Miss("ket-qua.txt lẫn cả dòng lỗi.")
    expect_text(room, "ket-qua.txt", facts["_ra"])
    expect_text(room, "loi.txt", facts["_loi"])
