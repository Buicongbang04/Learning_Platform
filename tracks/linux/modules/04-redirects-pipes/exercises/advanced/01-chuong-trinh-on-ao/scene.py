from collections import Counter

from linuxkit import Miss, expect_text, tree

PRINTER = """#!/bin/bash
echo x >> /var/tmp/.lan-in
{lines}
exit {code}
"""
SAMPLE = """#!/bin/bash
echo x >> /var/tmp/.lan-lenh
echo "tham số: $# [$1] [$2]"
echo "dòng lỗi" >&2
exit $1
"""


def _printer(room, rng):
    data = [f"trang {i}: {rng.randint(100, 999)} dòng" for i in range(1, rng.randint(10, 18))]
    trays = rng.sample(range(1, 9), 3)
    errors = [f"LỖI kẹt giấy ở khay {trays[0]}"] * rng.randint(5, 7) + [f"LỖI hết mực khay {trays[1]}"] * rng.randint(2, 4) + ["LỖI nắp mở"]
    warnings = [f"CẢNH BÁO: trang {page} in nhạt (chưa phải LỖI)" for page in rng.sample(range(20, 90), 9)]
    lines = [(1, text) for text in data] + [(2, text) for text in errors + warnings]
    order = rng.sample(range(len(lines)), len(lines))
    pages = iter(data)
    mixed = [(way, next(pages) if way == 1 else text) for way, text in (lines[i] for i in order)]
    code = rng.randint(3, 99)
    script = "\n".join(f"echo '{text}'{' >&2' if way == 2 else ''}" for way, text in mixed)
    room.put({"/usr/local/bin/may-in": PRINTER.format(lines=script, code=code)}, owner="root", mode=0o755)
    room.run("install -m 666 /dev/null /var/tmp/.lan-in")
    return {
        "_du_lieu": "".join(f"{text}\n" for text in data),
        "_loi": "".join(f"{text}\n" for way, text in mixed if text.startswith("LỖI")),
        "_tat_ca": "".join(f"{text}\n" for _, text in mixed),
        "_nhieu": [str(errors.count(errors[0])), *errors[0].split()],
        "_so_loi": len(errors),
        "_ma": code,
    }


def _once(room):
    times = len(room.read("/var/tmp/.lan-in").split())
    if times != 1:
        raise Miss("may-in chưa được chạy." if times == 0 else f"may-in đã chạy {times} lần, đề chỉ cho một lần. Gõ redo để làm lại.")


def setup_ba_loai(room, rng):
    return _printer(room, rng)


def check_ba_loai(room, facts, shell):
    _once(room)
    expect_text(room, "du-lieu.txt", facts["_du_lieu"])
    if room.exists("loi.txt") and "CẢNH BÁO" in room.read("loi.txt"):
        raise Miss("loi.txt lẫn dòng CẢNH BÁO.")
    expect_text(room, "loi.txt", facts["_loi"])
    dirty = room.run("grep -rl 'CẢNH BÁO' . --exclude=.bash_history || true").split("\n")[0]
    if dirty:
        raise Miss(f"Dòng CẢNH BÁO còn nằm trong {dirty.removeprefix('./')}.")


def setup_chi_loi_qua_pipe(room, rng):
    return _printer(room, rng)


def check_chi_loi_qua_pipe(room, facts, shell):
    got = room.read("top-loi.txt").split("\n")
    if len([line for line in got if line.strip()]) != 1:
        raise Miss("top-loi.txt cần đúng một dòng.")
    if got[0].split() != facts["_nhieu"]:
        raise Miss(f"top-loi.txt đang ghi {got[0].strip()!r}, chưa đúng.")


def setup_vua_chay_vua_ghi(room, rng):
    return _printer(room, rng)


def check_vua_chay_vua_ghi(room, facts, shell):
    _once(room)
    if Counter(room.read("day-du.txt").splitlines()) != Counter(facts["_tat_ca"].splitlines()):
        raise Miss("day-du.txt chưa có đúng mọi dòng may-in đã in.")
    expect_text(room, "so-loi.txt", f"{facts['_so_loi']}\n")


