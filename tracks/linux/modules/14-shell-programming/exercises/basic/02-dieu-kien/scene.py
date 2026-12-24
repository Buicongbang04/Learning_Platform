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


def setup_loai_tep(room, rng):
    n = rng.randint(1, 99)
    room.put({f"mau {n}/tep a.txt": "x\n"})
    room.run('cd "mau $1"; mkdir "thu muc"; ln -s "tep a.txt" lk-tep; ln -s "thu muc" lk-thu-muc; ln -s khong-co lk-hong', str(n), user="hoc")
    return {"_o": f"mau {n}"}


def check_loai_tep(room, facts, shell):
    _need(room, "loai.sh")
    for name, want in (("tep a.txt", "tệp"), ("thu muc", "thư mục"), ("lk-tep", "liên kết"), ("lk-thu-muc", "liên kết"), ("lk-hong", "liên kết")):
        _expect(room, "loai.sh", [f"{facts['_o']}/{name}"], want)
    _expect(room, "loai.sh", [f"{facts['_o']}/khong co"], "không có", 1)


def setup_xep_loai(room, rng):
    return {"_so": [100, 90, 89, 70, 69, 50, 49, 9, 0, rng.randint(1, 8), rng.randint(71, 88)]}


def check_xep_loai(room, facts, shell):
    _need(room, "xep-loai.sh")
    for score in facts["_so"]:
        _expect(room, "xep-loai.sh", [str(score)], "A" if score >= 90 else "B" if score >= 70 else "C" if score >= 50 else "D")
    for args in (["101"], ["-5"], ["abc"], ["7a"], ["8.5"], [""], []):
        _expect(room, "xep-loai.sh", args, None, 2)


def setup_lenh_con(room, rng):
    return {}


def check_lenh_con(room, facts, shell):
    _need(room, "den.sh")
    saved = room.read("den.txt") if room.exists("den.txt") else None
    room.run("rm -f ~hoc/den.txt")
    try:
        _expect(room, "den.sh", ["xem"], "tat")
        for where in ("/home/hoc", "/tmp"):
            for word, said in (("bat", "đã bật"), ("tat", "đã tắt"), ("bat", "đã bật")):
                _expect(room, "den.sh", [word], said, where=where)
                if not room.exists("den.txt") or room.read("den.txt").strip() != word:
                    raise Miss(f"Sau ./den.sh {word} (gọi từ {where}), ~/den.txt chưa ghi {word}.")
                _expect(room, "den.sh", ["xem"], word, where=where)
        for args in (["len"], [], ["BAT"]):
            _expect(room, "den.sh", args, None, 2)
        if room.read("den.txt").strip() != "bat":
            raise Miss("Gọi sai cách mà den.txt vẫn bị đổi.")
    finally:
        room.run("rm -f ~hoc/den.txt /tmp/den.txt")
        if saved is not None:
            room.put({"den.txt": saved})


def setup_co_chua(room, rng):
    n = rng.randint(2, 6)
    lines = ["giá 1.5 triệu"] * n + ["giá 1x5 triệu", "-v là tuỳ chọn", "hết"]
    rng.shuffle(lines)
    room.put({"ghi chu.txt": "\n".join(lines) + "\n"})
    return {"_n": n}


def check_co_chua(room, facts, shell):
    _need(room, "co-chua.sh")
    _expect(room, "co-chua.sh", ["1.5", "ghi chu.txt"], str(facts["_n"]))
    _expect(room, "co-chua.sh", ["-v", "ghi chu.txt"], "1")
    _expect(room, "co-chua.sh", ["triệu phú", "ghi chu.txt"], "0", 1)
    _expect(room, "co-chua.sh", ["1.5", "khong-co.txt"], None, 2)


def setup_ngay_that(room, rng):
    return {"_dung": [f"2026-{rng.randint(1, 12):02}-{rng.randint(1, 28):02}", "2026-08-09", "2028-02-29", "2026-12-31"], "_sai": ["2026-02-29", "2026-13-01", "2026-2-3", "2026-04-31", "23-12-2026", "hôm nay", "today", "2026-12-23 10:00", ""]}


def check_ngay_that(room, facts, shell):
    _need(room, "ngay.sh")
    for day in facts["_dung"]:
        _expect(room, "ngay.sh", [day], "hợp lệ")
    for day in facts["_sai"]:
        _expect(room, "ngay.sh", [day], "không hợp lệ", 1)
