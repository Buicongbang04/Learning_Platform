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


def setup_moi_tep(room, rng):
    names = rng.sample(["anh.txt", "ban hang.txt", "cua so.txt", "don.txt", "em be.txt"], 4)
    counts = {name: rng.randint(0, 30) for name in names}
    room.put({f"so sach/{name}": "dòng\n" * n for name, n in counts.items()} | {"so sach/anh.jpg": "x\n", "so sach/cu/lan.txt": "x\n", "trong/a.csv": "x\n"})
    return {"_dem": counts}


def check_moi_tep(room, facts, shell):
    _need(room, "dem-dong.sh")
    want = "\n".join(f"{name}: {facts['_dem'][name]}" for name in sorted(facts["_dem"]))
    _expect(room, "dem-dong.sh", ["so sach"], want)
    _expect(room, "dem-dong.sh", ["/home/hoc/so sach"], want, where="/tmp")
    _expect(room, "dem-dong.sh", ["trong"], "")


def setup_tung_dong(room, rng):
    def table(end):
        names = rng.sample(["áo dài", "quần", "mũ len", "khăn  lụa", "tất", "giày"], 4)
        counts = rng.sample(range(1, 90), 4)
        return "\n".join(f"{name},{n}" for name, n in zip(names, counts)) + end, sum(counts), names[counts.index(max(counts))]
    cases = [table("\n"), table(""), table("")]
    while cases[2][0].splitlines()[-1].split(",")[0] != cases[2][2]:
        cases[2] = table("")
    room.put({"hang.csv": cases[0][0]})
    return {"_ca": cases}


def check_tung_dong(room, facts, shell):
    _need(room, "tong.sh")
    for text, total, best in facts["_ca"]:
        _expect(room, "tong.sh", [], f"tổng: {total}\nnhiều nhất: {best}", stdin=text)


FLAKY = """#!/bin/bash
echo "$@" >> /tmp/.goi
n=$(wc -l < /tmp/.goi)
echo "lần $n: $2"
[ "$n" -ge "$1" ] && exit 0
exit $((n + 10))
"""


def setup_thu_lai(room, rng):
    room.put({"/usr/local/bin/chap-chon": FLAKY}, owner="root", mode=0o755)
    return {"_a": rng.randint(2, 4)}


def check_thu_lai(room, facts, shell):
    _need(room, "thu-lai.sh")
    a = facts["_a"]
    for limit, good, runs, code in ((5, a, a, 0), (3, 1, 1, 0), (a, 9, a, a + 10), (1, 9, 1, 11)):
        room.run("rm -f /tmp/.goi")
        got, out, err = _call(room, "thu-lai.sh", str(limit), "chap-chon", str(good), "gọi  ngân hàng")
        calls = room.run("cat /tmp/.goi 2> /dev/null; rm -f /tmp/.goi").splitlines()
        say = f"./thu-lai.sh {limit} với một lệnh {'thành công ở lần thứ ' + str(good) if good < 9 else 'luôn lỗi'}"
        if len(calls) != runs:
            raise Miss(f"{say}: lệnh được chạy {len(calls)} lần, đề cần {runs} lần.")
        if calls[0] != f"{good} gọi  ngân hàng":
            raise Miss(f"{say}: lệnh nhận tham số {calls[0]!r}, khác thứ được đưa vào.")
        if f"lần {runs}: gọi  ngân hàng" not in out:
            raise Miss(f"{say}: những gì lệnh in ra không còn hiện.")
        if got != code:
            raise Miss(f"{say}: thoát với mã {got}, đề cần mã {code}.")


def setup_muoi_hai_thang(room, rng):
    return {"_nam": str(rng.randint(2027, 2060))}


def check_muoi_hai_thang(room, facts, shell):
    _need(room, "tao-nam.sh")
    year = facts["_nam"]
    room.run("rm -rf /tmp/thu; mkdir /tmp/thu; chown hoc: /tmp/thu")
    code, out, err = _call(room, "tao-nam.sh", year, where="/tmp/thu")
    if code:
        raise Miss(f"./tao-nam.sh {year} thoát với mã {code}. {err.strip()[:150]}")
    found = room.run("cd /tmp/thu; ls -A").split()
    if found != [f"{year}-{month:02}" for month in range(1, 13)]:
        raise Miss(f"./tao-nam.sh {year} tạo ra: {', '.join(found)[:200] or 'không có gì'}.")
    for name in found:
        if room.run('cat "/tmp/thu/$1/ghi-chu.txt" 2> /dev/null || true', name).strip() != f"Ghi chú {name}":
            raise Miss(f"{name}/ghi-chu.txt chưa có đúng dòng: Ghi chú {name}")
    room.run('echo "họp lúc 9 giờ" > "/tmp/thu/$1-03/ghi-chu.txt"; rm -r "/tmp/thu/$1-05"', year)
    code, out, err = _call(room, "tao-nam.sh", year, where="/tmp/thu")
    if code or err.strip():
        raise Miss(f"Chạy lại lần hai thì báo: {err.strip()[:150] or f'mã {code}'}")
    if room.run('cat "/tmp/thu/$1-03/ghi-chu.txt"', year) != "họp lúc 9 giờ\n":
        raise Miss("Chạy lại lần hai thì ghi-chu.txt mà người dùng đã sửa bị ghi đè.")
    if room.run('cat "/tmp/thu/$1-05/ghi-chu.txt" 2> /dev/null || true', year).strip() != f"Ghi chú {year}-05":
        raise Miss("Chạy lại lần hai thì thư mục bị xoá trước đó không được tạo lại.")
    room.run("rm -rf /tmp/thu")


def setup_cho_tep(room, rng):
    return {}


def check_cho_tep(room, facts, shell):
    _need(room, "cho.sh")

    def timed(args, script="true"):
        room.run(script, user="hoc")
        began = time.monotonic()
        code, out, err = _call(room, "cho.sh", *args)
        return code, err, time.monotonic() - began

    room.run("rm -f '/tmp/da co' '/tmp/sap co'")
    code, err, took = timed(["/tmp/da co", "5"], 'touch "/tmp/da co"')
    if code or took > 1.5:
        raise Miss(f"Tệp đã có sẵn mà ./cho.sh mất {took:.1f} giây, thoát với mã {code}.")
    code, err, took = timed(["/tmp/sap co", "6"], '(sleep 2; touch "/tmp/sap co") > /dev/null 2>&1 &')
    if code or took > 4.5:
        raise Miss(f"Tệp xuất hiện sau 2 giây, ./cho.sh mất {took:.1f} giây và thoát với mã {code}.")
    code, err, took = timed(["/tmp/khong co", "2"])
    if code != 1 or not err.strip():
        raise Miss(f"Hết giờ mà tệp chưa có: ./cho.sh thoát với mã {code}, luồng lỗi {err.strip()[:80]!r}.")
    if not 1 <= took < 4.5:
        raise Miss(f"Đặt giới hạn 2 giây mà ./cho.sh chờ {took:.1f} giây.")
    room.run("rm -f '/tmp/da co' '/tmp/sap co'")
