import base64
import shlex
import time

from linuxkit import Miss


def _say(name, args, stdin=""):
    shown = " ".join([f"./{name}", *(shlex.quote(arg) for arg in args)])
    return f"{shown}{' (có dữ liệu đưa vào)' if stdin else ''}"


def _call(room, name, *args, stdin="", where="/home/hoc", env=()):
    """Chạy ~/<name> dưới tên hoc, tối đa 10 giây. Trả về (mã thoát, kết quả, lỗi)."""
    room.put({"/tmp/.vao": stdin})
    script = 'rm -f /tmp/.ra /tmp/.loi; cd "$1"; shift 2; (ulimit -f 20000; exec timeout -k 1 10 env "$@" < /tmp/.vao > /tmp/.ra 2> /tmp/.loi); echo $?; head -c 100000 /tmp/.ra | base64 -w0; echo; head -c 100000 /tmp/.loi | base64 -w0; echo'
    code, out, err = room.run(script, where, name, *env, f"/home/hoc/{name}", *args, user="hoc").split("\n")[:3]
    if code in ("124", "137"):
        raise Miss(f"{_say(name, args, stdin)} chạy quá 10 giây chưa xong.")
    return int(code), base64.b64decode(out).decode(errors="replace"), base64.b64decode(err).decode(errors="replace")


def _need(room, name):
    """Script có thật, có dòng #! và chạy được."""
    if not room.exists(name):
        raise Miss(f"Chưa có {name} trong thư mục nhà.")
    if not room.read(name).startswith("#!"):
        raise Miss(f"Dòng đầu của {name} chưa nói nó chạy bằng chương trình nào.")
    if room.run('[ -x "$1" ] && echo co || true', f"/home/hoc/{name}", user="hoc") != "co\n":
        raise Miss(f"{name} chưa có quyền chạy.")


def _expect(room, name, args, out, code=0, stdin="", where="/home/hoc", env=()):
    """Script phải in đúng `out` và thoát với `code`. out=None: chỉ cần không in gì ra kết quả, và có lời báo lỗi."""
    got, text, err = _call(room, name, *args, stdin=stdin, where=where, env=env)
    say = " ".join([*env, _say(name, args, stdin)])
    if out is None:
        if text.strip():
            raise Miss(f"{say} phải báo lỗi, vậy mà in ra {text[:120]!r} ở luồng kết quả.")
        if not err.strip():
            raise Miss(f"{say} chưa báo gì ra luồng lỗi.")
    elif text.rstrip("\n") != out.rstrip("\n"):
        raise Miss(f"{say} in ra {text[:200]!r}, đề cần {out[:200]!r}." + (f" Luồng lỗi: {err.strip()[:150]}" if err.strip() else ""))
    if got != code:
        raise Miss(f"{say} thoát với mã {got}, đề cần mã {code}.")


SEND = """#!/bin/bash
echo "bat $1" >> /tmp/.nhat-ky
sleep 0.5
echo "đã xử lý $1"
echo "xong $1" >> /tmp/.nhat-ky
grep -qx -- "$1" /tmp/.hong && { echo "lỗi: $1" >&2; exit 3; }
exit 0
"""


def setup_song_song(room, rng):
    codes = [f"DH-{n}" for n in rng.sample(range(1000, 9999), 12)]
    room.put({"/usr/local/bin/gui": SEND}, owner="root", mode=0o755)
    room.put({"ds.txt": "\n".join(codes) + "\n", "/tmp/.hong": ""})
    return {"_ds": codes, "_hong": rng.sample(codes, 3)}


def check_song_song(room, facts, shell):
    _need(room, "gui-het.sh")
    room.put({"ds.txt": "\n".join(facts["_ds"]) + "\n"})
    for broken in (facts["_hong"], []):
        room.put({"/tmp/.hong": "".join(f"{code}\n" for code in broken), "/tmp/.nhat-ky": ""})
        began = time.monotonic()
        code, out, err = _call(room, "gui-het.sh")
        took = time.monotonic() - began
        log = [line.split() for line in room.read("/tmp/.nhat-ky").splitlines()]
        started = [name for word, name in log if word == "bat"]
        if sorted(started) != sorted(facts["_ds"]):
            raise Miss(f"gui được gọi {len(started)} lần cho {len(set(started))} mã, đề cần mỗi mã đúng một lần, tất cả {len(facts['_ds'])} mã.")
        if len([1 for word, _ in log if word == "xong"]) != len(started):
            raise Miss("gui-het.sh kết thúc khi còn việc đang chạy.")
        now = most = 0
        for word, _ in log:
            now += 1 if word == "bat" else -1
            most = max(most, now)
        if most > 4:
            raise Miss(f"Có lúc {most} lệnh gui chạy cùng lúc.")
        if took > 4:
            raise Miss(f"Mất {took:.1f} giây: gần như chạy lần lượt.")
        if sorted(line for line in out.split("\n") if line) != sorted(broken):
            raise Miss(f"Các đơn hỏng là {sorted(broken)}, script in ra {out.strip()[:150]!r}.")
        if code != bool(broken):
            raise Miss(f"Có {len(broken)} đơn hỏng, script thoát với mã {code}.")


