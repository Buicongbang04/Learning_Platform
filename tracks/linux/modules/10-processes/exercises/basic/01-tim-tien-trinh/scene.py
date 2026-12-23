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


def _answer(room, want):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == str(want):
        return
    expect_text(room, "tra-loi.txt", f"{want}\n")


def _need(room, pid, name):
    if not _alive(room, pid):
        raise Miss(f"Tiến trình {name} không còn chạy. Gõ redo để làm lại.")


def setup_tim_pid(room, rng):
    for name in ("may-in", "may-in-phu", "xem-may-in"):
        _program(room, name, "sleep 1000 while 1;")
    names = rng.sample(["may-in", "may-in-phu", "xem-may-in", "may-in-phu"], 4)
    pids = {name: _start(room, name) for name in names}
    return {"_dung": pids["may-in"]}


def check_tim_pid(room, facts, shell):
    _need(room, facts["_dung"], "may-in")
    _answer(room, facts["_dung"])


def setup_tham_so(room, rng):
    _program(room, "phuc-vu", "sleep 1000 while 1;")
    port = rng.randint(3000, 9999)
    args = [f"--cong={port}", f"--so-luong={rng.randint(1, 9)}", "--im-lang", f"--cong-phu={rng.randint(3000, 9999)}"]
    rng.shuffle(args)
    return {"_pid": _start(room, "phuc-vu", *args), "_dung": port}


def check_tham_so(room, facts, shell):
    _answer(room, facts["_dung"])


def setup_ton_ram(room, rng):
    names = [f"kho-{word}" for word in rng.sample(["sach", "bao", "anh", "phim", "nhac"], 4)]
    sizes = rng.sample([5, 15, 25, 60], 4)
    for name, size in zip(names, sizes):
        _program(room, name, "my $x = 'x' x ($ARGV[0] * 1048576); sleep 1000 while 1;")
        _start(room, name, str(size))
    time.sleep(0.5)
    return {"_dung": names[sizes.index(60)]}


def check_ton_ram(room, facts, shell):
    _answer(room, facts["_dung"])


def setup_ton_cpu(room, rng):
    _program(room, "tinh-toan", "my $busy = shift; while (1) { my $end = (times)[0] + $busy; 1 while (times)[0] < $end; select(undef, undef, undef, 0.2); }")
    load = rng.sample([0.1, 0, 0, 0, 0, 0], 6)
    pids = [_start(room, "tinh-toan", str(value)) for value in load]
    time.sleep(1.5)
    return {"_dung": pids[load.index(0.1)]}


def check_ton_cpu(room, facts, shell):
    _need(room, facts["_dung"], "đang ngốn CPU")
    _answer(room, facts["_dung"])


def setup_tien_trinh_cha(room, rng):
    parents = rng.sample(["dieu-phoi", "len-lich", "trong-coi", "gac-cong"], 3)
    _program(room, "bi-goi", "sleep 1000 while 1;")
    _program(room, "khac-goi", "sleep 1000 while 1;")
    for index, name in enumerate(parents):
        child = "bi-goi" if index == 0 else "khac-goi"
        _program(room, name, f"if (fork == 0) {{ exec '/usr/local/bin/{child}'; }} sleep 1000 while 1;")
    for name in rng.sample(parents, 3):
        _start(room, name)
    time.sleep(0.3)
    return {"_dung": parents[0]}


def check_tien_trinh_cha(room, facts, shell):
    _answer(room, facts["_dung"])


def setup_dang_ghi(room, rng):
    path = f"/home/hoc/{rng.choice(['luu/tam', '.bo-nho', 'web/nhat-ky'])}/so-{rng.randint(10, 99)}.txt"
    room.put({path: "", f"/home/hoc/luu/so-{rng.randint(100, 200)}.txt": "cũ\n"})
    _program(room, "ghi-so", "open my $f, '>>', shift or die; $f->autoflush(1); use IO::Handle; while (1) { print $f time, \"\\n\"; sleep 2; }")
    room.run('mv /usr/local/bin/ghi-so /usr/local/lib/ghi-so && printf \'#!/usr/bin/perl\\n$0 = "ghi-so"; @ARGV = ("%s"); do "/usr/local/lib/ghi-so";\\n\' "$1" > /usr/local/bin/ghi-so && chmod 755 /usr/local/bin/ghi-so', path)
    pid = _start(room, "ghi-so")
    time.sleep(0.3)
    return {"_pid": pid, "_dung": path}


def check_dang_ghi(room, facts, shell):
    _need(room, facts["_pid"], "ghi-so")
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() in ("~" + facts["_dung"].removeprefix("/home/hoc"), facts["_dung"].removeprefix("/home/hoc/")):
        raise Miss("Đúng tệp rồi, nhưng đề cần đường dẫn đầy đủ, bắt đầu bằng /.")
    _answer(room, facts["_dung"])
