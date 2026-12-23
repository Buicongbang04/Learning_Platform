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


SHIFT = """#!/bin/bash
# In lịch của một ca làm
if [ $# -ne 1 ]; then
    echo "Cách dùng: $0 sang|chieu" >&2
    exit 2
fi

case "$1" in
    sang)
        echo "Ca sáng: 6h-14h"
        ;;
    chieu)
        echo "Ca chiều: 14h-22h"
        ;;
    *)
        echo "Không có ca này: $1" >&2
        exit 2
        ;;
esac
"""


def setup_cu_phap(room, rng):
    breaks = [("exit 2\nfi\n", "exit 2\n"), ("14h-22h\"", "14h-22h"), ("esac\n", ""), ("if [ $# -ne 1 ]; then", "if [ $# -ne 1 ]"), ("    sang)\n", "    sang\n")]
    old, new = rng.choice(breaks)
    room.put({"ca-lam.sh": SHIFT.replace(old, new, 1)}, mode=0o755)
    return {"_goc": SHIFT}


def check_cu_phap(room, facts, shell):
    _need(room, "ca-lam.sh")
    for args, out, code in ((["sang"], "Ca sáng: 6h-14h", 0), (["chieu"], "Ca chiều: 14h-22h", 0), (["dem"], None, 2), ([], None, 2)):
        _expect(room, "ca-lam.sh", args, out, code)
    err = _call(room, "ca-lam.sh", "sang")[2]
    if err.strip():
        raise Miss(f"./ca-lam.sh sang in đúng, nhưng vẫn báo lỗi: {err.strip()[:150]}")


PAY = """#!/bin/bash
gio=$1
muc=$2
them=0
thuong=$gio
if [ "$gio" -gt 8 ]; then
    thuong=8
    them=$((gio - 8))
fi
tien_thuong=$((thuong * muc))
tien_them=$((them * muc * 3 / 2))
echo $((tien_thuong + tien_them))
"""


def setup_tinh_sai(room, rng):
    old, new = rng.choice([("tien_thuong + tien_them", "tien_thuong + tienthem"), ("them=$((gio - 8))", "tem=$((gio - 8))"), ("them * muc * 3 / 2", "them * muc * (3 / 2)"), ("them=$((gio - 8))", "them=$((goi - 8))"), ("    thuong=8\n", "    thuong=$gio\n")])
    room.put({"luong.sh": PAY.replace(old, new, 1)}, mode=0o755)
    return {"_sai": new.strip(), "_dung": old.strip(), "_ca": [(8, 20000), (10, 20000), (5, rng.randint(15, 40) * 1000), (rng.randint(11, 14), rng.randint(15, 40) * 1000), (0, 20000)], "_goc": PAY}


