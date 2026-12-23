import re
import time

from linuxkit import Miss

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


def _stage(room, name, body):
    _program(room, name, body)


def setup_chay_nen(room, rng):
    _stage(room, "xu-ly", "print \"đang xử lý, còn lâu\\n\"; sleep 1000 while 1;")
    return {}


def check_chay_nen(room, facts, shell):
    pids = _named(room, "xu-ly")
    if not pids:
        raise Miss("Không có xu-ly nào đang chạy.")
    if len(pids) > 1:
        raise Miss(f"Có {len(pids)} xu-ly đang chạy, chỉ cần một.")
    if _status(room, pids[0], "State").startswith("T"):
        raise Miss("xu-ly đang bị tạm dừng, chưa chạy tiếp.")


def setup_hoi_roi_chay(room, rng):
    code = rng.randint(1000, 9999)
    _stage(room, "nhap-lieu", "print 'Mã số: '; my $x = <STDIN> // ''; chomp $x; open my $f, '>', '/home/hoc/ma-da-nhan.txt'; print $f \"$x\\n\"; close $f; print \"đang nhập liệu\\n\"; sleep 1000 while 1;")
    return {"ma": code}


def check_hoi_roi_chay(room, facts, shell):
    pids = _named(room, "nhap-lieu")
    if not pids:
        raise Miss("Không có nhap-lieu nào đang chạy.")
    if len(pids) > 1:
        raise Miss(f"Có {len(pids)} nhap-lieu còn đó. jobs -l cho xem, giữ lại một.")
    if not room.exists("ma-da-nhan.txt"):
        raise Miss("nhap-lieu chưa nhận được mã số.")
    if room.read("ma-da-nhan.txt").strip() != str(facts["ma"]):
        raise Miss(f"nhap-lieu nhận được mã {room.read('ma-da-nhan.txt').strip()!r}.")
    if _status(room, pids[0], "State").startswith("T"):
        raise Miss("nhap-lieu đang bị tạm dừng, chưa chạy tiếp.")


def setup_mot_trong_ba(room, rng):
    _stage(room, "tai", "my $n = shift // 0; open my $f, '>>', '/var/tmp/.da-tai'; print $f \"$n\\n\"; close $f; sleep 1000 while 1;")
    room.run("install -m 666 /dev/null /var/tmp/.da-tai")
    return {}


def check_mot_trong_ba(room, facts, shell):
    started = set(room.read("/var/tmp/.da-tai").split())
    if missing := {"1", "2", "3"} - started:
        raise Miss(f"tai {min(missing)} chưa từng chạy, hoặc bị dừng trước khi kịp khởi động. Chạy lại nó rồi chờ một giây.")
    running = [room.run('tr "\\0" " " < "/proc/$1/cmdline"', str(pid)).split()[-1] for pid in _named(room, "tai") if not _status(room, pid, "State").startswith("T")]
    if "2" in running:
        raise Miss("tai 2 vẫn đang chạy.")
    if _named(room, "tai") and len(_named(room, "tai")) != len(running):
        raise Miss("Có một tai đang bị tạm dừng chứ chưa kết thúc.")
    for number in "13":
        if running.count(number) != 1:
            raise Miss(f"Đang có {running.count(number)} tai {number} chạy, cần đúng một.")


def setup_song_tiep(room, rng):
    _stage(room, "dem-gio", "my $n = 0; while (1) { print 'giây ', $n++, \"\\n\"; sleep 1; }")
    return {}


def check_song_tiep(room, facts, shell):
    pids = _named(room, "dem-gio")
    if len(pids) != 1:
        raise Miss("Không có dem-gio nào đang chạy." if not pids else f"Có {len(pids)} dem-gio đang chạy, chỉ cần một.")
    pid = pids[0]
    if _status(room, pid, "State").startswith("T"):
        raise Miss("dem-gio đang bị tạm dừng.")
    ignores = int(_status(room, pid, "SigIgn") or "0", 16) & 1
    group, terminal = room.run('ps -o pgid=,tty= -p "$1"', str(pid)).split()
    since = re.split(r"dem-gio[^\n;]*?(?<![>&])&(?![>&])", shell.history)[-1]
    disowned = re.search(r"disown\s+-\w*h", since) or int(group) not in shell.jobs
    if not ignores and terminal != "?" and not disowned:
        raise Miss("dem-gio đang chạy, nhưng sẽ bị dừng khi terminal đóng.")
    if room.run('readlink "/proc/$1/fd/1" || true', str(pid), user="hoc").strip() != "/home/hoc/dem-gio.log":
        raise Miss("Kết quả của dem-gio không đi vào dem-gio.log ở thư mục nhà.")


def setup_cho_het(room, rng):
    _stage(room, "ve-tranh", "my $n = shift // 0; sub moc { open my $f, '>', \"/var/tmp/.ve/$n.$_[0]\"; close $f } moc('dau'); sleep 10 + 2 * $n; moc('cuoi');")
    room.run("install -d -m 777 /var/tmp/.ve")
    return {}


def check_cho_het(room, facts, shell):
    if _named(room, "ve-tranh"):
        raise Miss("Vẫn còn ve-tranh đang chạy.")
    marks = dict(row.split() for row in room.run("cd /var/tmp/.ve; stat -c '%n %.Y' * 2> /dev/null || true").splitlines())
    if missing := [number for number in "123" if f"{number}.cuoi" not in marks]:
        raise Miss(f"ve-tranh {missing[0]} chưa chạy xong lần nào.")
    last = [(float(marks[f"{number}.dau"]), float(marks[f"{number}.cuoi"])) for number in "123"]
    if max(start for start, _ in last) > min(end for _, end in last):
        raise Miss("Lần chạy gần nhất của ba việc không trùng thời gian với nhau. Gõ redo để làm lại.")
    if not room.exists("xong.txt"):
        raise Miss("Chưa có xong.txt.")
    if float(room.run("stat -c %.Y xong.txt")) < max(end for _, end in last):
        raise Miss("xong.txt được tạo khi còn việc chưa xong. Gõ redo để làm lại.")
