import base64
import shlex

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


def setup_thu_vien(room, rng):
    return {"_so": [0, 7, 999, 1000, 1234567, 1000000, rng.randint(10**4, 10**5), rng.randint(10**9, 10**10)]}


def check_thu_vien(room, facts, shell):
    if not room.exists("tien.sh"):
        raise Miss("Chưa có tien.sh trong thư mục nhà.")
    script = 'cd; out=$(timeout 5 bash -c "source ./tien.sh" 2>&1 < /dev/null); [ -z "$out" ] || { echo "IN:$out"; exit; }; for n in "$@"; do out=$(timeout 3 bash -c "source ./tien.sh; tien \\"\\$1\\"" bash "$n" 2>&1 < /dev/null); ma=$?; echo "$ma $out" | tr "\\n" " "; echo; [ $ma = 124 ] && break; done; true'
    lines = room.run(script, *(str(n) for n in facts["_so"]), user="hoc").splitlines()
    if lines and lines[0].startswith("IN:"):
        raise Miss(f"Chỉ mới source tien.sh mà đã in ra: {lines[0][3:][:150]}")
    for number, line in zip(facts["_so"], lines + ["0 "] * len(facts["_so"])):
        code, _, got = line.rstrip().partition(" ")
        if code == "124":
            raise Miss(f"tien {number} chạy quá 3 giây chưa xong.")
        if code != "0":
            raise Miss(f"tien {number} in ra {got!r} nhưng trả về mã {code}: người gọi sẽ tưởng là lỗi.")
        if got != f"{number:,}".replace(",", "."):
            raise Miss(f"tien {number} in ra {got!r}.")
    script = """cd; timeout 5 bash -c '
        source ./tien.sh; n=giu; i=giu; so=giu; kq=giu; x=giu; ra=giu; s=giu; out=giu; phan=giu; duoi=giu; dau=giu
        truoc=; truoc=$(set | grep -vE "^(BASH|SHELLOPTS|LINENO|PIPESTATUS|_=|truoc=|RANDOM|SECONDS|EPOCH|SRANDOM)")
        tien 1234567 > /dev/null; tien 5 > /dev/null
        diff <(echo "$truoc") <(set | grep -vE "^(BASH|SHELLOPTS|LINENO|PIPESTATUS|_=|truoc=|RANDOM|SECONDS|EPOCH|SRANDOM)") | grep "^[<>]"' 2>&1 < /dev/null || true"""
    changed = room.run(script, user="hoc").splitlines()
    if changed:
        raise Miss(f"Gọi hàm tien xong, biến của người gọi đã đổi: {changed[-1][2:80]}")


def setup_gom_tep(room, rng):
    room.put({"/usr/local/bin/dong-goi": '#!/bin/bash\n{ echo "== $#"; printf "%s\\n" "$@"; } >> /tmp/.goi\n'}, owner="root", mode=0o755)
    names = rng.sample(["ban hang.log", "a.log", "loi  nang.log", "*.log", "x.log.1", "log", "anh.jpg", "cu/thu 2.log"], 8)
    return {"_ds": names}


def check_gom_tep(room, facts, shell):
    _need(room, "nen-log.sh")
    room.run("rm -rf /tmp/.goi /tmp/thu")
    room.put({f"/tmp/thu/{name}": "x\n" for name in [*facts["_ds"], "a.txt", "b c.jpg"]})
    code, out, err = _call(room, "nen-log.sh", *facts["_ds"], where="/tmp/thu")
    want = [name for name in facts["_ds"] if name.endswith(".log")]
    got = room.run("cat /tmp/.goi 2> /dev/null; rm -f /tmp/.goi").splitlines()
    say = _say("nen-log.sh", facts["_ds"])
    if not got:
        raise Miss(f"{say}: dong-goi không được gọi.")
    if sum(line.startswith("== ") for line in got) > 1:
        raise Miss(f"{say}: dong-goi bị gọi nhiều lần.")
    if got[1:] != want:
        raise Miss(f"{say}: dong-goi nhận {len(got) - 1} tham số {got[1:]}, đề cần {want}.")
    if code:
        raise Miss(f"{say} thoát với mã {code} dù đã đóng gói xong.")
    for args in (["a.txt", "b c.jpg"], []):
        _expect(room, "nen-log.sh", args, None, 1, where="/tmp/thu")
        if room.run("cat /tmp/.goi 2> /dev/null; rm -f /tmp/.goi"):
            raise Miss(f"{_say('nen-log.sh', args)}: không có tệp .log nào mà dong-goi vẫn được gọi.")


def setup_bang_gia(room, rng):
    codes = [f"{letter}{rng.randint(1, 99):02}" for letter in "ABCDEF"]
    price = {code: rng.randint(5, 200) * 1000 for code in codes[:5]}
    order = {code: rng.randint(1, 9) for code in codes[1:4]}
    room.put({"gia.csv": "".join(f"{code},{n}\n" for code, n in price.items()), "don.csv": "".join(f"{code},{n}\n" for code, n in order.items()), "don 2.csv": "".join(f"{code},{n}\n" for code, n in ({codes[5]: 3} | order).items())})
    return {"_tong": sum(price[code] * n for code, n in order.items()), "_la": codes[5]}