def check_tinh_sai(room, facts, shell):
    _need(room, "luong.sh")
    for hours, rate in facts["_ca"]:
        _expect(room, "luong.sh", [str(hours), str(rate)], str(min(hours, 8) * rate + max(hours - 8, 0) * rate * 3 // 2))


KEEP = """#!/bin/bash
dich=$1
shift
mkdir -p $dich
so=0
for f in $@; do
    cp $f $dich
    so=$((so + 1))
done
echo "đã chép $so tệp"
"""


def setup_dau_nhay(room, rng):
    room.put({"luu.sh": KEEP}, mode=0o755)
    return {"_ten": rng.sample(["bia sách.jpg", "a.txt", "*", "giá  mới.csv", "đơn 'cũ'.txt", "b.txt"], 3) + ["-r.txt"]}


def check_dau_nhay(room, facts, shell):
    _need(room, "luu.sh")
    if "shellcheck disable" in room.read("luu.sh"):
        raise Miss("luu.sh đang tắt cảnh báo của shellcheck thay vì sửa.")
    room.run("rm -rf /tmp/thu; mkdir /tmp/thu; chown hoc: /tmp/thu")
    names = facts["_ten"]
    room.put({f"/tmp/thu/{name}": f"nội dung {name}\n" for name in [*names, "khong-chep.txt"]})
    _expect(room, "luu.sh", ["cất vào đây", *names], f"đã chép {len(names)} tệp", where="/tmp/thu")
    got = room.run("cd '/tmp/thu/cất vào đây' 2> /dev/null && ls -A1 --quoting-style=literal || true").splitlines()
    if sorted(got) != sorted(names):
        raise Miss(f"Chép {names}, trong thư mục đích lại có {got}.")
    said = room.run("cd; shellcheck -f gcc luu.sh 2>&1 || true", user="hoc").splitlines()
    if said:
        raise Miss(f"Chạy đúng rồi, nhưng shellcheck còn báo {len(said)} chỗ: {said[0][:200]}")


CLEAN = """#!/bin/bash
cd "$1"
rm -f ./*.tmp
echo "đã dọn"
"""


def setup_dung_khi_hong(room, rng):
    room.put({"don-tam.sh": CLEAN}, mode=0o755)
    room.put({"nhap/a.tmp": "x\n", "nhap/giu.txt": "x\n", "quan-trong.tmp": "đừng xoá\n"})
    return {}


def check_dung_khi_hong(room, facts, shell):
    _need(room, "don-tam.sh")
    room.run("rm -rf /tmp/thu; mkdir -p '/tmp/thu/rác cũ'; cd /tmp/thu; touch cua-toi.tmp 'rác cũ/a.tmp' 'rác cũ/b c.tmp' 'rác cũ/giu.txt'; chown -R hoc: /tmp/thu")
    code, out, err = _call(room, "don-tam.sh", "khong-co", where="/tmp/thu")
    if not room.exists("/tmp/thu/cua-toi.tmp"):
        raise Miss("Đưa vào một thư mục không tồn tại, script vẫn xoá tệp .tmp ở nơi đang đứng.")
    if code == 0 or "đã dọn" in out:
        raise Miss(f"Thư mục không tồn tại mà script thoát với mã {code}, in ra {out.strip()!r}.")
    if not err.strip():
        raise Miss("Thư mục không tồn tại mà script không báo gì ra luồng lỗi.")
    code, out, err = _call(room, "don-tam.sh", where="/tmp/thu")
    if not room.exists("/tmp/thu/cua-toi.tmp"):
        raise Miss("Quên đưa tham số, script lại xoá tệp .tmp ở nơi đang đứng.")
    if code == 0 or "đã dọn" in out or not err.strip():
        raise Miss(f"Quên đưa tham số: script thoát với mã {code}, in ra {out.strip()!r}, luồng lỗi {err.strip()[:80]!r}.")
    _expect(room, "don-tam.sh", ["rác cũ"], "đã dọn", where="/tmp/thu")
    if room.run("ls -A '/tmp/thu/rác cũ'").split() != ["giu.txt"]:
        raise Miss("Với thư mục có thật, script không còn dọn đúng: phải xoá mọi .tmp và chỉ .tmp.")
    if not room.exists("/tmp/thu/cua-toi.tmp"):
        raise Miss("Dọn thư mục khác mà tệp .tmp ở nơi đang đứng cũng mất.")


STATEMENT = """#!/bin/bash
cd ~ || exit 1
xuat-don | gzip > sao-ke.gz
echo "xong"
"""


def setup_loi_trong_pipe(room, rng):
    room.put({"/usr/local/bin/xuat-don": '#!/bin/bash\nfor i in 1 2 3; do echo "đơn $i"; done\n[ -e /tmp/.hong ] && { echo "mất kết nối" >&2; exit 4; }\necho "hết"\n'}, owner="root", mode=0o755)
    room.put({"sao-ke.sh": STATEMENT}, mode=0o755)
    room.run("echo 'bản hôm qua' | gzip > sao-ke.gz", user="hoc")
    return {}


def check_loi_trong_pipe(room, facts, shell):
    _need(room, "sao-ke.sh")
    read = "zcat ~hoc/sao-ke.gz 2> /dev/null || true"
    before = room.run("ls -A ~hoc").splitlines()
    room.run("echo 'bản hôm qua' | gzip > ~hoc/sao-ke.gz; chown hoc: ~hoc/sao-ke.gz; touch /tmp/.hong")
    try:
        code, out, err = _call(room, "sao-ke.sh")
    finally:
        room.run("rm -f /tmp/.hong")
    if code == 0 or "xong" in out:
        raise Miss(f"xuat-don hỏng mà sao-ke.sh vẫn thoát với mã {code}, in ra {out.strip()!r}.")
    if room.run(read) != "bản hôm qua\n":
        raise Miss("xuat-don hỏng thì sao-ke.gz của hôm qua cũng mất theo.")
    _expect(room, "sao-ke.sh", [], "xong")
    if room.run(read) != "đơn 1\nđơn 2\nđơn 3\nhết\n":
        raise Miss("Khi mọi thứ bình thường, sao-ke.gz không có đủ dữ liệu của xuat-don.")
    extra = sorted(set(room.run("ls -A ~hoc").splitlines()) - set(before) - {"sao-ke.gz"})
    if extra:
        raise Miss(f"sao-ke.sh để lại tệp thừa trong thư mục nhà: {extra[0]}")
