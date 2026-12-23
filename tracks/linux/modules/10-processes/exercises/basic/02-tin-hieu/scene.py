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


def setup_dung_nhe(room, rng):
    text = f"Bài đang viết dở, trang {rng.randint(1, 99)}"
    _program(room, "soan-thao", f"$SIG{{TERM}} = sub {{ open my $f, '>', '/home/hoc/bai-luu.txt'; print $f \"{text}\\n\"; close $f; exit 0 }}; sleep 1000 while 1;")
    pid = _start(room, "soan-thao")
    time.sleep(0.3)
    return {"_pid": pid, "_dung": text + "\n"}


def check_dung_nhe(room, facts, shell):
    if _alive(room, facts["_pid"]):
        raise Miss("soan-thao vẫn đang chạy.")
    if not room.exists("bai-luu.txt"):
        raise Miss("soan-thao đã dừng nhưng không kịp lưu bài. Gõ redo để làm lại.")
    expect_text(room, "bai-luu.txt", facts["_dung"])


def setup_cung_dau(room, rng):
    _program(room, "bi-treo", "$SIG{$_} = 'IGNORE' for qw(TERM INT HUP QUIT); sleep 1000 while 1;")
    _program(room, "hang-xom", "sleep 1000 while 1;")
    pids = {name: _start(room, name) for name in rng.sample(["bi-treo", "hang-xom"], 2)}
    time.sleep(0.3)
    return {"_pid": pids["bi-treo"], "_ban": pids["hang-xom"]}


def check_cung_dau(room, facts, shell):
    if not _alive(room, facts["_ban"]):
        raise Miss("hang-xom cũng bị dừng mất rồi. Gõ redo để làm lại.")
    if _alive(room, facts["_pid"]):
        raise Miss("bi-treo vẫn còn sống.")


RELOAD = r"""
my $home = '/home/hoc';
sub nap { open my $c, '<', "$home/bao-gia.conf" or return; my ($g) = join('', <$c>) =~ /^\s*gia\s*=\s*(\S+)/m; open my $o, '>', "$home/dang-dung.txt"; print $o "$g\n"; close $o; }
$SIG{HUP} = \&nap; nap(); sleep 1000 while 1;
"""


def setup_nap_lai(room, rng):
    old, new = rng.sample(range(10, 99), 2)
    room.put({"bao-gia.conf": f"gia={old}\n"})
    _program(room, "bao-gia", RELOAD)
    pid = _start(room, "bao-gia")
    time.sleep(0.4)
    return {"gia": new, "_pid": pid}


def check_nap_lai(room, facts, shell):
    if not _alive(room, facts["_pid"]):
        raise Miss("bao-gia đã bị dừng, đề yêu cầu nó chạy liên tục. Gõ redo để làm lại.")
    if f"gia={facts['gia']}" not in room.read("bao-gia.conf").replace(" ", "").splitlines():
        raise Miss("bao-gia.conf chưa có giá mới.")
    if room.read("dang-dung.txt").strip() != str(facts["gia"]):
        raise Miss(f"Chương trình vẫn đang dùng giá {room.read('dang-dung.txt').strip()}.")


def setup_tam_dung(room, rng):
    _program(room, "nen-phim", "sleep 1 while 1;")
    pid = _start(room, "nen-phim")
    return {"_pid": pid}


def check_tam_dung(room, facts, shell):
    state = _status(room, facts["_pid"], "State")
    if not _alive(room, facts["_pid"]):
        raise Miss("nen-phim đã bị dừng hẳn, phần đã làm mất hết. Gõ redo để làm lại.")
    if not state.startswith("T"):
        raise Miss(f"nen-phim chưa bị tạm dừng, trạng thái đang là {state}.")


def setup_chay_tiep(room, rng):
    _program(room, "dong-bo", "sleep 1 while 1;")
    pid = _start(room, "dong-bo")
    time.sleep(0.2)
    room.run('kill -STOP "$1"', str(pid))
    return {"_pid": pid}


def check_chay_tiep(room, facts, shell):
    if not _alive(room, facts["_pid"]):
        raise Miss("dong-bo đã bị dừng hẳn. Gõ redo để làm lại.")
    if _status(room, facts["_pid"], "State").startswith("T"):
        raise Miss("dong-bo vẫn đang bị tạm dừng.")


def setup_theo_tham_so(room, rng):
    _program(room, "tho", "sleep 1000 while 1;")
    kinds = ["cu"] * rng.randint(2, 4) + ["moi"] * rng.randint(2, 4)
    rng.shuffle(kinds)
    pids = [(kind, _start(room, "tho", f"--ca={n}", f"--loai={kind}")) for n, kind in enumerate(kinds)]
    return {"_cu": [pid for kind, pid in pids if kind == "cu"], "_moi": [pid for kind, pid in pids if kind == "moi"]}


def check_theo_tham_so(room, facts, shell):
    if any(not _alive(room, pid) for pid in facts["_moi"]):
        raise Miss("Có tiến trình loại moi bị dừng nhầm. Gõ redo để làm lại.")
    left = sum(_alive(room, pid) for pid in facts["_cu"])
    if left:
        raise Miss(f"Còn {left} tiến trình loại cu đang chạy.")