SYNC = """#!/bin/bash
echo "bat $$" >> /tmp/.nhat-ky
sleep "$(cat /tmp/.cho)"
echo "xong $$" >> /tmp/.nhat-ky
exit "$(cat /tmp/.ma)"
"""


def setup_mot_ban(room, rng):
    room.put({"/usr/local/bin/dong-bo": SYNC}, owner="root", mode=0o755)
    room.put({"/tmp/.cho": "2\n", "/tmp/.ma": "0\n"})
    return {"_ma": rng.randint(3, 60)}


def check_mot_ban(room, facts, shell):
    _need(room, "chay-dong-bo.sh")
    def runs():
        return sum(line.startswith("bat") for line in room.read("/tmp/.nhat-ky").splitlines())

    room.put({"/tmp/.nhat-ky": "", "/tmp/.cho": "0\n", "/tmp/.ma": f"{facts['_ma']}\n"})
    code, out, err = _call(room, "chay-dong-bo.sh")
    if runs() != 1 or code != facts["_ma"]:
        raise Miss(f"Chạy một mình, dong-bo được gọi {runs()} lần và thoát với mã {facts['_ma']}; chay-dong-bo.sh thoát với mã {code}.")
    room.put({"/tmp/.nhat-ky": "", "/tmp/.cho": "3\n", "/tmp/.ma": "0\n"})
    first = "cd; setsid ./chay-dong-bo.sh > /dev/null 2>&1 < /dev/null & echo $!; for i in $(seq 40); do grep -q bat /tmp/.nhat-ky && break; sleep 0.1; done"
    group = room.run(first, user="hoc").strip()
    began = time.monotonic()
    code, out, err = _call(room, "chay-dong-bo.sh", where="/tmp")
    took = time.monotonic() - began
    called = runs()
    room.run('kill -9 -- "-$1" 2> /dev/null; sleep 0.3; true', group)
    if took > 1.5:
        raise Miss(f"Trong lúc một bản đang chạy, bản thứ hai không thoát ngay mà chạy mất {took:.1f} giây.")
    if called != 1:
        raise Miss("Trong lúc một bản đang chạy, bản thứ hai vẫn gọi dong-bo.")
    if code != 75 or not err.strip():
        raise Miss(f"Trong lúc một bản đang chạy, bản thứ hai thoát với mã {code}, luồng lỗi {err.strip()[:80]!r}.")
    room.put({"/tmp/.nhat-ky": "", "/tmp/.cho": "0\n"})
    code, out, err = _call(room, "chay-dong-bo.sh")
    if runs() != 1 or code:
        raise Miss(f"Bản trước bị kill -9, giờ chạy lại thì dong-bo được gọi {runs()} lần, mã thoát {code}.")


PRICE = """#!/bin/bash
for i in 1 2 3 4; do echo "món $i,$((i * 1000 + $(cat /tmp/.so)))"; sleep 0.4; [ -e /tmp/.hong ] && [ $i = 3 ] && exit 5; done
echo hết
"""


def setup_thay_tep(room, rng):
    room.put({"/usr/local/bin/tao-gia": PRICE}, owner="root", mode=0o755)
    room.put({"web/gia.txt": "món cũ,1\nhết\n", "web/index.html": "x\n", "/tmp/.so": "0\n"})
    return {"_so": rng.randint(1, 999)}


