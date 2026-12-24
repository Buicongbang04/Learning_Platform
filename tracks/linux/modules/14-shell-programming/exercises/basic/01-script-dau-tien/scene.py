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


def setup_chao(room, rng):
    return {"_ten": rng.sample(["Lan", "Trần Văn An", "Bé  Na", "O'Brien", "*"], 3)}


def check_chao(room, facts, shell):
    _need(room, "chao.sh")
    for name in facts["_ten"]:
        _expect(room, "chao.sh", [name], f"Chào {name}!")
    _expect(room, "chao.sh", [], None, 2)


def setup_dien_tich(room, rng):
    return {"_so": [(rng.randint(2, 99), rng.randint(2, 99)) for _ in range(3)] + [(0, 7)]}


def check_dien_tich(room, facts, shell):
    _need(room, "dien-tich.sh")
    for a, b in facts["_so"]:
        _expect(room, "dien-tich.sh", [str(a), str(b)], f"Diện tích: {a * b}")
    for args in ([], ["4"], ["4", "5", "6"]):
        _expect(room, "dien-tich.sh", args, None, 2)


def setup_mac_dinh(room, rng):
    return {"_a": str(rng.randint(3000, 3999)), "_b": str(rng.randint(9000, 9999))}


def check_mac_dinh(room, facts, shell):
    _need(room, "cong.sh")
    a, b = facts["_a"], facts["_b"]
    _expect(room, "cong.sh", [], "8080")
    _expect(room, "cong.sh", [], b, env=[f"CONG={b}"])
    _expect(room, "cong.sh", [a], a, env=[f"CONG={b}"])
    _expect(room, "cong.sh", [a], a)
    _expect(room, "cong.sh", [], "8080", env=["CONG="])
    _expect(room, "cong.sh", [""], b, env=[f"CONG={b}"])


def setup_tach_ten(room, rng):
    n = rng.randint(1, 99)
    return {"_ca": [(f"/srv/v1.{n}/don hang {n}.csv", f"/srv/v1.{n}", f"don hang {n}.csv", "csv"), (f"anh-{n}.jpg", ".", f"anh-{n}.jpg", "jpg"), (f"a/b/luu {n}.tar.gz", "a/b", f"luu {n}.tar.gz", "gz")]}


def check_tach_ten(room, facts, shell):
    _need(room, "tach.sh")
    for path, folder, name, end in facts["_ca"]:
        _expect(room, "tach.sh", [path], f"{folder}\n{name}\n{end}")


def setup_moi_tham_so(room, rng):
    pool = ["áo dài", "quần", "*", "a  b", "", "-n", "$HOME", "khăn"]
    return {"_ca": [rng.sample(pool, 4), rng.sample(pool, 6), []]}


def check_moi_tham_so(room, facts, shell):
    _need(room, "liet-ke.sh")
    for args in facts["_ca"]:
        _expect(room, "liet-ke.sh", args, "\n".join([str(len(args)), *(f"{i}: {arg}" for i, arg in enumerate(args, 1))]))