def setup_giu_ma_thoat(room, rng):
    return _printer(room, rng)


def check_giu_ma_thoat(room, facts, shell):
    if not room.exists("chay.sh"):
        raise Miss("Chưa có chay.sh.")
    room.run("rm -rf /tmp/thu-chay; mkdir /tmp/thu-chay; cp chay.sh /tmp/thu-chay; : > /var/tmp/.lan-in", user="hoc")
    script = "cd /tmp/thu-chay; HOME=/tmp/thu-chay timeout 10 bash chay.sh > man-hinh 2>&1 < /dev/null; echo $?"
    other = facts["_ma"] + 100
    room.run('sed -i "s/^exit .*/exit $1/" /usr/local/bin/may-in', str(other))
    try:
        code = room.run(script, user="hoc").strip()
    finally:
        room.run('sed -i "s/^exit .*/exit $1/" /usr/local/bin/may-in', str(facts["_ma"]))
    times = len(room.read("/var/tmp/.lan-in").split())
    if times != 1:
        raise Miss(f"Chạy chay.sh thì may-in chạy {times} lần.")
    want = Counter(facts["_tat_ca"].splitlines())
    if not room.exists("/tmp/thu-chay/nhat-ky.txt"):
        raise Miss("Chạy chay.sh không tạo ra nhat-ky.txt.")
    if Counter(room.read("/tmp/thu-chay/nhat-ky.txt").splitlines()) != want:
        raise Miss("nhat-ky.txt do chay.sh tạo chưa có đúng mọi dòng may-in đã in.")
    if Counter(room.read("/tmp/thu-chay/man-hinh").splitlines()) != want:
        raise Miss("Màn hình khi chạy chay.sh chưa có đúng mọi dòng may-in đã in.")
    if code != str(other):
        raise Miss(f"Khi may-in thoát với mã {other}, chay.sh thoát với mã {code}.")


def setup_im_lang_khi_tot(room, rng):
    return _printer(room, rng)


def check_im_lang_khi_tot(room, facts, shell):
    if not room.exists("im.sh"):
        raise Miss("Chưa có im.sh.")
    room.run("rm -rf /tmp/thu-im; mkdir /tmp/thu-im; cp im.sh /tmp/thu-im", user="hoc")
    room.put({"/tmp/lenh-thu": SAMPLE}, mode=0o755)
    room.run("install -m 666 /dev/null /var/tmp/.lan-lenh")
    before = room.run("ls -A /tmp /tmp/thu-im")
    script = "cd /tmp/thu-im; export HOME=/tmp/thu-im; out=$(timeout 10 bash im.sh /tmp/lenh-thu \"$1\" 'hai chữ' 2>&1 < /dev/null; echo \"ma=$?\"); echo \"$out\""
    quiet, loud = room.run(script, "0", user="hoc").strip(), room.run(script, "7", user="hoc").strip().split("\n")
    if quiet != "ma=0":
        raise Miss(f"Lệnh thành công mà im.sh vẫn in ra hoặc thoát sai mã: {quiet[:120]!r}.")
    if loud[-1] != "ma=7":
        raise Miss(f"Lệnh thoát với mã 7, còn im.sh thoát với {loud[-1]}.")
    if sorted(loud[:-1]) != sorted(["tham số: 2 [7] [hai chữ]", "dòng lỗi"]):
        raise Miss(f"Lệnh thất bại, im.sh in ra: {loud[:-1]}. Chưa đúng những gì lệnh đã in, hoặc tham số bị tách sai.")
    times = len(room.read("/var/tmp/.lan-lenh").split())
    if times != 2:
        raise Miss(f"Gọi im.sh hai lần thì lệnh bên trong chạy {times} lần.")
    if room.run("ls -A /tmp /tmp/thu-im") != before:
        raise Miss("im.sh để lại tệp sau khi chạy.")