def check_thay_tep(room, facts, shell):
    _need(room, "cap-nhat.sh")
    n = facts["_so"]
    room.put({"/tmp/.so": f"{n}\n", "web/gia.txt": "món cũ,1\nhết\n"})
    watch = 'cd /; timeout 12 ~hoc/cap-nhat.sh > /dev/null 2>&1 < /dev/null & p=$!; while kill -0 $p 2> /dev/null; do md5sum < ~hoc/web/gia.txt 2>&1; sleep 0.05; done | sort -u; wait $p; echo "ma=$?"'
    whole = {room.run('printf "%b" "$1" | md5sum', text).strip() for text in ("món cũ,1\\nhết\\n", "".join(f"món {i},{i * 1000 + n}\\n" for i in range(1, 5)) + "hết\\n")}
    room.run("touch /tmp/.hong")
    try:
        seen = room.run(watch, user="hoc").splitlines()
    finally:
        room.run("rm -f /tmp/.hong")
    if room.read("web/gia.txt") != "món cũ,1\nhết\n":
        raise Miss("tao-gia hỏng giữa chừng thì gia.txt không còn là bản cũ.")
    if seen[-1] == "ma=0":
        raise Miss("tao-gia hỏng mà cap-nhat.sh thoát với mã 0.")
    left = set(room.run("ls -A ~hoc/web").split()) - {"gia.txt", "index.html"}
    if left:
        raise Miss(f"tao-gia hỏng thì trong ~/web còn tệp thừa: {sorted(left)[0]}")
    inode = room.run("stat -c %i ~hoc/web/gia.txt")
    seen = room.run(watch, user="hoc").splitlines()
    if room.run("stat -c %i ~hoc/web/gia.txt") == inode:
        raise Miss("gia.txt bị ghi đè tại chỗ: Bash làm rỗng nó trước rồi mới ghi, ai đọc đúng lúc đó sẽ thấy bản trống hoặc dở.")
    if not set(seen[:-1]) <= whole:
        raise Miss("Trong lúc cập nhật, có lúc gia.txt trống hoặc chưa đủ dòng.")
    if room.read("web/gia.txt") != "".join(f"món {i},{i * 1000 + n}\n" for i in range(1, 5)) + "hết\n" or seen[-1] != "ma=0":
        raise Miss(f"Khi mọi thứ bình thường, gia.txt không phải bản mới, hoặc script báo lỗi ({seen[-1]}).")
    left = set(room.run("ls -A ~hoc/web").split()) - {"gia.txt", "index.html"}
    if left:
        raise Miss(f"Xong rồi mà trong ~/web còn tệp thừa: {sorted(left)[0]}")
    mode = room.run("stat -c %a ~hoc/web/gia.txt").strip()
    if mode != "644":
        raise Miss(f"gia.txt đang có quyền {mode}.")


def setup_doc_cau_hinh(room, rng):
    n = rng.randint(100, 999)
    text = f"# cong = 1\nten = Quán Sách  số {n}\nmat_khau=a=b$c{n}\ncong = {n}\ncong_phu=2\nxzy=khong\nx.y=co\nbay=$(touch /tmp/.bi-chay)`touch /tmp/.bi-chay`\nduong_dan = C:\\temp\\new\ntrong =\nsao=*\n"
    room.put({"quan.conf": text})
    return {"_ca": {"ten": f"Quán Sách  số {n}", "mat_khau": f"a=b$c{n}", "cong": str(n), "x.y": "co", "bay": "$(touch /tmp/.bi-chay)`touch /tmp/.bi-chay`", "duong_dan": "C:\\temp\\new", "sao": "*"}}


def check_doc_cau_hinh(room, facts, shell):
    _need(room, "lay.sh")
    room.run("rm -f /tmp/.bi-chay")
    for key, value in facts["_ca"].items():
        _expect(room, "lay.sh", ["quan.conf", key], value)
        if room.exists("/tmp/.bi-chay"):
            raise Miss("Script đã chạy lệnh nằm trong tệp cấu hình.")
    for key in ("khong_co", "phu", "# cong", "con"):
        code, out, err = _call(room, "lay.sh", "quan.conf", key)
        if out.strip() or code != 1:
            raise Miss(f"{_say('lay.sh', ['quan.conf', key])}: không có khoá này, vậy mà in ra {out.strip()!r}, mã {code}.")


SETTINGS = "# cong=1\ncong=8080\ncong_phu=9\nten=Quán  Sách\n\n# đường dẫn\ngoc=/srv/web\n"


def setup_dat_cau_hinh(room, rng):
    room.put({"quan.conf": SETTINGS}, mode=0o640)
    return {"_n": rng.randint(1000, 9999)}


def check_dat_cau_hinh(room, facts, shell):
    _need(room, "dat.sh")
    n = str(facts["_n"])
    cases = [("cong", n, SETTINGS.replace("\ncong=8080", f"\ncong={n}")), ("goc", "/srv/a&b/c\\1", SETTINGS.replace("goc=/srv/web", "goc=/srv/a&b/c\\1")), ("ten", "a=b $HOME *", SETTINGS.replace("Quán  Sách", "a=b $HOME *")), ("moi", "x y", SETTINGS + "moi=x y\n"), ("phu", "1", SETTINGS + "phu=1\n")]
    for key, value, want in cases:
        room.put({"/tmp/thu.conf": SETTINGS}, mode=0o640)
        say = _say("dat.sh", ["/tmp/thu.conf", key, value])
        for turn in ("", ", chạy lần thứ hai"):
            code, out, err = _call(room, "dat.sh", "/tmp/thu.conf", key, value)
            if code:
                raise Miss(f"{say}{turn}: thoát với mã {code}. {err.strip()[:150]}")
            got = room.read("/tmp/thu.conf")
            if got != want:
                odd = next((line for line in [*got.splitlines(), "(thiếu dòng)"] if line not in want.splitlines()), "(thừa dòng hoặc sai thứ tự)")
                raise Miss(f"{say}{turn}: tệp chưa đúng, chỗ khác đầu tiên: {odd!r}")
        mode = room.run("stat -c '%a %U' /tmp/thu.conf").strip()
        if mode != "640 hoc":
            raise Miss(f"{say}: quyền của tệp từ 640 thành {mode.split()[0]}.")
