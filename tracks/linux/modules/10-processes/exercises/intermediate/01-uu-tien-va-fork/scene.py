import time

from linuxkit import Miss, expect_text

def _program(room, name, body):
    text = f"#!/usr/bin/perl\nuse strict; use warnings; $| = 1;\n{body}\n"
    room.put({f"/usr/local/bin/{name}": text}, owner="root", mode=0o755)


def _start(room, name, *args, out="/dev/null"):
    """Chạy nền một chương trình dưới tên hoc, trả về PID."""
    script = 'out=$1; shift; setsid "$@" > "$out" 2>&1 < /dev/null & echo $!'
    return int(room.run(script, out, name, *args, user="hoc"))


def _status(room, pid, field):
    return room.run(r'grep -P "^$2:" "/proc/$1/status" 2> /dev/null | cut -f2- || true', str(pid), field).strip()


def _alive(room, pid):
    return _status(room, pid, "State")[:1] not in ("", "Z")


def _named(room, name):
    """PID của mọi tiến trình còn sống có đúng tên này."""
    return [int(pid) for pid in room.run('pgrep -x "$1" || true', name).split() if _alive(room, pid)]


FAMILY = "for (1 .. {count}) {{ if (fork == 0) {{ exec '/usr/local/bin/{child}'; }} }} sleep 1000 while 1;"


def _children(room, pid):
    return [int(child) for child in room.run('pgrep -P "$1" || true', str(pid)).split()]


def _nice(room, pid):
    return int(room.run('ps -o ni= -p "$1" || true', str(pid)).strip() or 0)


def setup_chay_nhuong(room, rng):
    _program(room, "nen-anh", "sleep 1000 while 1;")
    return {"muc": rng.choice([5, 12, 15, 19])}


def check_chay_nhuong(room, facts, shell):
    pids = _named(room, "nen-anh")
    if len(pids) != 1:
        raise Miss("Không có nen-anh nào đang chạy." if not pids else f"Có {len(pids)} nen-anh đang chạy, chỉ cần một.")
    if _status(room, pids[0], "State").startswith("T"):
        raise Miss("nen-anh đang bị tạm dừng.")
    if _nice(room, pids[0]) != facts["muc"]:
        raise Miss(f"nen-anh đang có độ nice {_nice(room, pids[0])}.")


def setup_ha_uu_tien(room, rng):
    _program(room, "tho-quet", "sleep 1000 while 1;")
    _program(room, "quet-kho", FAMILY.format(count=3, child="tho-quet"))
    pid = _start(room, "quet-kho")
    other = _start(room, "tho-quet")
    time.sleep(0.4)
    return {"_cha": pid, "_con": _children(room, pid), "_khac": other}


def check_ha_uu_tien(room, facts, shell):
    for pid in [facts["_cha"], *facts["_con"]]:
        if not _alive(room, pid):
            raise Miss("Có tiến trình đã bị dừng. Gõ redo để làm lại.")
        if _nice(room, pid) != 10:
            again = " User thường không giảm lại được, gõ redo để làm lại." if _nice(room, pid) > 10 else ""
            raise Miss(f"Tiến trình {pid} đang có độ nice {_nice(room, pid)}.{again}")
    if not _alive(room, facts["_khac"]):
        raise Miss("tho-quet không thuộc quet-kho đã bị dừng. Gõ redo để làm lại.")
    if _nice(room, facts["_khac"]) != 0:
        raise Miss("tho-quet không thuộc quet-kho cũng bị đổi độ nice. Gõ redo để làm lại.")


def setup_ca_nhom(room, rng):
    _program(room, "tho-may", "sleep 1000 while 1;")
    _program(room, "xuong", FAMILY.format(count=rng.randint(3, 5), child="tho-may"))
    pid = _start(room, "xuong")
    other = _start(room, "tho-may")
    time.sleep(0.4)
    return {"_nha": [pid, *_children(room, pid)], "_khac": other}


def check_ca_nhom(room, facts, shell):
    if not _alive(room, facts["_khac"]):
        raise Miss("tho-may không thuộc xuong cũng bị dừng mất rồi. Gõ redo để làm lại.")
    left = [pid for pid in facts["_nha"] if _alive(room, pid)]
    if left:
        raise Miss(f"Còn {len(left)} tiến trình của xuong đang chạy.")


def setup_mo_coi(room, rng):
    _program(room, "lac-loai", "sleep 1000 while 1;")
    _program(room, "co-cha", FAMILY.format(count=rng.randint(2, 4), child="lac-loai"))
    lost = [_start(room, "co-cha") for _ in range(2)]
    kept = _start(room, "co-cha")
    time.sleep(0.4)
    orphans = [pid for parent in lost for pid in _children(room, parent)]
    room.run('kill -9 "$@"; sleep 0.2', *map(str, lost))
    return {"_dung": {str(pid) for pid in orphans if _status(room, pid, "PPid") == "1"}, "_moi": [*orphans, *_children(room, kept)]}


def check_mo_coi(room, facts, shell):
    if any(not _alive(room, pid) for pid in facts["_moi"]):
        raise Miss("Có lac-loai đã bị dừng. Gõ redo để làm lại.")
    got = room.read("ds.txt").split()
    if odd := set(got) - facts["_dung"]:
        raise Miss(f"ds.txt có dòng không đúng: {min(odd)!r}.")
    if missing := facts["_dung"] - set(got):
        raise Miss(f"ds.txt còn thiếu {len(missing)} tiến trình.")


def setup_zombie(room, rng):
    names = rng.sample(["cha-hu", "quen-con", "bo-mac", "vo-tam"], 3)
    _program(room, "da-chet", "exit 3;")
    _program(room, "con-song", "sleep 1000 while 1;")
    for index, name in enumerate(names):
        _program(room, name, FAMILY.format(count=1, child="da-chet" if index == 0 else "con-song"))
    pids = {name: _start(room, name) for name in rng.sample(names, 3)}
    time.sleep(0.4)
    return {"_cha": names[0], "_con_lai": [pids[name] for name in names[1:]]}


def check_zombie(room, facts, shell):
    expect_text(room, "cha.txt", facts["_cha"] + "\n")
    if any(not _alive(room, pid) for pid in facts["_con_lai"]):
        raise Miss("Có tiến trình không liên quan bị dừng. Gõ redo để làm lại.")
    if room.run("ps -eo stat= | grep -c ^Z || true").strip() != "0":
        raise Miss("Zombie vẫn còn đó.")