def check_bang_gia(room, facts, shell):
    _need(room, "tinh.sh")
    _expect(room, "tinh.sh", ["gia.csv", "don.csv"], f"tổng: {facts['_tong']}")
    _expect(room, "tinh.sh", ["gia.csv", "don 2.csv"], f"tổng: {facts['_tong']}", 1)
    err = _call(room, "tinh.sh", "gia.csv", "don 2.csv")[2]
    if f"không có giá: {facts['_la']}" not in err:
        raise Miss(f"Đơn có mã {facts['_la']} không nằm trong bảng giá, mà luồng lỗi chỉ có: {err.strip()[:100]!r}")


def setup_tuy_chon(room, rng):
    return {"_n": str(rng.randint(2, 30))}


def check_tuy_chon(room, facts, shell):
    _need(room, "sao.sh")
    n = facts["_n"]

    def said(count, more, folder):
        return f"số bản: {count}\nchi tiết: {'có' if more else 'không'}\nthư mục: {folder}"

    for args, want in ((["anh"], said(7, 0, "anh")), (["-v", "-n", n, "ảnh cũ"], said(n, 1, "ảnh cũ")), ([f"-n{n}", "-v", "anh"], said(n, 1, "anh")), (["-n", n, "-v", "anh"], said(n, 1, "anh")), ([f"-n{n}", "anh"], said(n, 0, "anh")), (["-vn", n, "anh"], said(n, 1, "anh")), (["-v", "/srv/a b"], said(7, 1, "/srv/a b"))):
        _expect(room, "sao.sh", args, want)
    for args in ([], ["-v"], ["-x", "anh"], ["anh", "khac"], ["-n"]):
        _expect(room, "sao.sh", args, None, 2)


EXPORT = """#!/bin/bash
tam=$(mktemp -d /tmp/xuat.XXXXXX)
echo "đang xuất"
xu-ly "$tam" || exit $?
rm -r "$tam"
echo "xong"
"""


def setup_don_dep(room, rng):
    room.put({"xuat.sh": EXPORT}, mode=0o755)
    room.put({"/usr/local/bin/xu-ly": '#!/bin/bash\necho du-lieu > "$1/phan-1" || exit 9\necho "$1" > /tmp/.xu-ly\nsleep "${CHO:-0}"\nexit "${MA:-0}"\n'}, owner="root", mode=0o755)
    return {"_ma": rng.randint(3, 9)}


def check_don_dep(room, facts, shell):
    _need(room, "xuat.sh")
    room.run("rm -rf /tmp/xuat.* /tmp/.xu-ly")

    def left():
        found = room.run('p=$(cat /tmp/.xu-ly 2> /dev/null); rm -f /tmp/.xu-ly; [ -n "$p" ] || echo khong-goi; [ -e "$p" ] && echo "$p"; ls -d /tmp/xuat.* 2> /dev/null; rm -rf /tmp/xuat.*; true').split()
        if found[:1] == ["khong-goi"]:
            raise Miss("xuat.sh không còn gọi xu-ly với một thư mục tạm có thật.")
        return found

    code, out, err = _call(room, "xuat.sh")
    if left():
        raise Miss("Chạy bình thường xong mà thư mục tạm vẫn còn.")
    if code or "xong" not in out:
        raise Miss(f"Chạy bình thường thì xuat.sh thoát với mã {code}, in ra {out.strip()!r}.")
    code, out, err = _call(room, "xuat.sh", env=[f"MA={facts['_ma']}"])
    if left():
        raise Miss("Khi xu-ly lỗi, thư mục tạm vẫn còn.")
    if code != facts["_ma"] or "xong" in out:
        raise Miss(f"xu-ly thoát với mã {facts['_ma']}, còn xuat.sh thoát với mã {code}{' và vẫn báo xong' if 'xong' in out else ''}.")
    for sign in ("TERM", "INT"):
        script = 'cd; CHO=2 setsid bash -c \'trap - INT; exec ./xuat.sh\' > /dev/null 2>&1 < /dev/null & p=$!; for i in $(seq 40); do [ -e /tmp/.xu-ly ] && break; sleep 0.1; done; sleep 0.2; kill -s "$1" -- "-$p" 2> /dev/null; for i in $(seq 40); do kill -0 "$p" 2> /dev/null || break; sleep 0.1; done; sleep 0.2'
        room.run('python3 -V > /dev/null 2>&1; perl -e \'$SIG{INT} = "DEFAULT"; exec "bash", "-c", @ARGV\' "$1" bash "$2"', script, sign, user="hoc")
        if left():
            raise Miss(f"Dừng xuat.sh giữa chừng bằng {'kill' if sign == 'TERM' else 'Ctrl-C'}, thư mục tạm vẫn còn.")
