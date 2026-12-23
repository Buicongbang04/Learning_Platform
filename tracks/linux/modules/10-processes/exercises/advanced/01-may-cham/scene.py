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


BUSY = "my $busy = shift; while (1) { my $end = (times)[0] + $busy; 1 while (times)[0] < $end; select(undef, undef, undef, 0.2); }"
LISTEN = "use IO::Socket::INET; my $s = IO::Socket::INET->new(Listen => 5, LocalAddr => '127.0.0.1', LocalPort => shift, Reuse => 1) or die \"Address already in use\\n\"; sleep 1000 while 1;"


def _still(room, pids):
    if any(not _alive(room, pid) for pid in pids):
        raise Miss("Có tiến trình không liên quan bị dừng. Gõ redo để làm lại.")


def setup_ngon_cpu(room, rng):
    _program(room, "xu-ly", BUSY)
    load = rng.sample([0.1, 0, 0, 0, 0, 0], 6)
    pids = [_start(room, "xu-ly", str(value)) for value in load]
    time.sleep(1)
    guilty = pids[load.index(0.1)]
    return {"_pid": guilty, "_ban": [pid for pid in pids if pid != guilty]}


def check_ngon_cpu(room, facts, shell):
    _still(room, facts["_ban"])
    if _alive(room, facts["_pid"]):
        raise Miss("Tiến trình ngốn CPU vẫn đang chạy.")


def setup_log_phinh(room, rng):
    writer = "my ($path, $size, $wait) = @ARGV; open my $f, '>>', $path or die; $f->autoflush(1); while (1) { print $f 'x' x $size, \"\\n\" if $size; select(undef, undef, undef, $wait); }"
    names = rng.sample(["gui-thu", "dong-bo", "bao-cao", "kiem-tra"], 4)
    files = rng.sample(["a.log", "b.log", "app.log", "loi.log"], 4)
    room.put({f"nhat-ky/{name}": "bắt đầu\n" * rng.randint(1, 4000) for name in files})
    pids = []
    for index, (name, file) in enumerate(zip(names, files)):
        _program(room, name, "use IO::Handle; " + writer)
        pids.append(_start(room, name, f"/home/hoc/nhat-ky/{file}", *(["4000", "0.3"] if index == 0 else ["0", "1"])))
    time.sleep(0.3)
    return {"_pid": pids[0], "_ban": pids[1:], "_tep": f"nhat-ky/{files[0]}"}


def check_log_phinh(room, facts, shell):
    _still(room, facts["_ban"])
    if _alive(room, facts["_pid"]):
        raise Miss("Tệp đó vẫn đang bị ghi thêm.")
    if not room.exists(facts["_tep"]) or not room.run('stat -c %s "$1"', facts["_tep"]).strip("0\n"):
        raise Miss(f"{facts['_tep']} đã bị xoá hoặc làm rỗng. Gõ redo để làm lại.")


def setup_cong_bi_chiem(room, rng):
    port, other = rng.sample(range(3000, 9000), 2)
    names = rng.sample(["thu-nghiem", "ban-cu", "tam-thoi"], 2)
    for name in names:
        _program(room, name, LISTEN)
    _program(room, "web", f"@ARGV = ({port}); {LISTEN}")
    blocker = _start(room, names[0], str(port))
    neighbour = _start(room, names[1], str(other))
    time.sleep(0.4)
    return {"cong": port, "_pid": blocker, "_ban": [neighbour]}


def check_cong_bi_chiem(room, facts, shell):
    _still(room, facts["_ban"])
    if _alive(room, facts["_pid"]):
        raise Miss(f"Cổng {facts['cong']} vẫn đang bị chiếm.")
    pids = _named(room, "web")
    if not pids:
        raise Miss("Cổng đã trống, nhưng web chưa chạy.")
    if _status(room, pids[0], "State").startswith("T"):
        raise Miss("web đang bị tạm dừng.")
    if not room.run('lsof -nP -iTCP:"$1" -sTCP:LISTEN -t || true', str(facts["cong"]), user="hoc").strip():
        raise Miss(f"web đang chạy nhưng chưa nhận kết nối ở cổng {facts['cong']}.")


def setup_song_lai(room, rng):
    keeper = rng.choice(["trong-coi", "bao-ve", "giu-nhip"])
    _program(room, "thu-thap", "sleep 1000 while 1;")
    _program(room, "thu-vien", "sleep 1000 while 1;")
    _program(room, keeper, "while (1) { my $pid = fork; if ($pid == 0) { exec '/usr/local/bin/thu-thap'; } waitpid $pid, 0; sleep 1; }")
    neighbour = _start(room, "thu-vien")
    pid = _start(room, keeper)
    time.sleep(0.4)
    return {"_giu": pid, "_ban": [neighbour]}


def check_song_lai(room, facts, shell):
    _still(room, facts["_ban"])
    if _named(room, "thu-thap"):
        raise Miss("Vẫn có thu-thap đang chạy.")
    if _alive(room, facts["_giu"]):
        time.sleep(1.5)
        if _named(room, "thu-thap"):
            raise Miss("thu-thap vừa sống lại.")
        raise Miss("thu-thap đang tạm vắng, nhưng thứ khởi động lại nó vẫn còn chạy.")


WAITER = r"""
use IO::Handle;
my $home = '/home/hoc';
open my $log, '>>', "$home/.tong-ket/nhat-ky" or die; $log->autoflush(1);
my $lock = "$home/.tong-ket/khoa";
while (-e $lock) { open my $f, '<', $lock; my $who = <$f> // ''; chomp $who; print $log "đang chờ khoá $lock, PID $who giữ\n"; sleep 1; }
print $log "có khoá, bắt đầu tính\n";
open my $out, '>', "$home/ket-qua.txt"; print $out "TONG\n"; close $out;
sleep 1000 while 1;
"""


def setup_cho_khoa(room, rng):
    total = rng.randint(1000, 9999)
    _program(room, "tong-ket", WAITER.replace("TONG", f"Tổng kết: {total}"))
    dead = int(room.run("true & echo $!; wait", user="hoc"))
    room.put({".tong-ket/khoa": f"{dead}\n", ".tong-ket/nhat-ky": ""})
    pid = _start(room, "tong-ket")
    time.sleep(0.3)
    return {"_pid": pid, "_dung": f"Tổng kết: {total}\n"}


def check_cho_khoa(room, facts, shell):
    if not _alive(room, facts["_pid"]):
        raise Miss("tong-ket đã bị dừng. Gõ redo để làm lại.")
    if not room.exists("ket-qua.txt") and not room.exists(".tong-ket/khoa"):
        time.sleep(1.5)
    if not room.exists("ket-qua.txt"):
        raise Miss("tong-ket vẫn đang chờ, chưa có ket-qua.txt.")
    expect_text(room, "ket-qua.txt", facts["_dung"])
