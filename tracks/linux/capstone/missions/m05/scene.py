import base64
import re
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


SHOP = {"index.html": "<h1>Quán</h1>\n", "anh/bìa 1.jpg": "ảnh\n", "anh/cu/.an": "x\n", "don hang/2027.csv": "a,1\n"}


def setup_sao_luu(room, rng):
    name = rng.choice(["web", "web ban hang", "kho.v2"])
    room.put({f"/srv/{name}/{path}": text + str(rng.randrange(10**6)) for path, text in SHOP.items()})
    room.run('chmod 600 "/srv/$1/index.html"', name)
    return {"_ten": name}


def check_sao_luu(room, facts, shell):
    _need(room, "sao-luu.sh")
    name = facts["_ten"]
    room.run("rm -rf /tmp/kho* /tmp/ra; mkdir -m 777 /tmp/ra")
    for source in (f"/srv/{name}", f"/srv/{name}/"):
        old = {"ghi chú.txt": "x\n", f"{name}-20200101-000000.tar.gz": "bản cũ\n"}
        room.run("rm -rf '/tmp/kho sao'")
        room.put({f"/tmp/kho sao/{key}": text for key, text in old.items()} if source.endswith("/") else {})
        room.run("chown -R hoc: '/tmp/kho sao' 2> /dev/null || true")
        kept = set(old) if source.endswith("/") else set()
        goal = "/tmp/kho sao" if source.endswith("/") else "kho sao"
        today = room.run("date +%Y%m%d").strip()
        code, out, err = _call(room, "sao-luu.sh", source, goal, where="/tmp")
        say = _say("sao-luu.sh", [source, goal]) + " (gọi từ /tmp)"
        if code:
            raise Miss(f"{say} thoát với mã {code}. {err.strip()[:200]}")
        made = room.run("ls -A '/tmp/kho sao' 2> /dev/null || true").splitlines()
        if lost := kept - set(made):
            raise Miss(f"{say} xoá mất {sorted(lost)[0]} có sẵn trong đích.")
        made = [row for row in made if row not in kept]
        if len(made) != 1 or not re.fullmatch(re.escape(name) + r"-\d{8}-\d{6}\.tar\.gz", made[0]) or today not in made[0]:
            raise Miss(f"{say} để lại trong đích: {made or 'không có gì'}.")
        if out not in (f"/tmp/kho sao/{made[0]}\n", f"{goal}/{made[0]}\n"):
            raise Miss(f"{say} in ra {out[:150]!r}.")
        room.run('rm -rf /tmp/ra/*; tar -xzf "$1" -C /tmp/ra 2>&1 || true', f"/tmp/kho sao/{made[0]}")
        if room.run('diff -r "/srv/$1" "/tmp/ra/$1" 2>&1 || true', name):
            raise Miss(f"Giải nén bản sao ra thì không được thư mục {name} giống bản gốc.")
        if room.run('stat -c %a "/tmp/ra/$1/index.html"', name).strip() != "600":
            raise Miss("Giải nén bản sao ra thì quyền của tệp đã khác bản gốc.")
    room.put({"/tmp/tep-thuong": "x\n"})
    for source in ("/srv/khong-co", "/tmp/tep-thuong"):
        room.run("rm -rf /tmp/kho2; mkdir -m 777 /tmp/kho2")
        code, out, err = _call(room, "sao-luu.sh", source, "/tmp/kho2")
        if code == 0 or not err.strip():
            raise Miss(f"{source} không phải thư mục, vậy mà sao-luu.sh thoát với mã {code}, luồng lỗi {err.strip()[:80]!r}.")
        if left := room.run("ls -A /tmp/kho2").split():
            raise Miss(f"Sao lưu hỏng mà trong đích vẫn có {left[0]}.")
    room.run('rm -rf /tmp/kho3; mkdir -m 777 /tmp/kho3; mkdir -p /srv/hong; echo x > /srv/hong/a; chmod 000 /srv/hong/a; chown root: /srv/hong/a; echo x > /tmp/kho3/cu.tar.gz; chown hoc: /tmp/kho3/cu.tar.gz')
    code, out, err = _call(room, "sao-luu.sh", "/srv/hong", "/tmp/kho3")
    left = room.run("ls -A /tmp/kho3; rm -rf /srv/hong").split()
    if "cu.tar.gz" not in left:
        raise Miss("Lần sao lưu hỏng xoá luôn bản cũ đang có trong đích.")
    left.remove("cu.tar.gz")
    if code == 0 or left:
        raise Miss(f"Trong nguồn có tệp không đọc được: sao-luu.sh thoát với mã {code}, trong đích có thêm {left or 'không có gì'}. Bản thiếu tệp không phải là bản sao lưu.")
    if not err.strip():
        raise Miss("Trong nguồn có tệp không đọc được mà sao-luu.sh không báo gì ra luồng lỗi.")


def _stamps(rng, count):
    days = rng.sample([f"2027{month:02}{day:02}" for month in range(1, 7) for day in range(1, 29)], count - 1)
    return [f"{day}-{rng.randint(0, 23):02}{rng.randint(0, 59):02}{rng.randint(0, 59):02}" for day in days] + [f"{days[0]}-235959"]


def setup_don_ban_cu(room, rng):
    name = rng.choice(["web", "kho.v2", "anh bia"])
    mine = [f"{name}-{stamp}.tar.gz" for stamp in _stamps(rng, 9)]
    other = [f"{name}-cu-{stamp}.tar.gz" for stamp in _stamps(rng, 4)] + [f"x{name}-{stamp}.tar.gz" for stamp in _stamps(rng, 3)] + [f"{name}-20270101.tar.gz", f"{name}-20270101-010101.tar.gz.tam", f"{name}-moi.tar.gz", name.replace(".", "x").replace(" ", "_") + "2-20260101-010101.tar.gz"]
    if name == "kho.v2":
        other += ["khoxv2-20260101-010101.tar.gz"]
    room.run("mkdir -p '/srv/sao luu'; chown hoc: '/srv/sao luu'")
    _fill(room, [*mine, *other])
    return {"_ten": name, "_cua": mine, "_khac": other}


def _fill(room, names):
    room.run("find '/srv/sao luu' -mindepth 1 -delete")
    room.put({f"/srv/sao luu/{name}": "x\n" for name in names})
    room.run("cd '/srv/sao luu'; for f in *; do touch -d \"@$((1800000000 + RANDOM * 100))\" \"$f\"; done")


def check_don_ban_cu(room, facts, shell):
    _need(room, "don.sh")
    name, mine, other = facts["_ten"], sorted(facts["_cua"]), facts["_khac"]
    for keep in (3, 1, 20):
        _fill(room, [*mine, *other])
        say = _say("don.sh", ["/srv/sao luu", name, str(keep)])
        code, out, err = _call(room, "don.sh", "/srv/sao luu", name, str(keep))
        left = set(room.run("ls -A1 --quoting-style=literal '/srv/sao luu'").splitlines())
        if lost := sorted(set(other) - left):
            raise Miss(f"{say} xoá cả {lost[0]}.")
        want = set(mine[-keep:])
        if left - set(other) != want:
            wrong = sorted((left - set(other)) ^ want)[0]
            raise Miss(f"{say}: còn {len(left - set(other))} bản của {name}. {wrong} {'lẽ ra phải còn' if wrong in want else 'lẽ ra phải bị xoá'}.")
        if sorted(out.split("\n")) != sorted([*mine[:-keep], ""]) and sorted(out.splitlines()) != sorted(mine[:-keep]):
            raise Miss(f"{say}: danh sách in ra không khớp với những tệp đã xoá: {out[:150]!r}")
        if code:
            raise Miss(f"{say} thoát với mã {code}. {err.strip()[:150]}")
    _fill(room, [*mine, *other])
    for bad in ("0", "abc", "2abc", "-1", ""):
        code, out, err = _call(room, "don.sh", "/srv/sao luu", name, bad)
        if len(room.run("ls -A1 '/srv/sao luu'").splitlines()) != len(mine) + len(other):
            raise Miss(f"SỐ là {bad!r} mà don.sh vẫn xoá tệp.")
        if code != 2 or not err.strip():
            raise Miss(f"SỐ là {bad!r}: don.sh thoát với mã {code}, luồng lỗi {err.strip()[:80]!r}.")


def setup_kiem_ban(room, rng):
    script = """
    rm -rf "$1"; mkdir -p "$1"; t=$(mktemp -d); mkdir -p "$t/web/a" "$t/trong"; head -c 60000 /dev/urandom > "$t/web/a/x"; echo a > "$t/web/b"
    tar -czf "$1/tot 1.tar.gz" -C "$t" web; tar -czf "$1/a-tot.tar.gz" -C "$t" web/b
    head -c 30000 "$1/tot 1.tar.gz" > "$1/cut.tar.gz"; tar -czf "$1/chi-co-thu-muc.tar.gz" -C "$t" trong; echo "khong phai" > "$1/gia.tar.gz"; : > "$1/rong.tar.gz"
    cp "$1/tot 1.tar.gz" "$1/z-doi-byte.tar.gz"; printf '\\377\\000\\377' | dd of="$1/z-doi-byte.tar.gz" bs=1 seek=40000 conv=notrunc status=none
    echo x > "$1/ghi-chu.txt"; mkdir "$1/con"; cp "$1/cut.tar.gz" "$1/con/"; rm -rf "$t"; chown -R hoc: "$1"
    """
    room.run(script, "/srv/ban sao")
    return {}


def check_kiem_ban(room, facts, shell):
    _need(room, "kiem.sh")
    want = {"a-tot": "tốt", "chi-co-thu-muc": "hỏng", "cut": "hỏng", "gia": "hỏng", "rong": "hỏng", "tot 1": "tốt", "z-doi-byte": "hỏng"}
    before = room.run("cd '/srv/ban sao'; find . -type f -exec md5sum {} + | sort")
    code, out, err = _call(room, "kiem.sh", "/srv/ban sao")
    if room.run("cd '/srv/ban sao'; find . -type f -exec md5sum {} + | sort") != before:
        raise Miss("Chạy kiem.sh xong thì trong thư mục có thứ bị thêm hoặc bị đổi.")
    lines = out.splitlines()
    names = [line.partition(" ")[2] for line in lines]
    if names != [f"{name}.tar.gz" for name in want]:
        raise Miss(f"kiem.sh in ra các tệp: {', '.join(names)[:200] or 'không có dòng nào'}.")
    for line, (name, state) in zip(lines, want.items()):
        if line != f"{state} {name}.tar.gz":
            raise Miss(f"kiem.sh nói {line!r}.")
    if code != 1:
        raise Miss(f"Có bản hỏng mà kiem.sh thoát với mã {code}.")
    room.run("rm -rf /tmp/tot /tmp/trong; mkdir -m 777 /tmp/tot /tmp/trong; cp '/srv/ban sao/tot 1.tar.gz' /tmp/tot; chmod 644 /tmp/tot/*")
    _expect(room, "kiem.sh", ["/tmp/tot"], "tốt tot 1.tar.gz", 0)
    code, out, err = _call(room, "kiem.sh", "/tmp/trong")
    if code != 1 or out.strip():
        raise Miss(f"Thư mục không có bản nào: kiem.sh thoát với mã {code}, in ra {out.strip()[:80]!r}.")


def setup_kham(room, rng):
    room.put({"/usr/local/bin/ban-sach": "#!/usr/bin/perl\nsleep 1000 while 1;\n", "/usr/local/bin/ban-sach-phu": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    room.put({"/etc/kham.conf": f"# máy bán sách\ndia=/:{rng.randint(95, 99)}\ntien-trinh=ban-sach\ntien-trinh=thu-ngan\n\ntep=/srv/ban sao/moi.tar.gz:60\n"}, owner="root")
    room.run("setsid ban-sach > /dev/null 2>&1 < /dev/null & mkdir -p '/srv/ban sao'; touch '/srv/ban sao/moi.tar.gz'")
    return {"_phut": rng.randint(20, 90)}


def check_kham(room, facts, shell):
    _need(room, "kham.sh")
    saved = room.read("/etc/kham.conf")
    minutes = facts["_phut"]
    used = int(room.run("df --output=pcent / | tail -1").strip().rstrip("%"))
    room.run("pkill -x ban-sach; pkill -x ban-sach-phu; setsid ban-sach-phu > /dev/null 2>&1 < /dev/null & rm -f /tmp/.bi-chay; mkdir -p '/srv/ban sao'; touch -d \"-$((" + str(minutes) + " + 3)) min\" '/srv/ban sao/cu.gz'; touch -d \"-$((" + str(minutes) + " - 3)) min\" '/srv/ban sao/vua.gz'; sleep 0.3")
    every = [("dia=/:100", 1), ("dia=/dev/shm:0", 1), (f"dia=/:{max(used - 1, 0)}", used <= max(used - 1, 0)), (f"dia=/:{used}", 1), ("tien-trinh=ban-sach", 0), ("tien-trinh=ban-sach-phu", 1), (f"tep=/srv/ban sao/cu.gz:{minutes}", 0), (f"tep=/srv/ban sao/vua.gz:{minutes}", 1), ("tep=/srv/khong co:9", 0), ("tien-trinh=$(touch /tmp/.bi-chay)", 0)]
    good = [row for row in every if row[1]]
    try:
        for rows in (every, good, every[3:4]):
            room.put({"/etc/kham.conf": "# dòng chú thích\n\n" + "\n".join(line for line, _ in rows) + ("\n" if rows is every else "")}, owner="root")
            code, out, err = _call(room, "kham.sh")
            if room.exists("/tmp/.bi-chay"):
                raise Miss("kham.sh đã chạy lệnh nằm trong tệp cấu hình.")
            want = [f"{'TỐT' if ok else 'LỖI'} {line}" for line, ok in rows]
            got = out.splitlines()
            for number, line in enumerate(want):
                if number >= len(got) or got[number] != line:
                    raise Miss(f"Với cấu hình của bộ chấm, dòng {number + 1} phải nói về {line[4:]!r}, kham.sh in {got[number] if number < len(got) else 'thiếu dòng này'!r}.")
            if len(got) != len(want):
                raise Miss(f"kham.sh in {len(got)} dòng cho {len(want)} điều kiện.")
            if code != (not all(ok for _, ok in rows)):
                raise Miss(f"Có {sum(not ok for _, ok in rows)} dòng LỖI, kham.sh thoát với mã {code}.")
    finally:
        room.put({"/etc/kham.conf": saved}, owner="root")
        room.run("pkill -x ban-sach-phu; setsid ban-sach > /dev/null 2>&1 < /dev/null & true")


NIGHT = """#!/bin/bash
echo "bắt đầu $(date +%T)" > /tmp/dem.tam
chup-du-lieu --tat-ca
sao-luu-dem /srv "/kho dem"
gui-ban-sao "/kho dem"
rm /tmp/dem.tam
"""
STEP = """#!/bin/bash
echo "$(basename "$0") $#:$*" >> /tmp/.nhat-ky
[ -e /tmp/dem.tam ] || echo "mất tệp tạm" >> /tmp/.nhat-ky
sleep "$(cat "/tmp/.cho-$(basename "$0")" 2> /dev/null || echo 0)"
exit "$(cat "/tmp/.ma-$(basename "$0")" 2> /dev/null || echo 0)"
"""
CALLS = ["chup-du-lieu 1:--tat-ca", "sao-luu-dem 2:/srv /kho dem", "gui-ban-sao 1:/kho dem"]


def setup_dem_khuya(room, rng):
    room.put({"dem.sh": NIGHT}, mode=0o755)
    room.put({f"/usr/local/bin/{call.split()[0]}": STEP for call in CALLS}, owner="root", mode=0o755)
    return {"_ma": rng.randint(3, 60), "_hong": rng.choice([0, 1, 2])}


def check_dem_khuya(room, facts, shell):
    _need(room, "dem.sh")
    room.run("chmod 666 /tmp/dem.tam 2> /dev/null; rm -f /tmp/.nhat-ky /tmp/.ma-* /tmp/.cho-* /tmp/dem.tam")

    def log():
        text = room.run("cat /tmp/.nhat-ky 2> /dev/null; rm -f /tmp/.nhat-ky").splitlines()
        if "mất tệp tạm" in text:
            raise Miss("Trong lúc ba lệnh chạy, không có /tmp/dem.tam.")
        return text

    def clean(when):
        if room.exists("/tmp/dem.tam"):
            raise Miss(f"{when}, /tmp/dem.tam vẫn còn.")

    code, out, err = _call(room, "dem.sh")
    if (calls := log()) != CALLS or code:
        raise Miss(f"Đêm bình thường: dem.sh thoát với mã {code}, gọi {len(calls)} lệnh: {'; '.join(calls)[:200]}")
    clean("Đêm bình thường xong")
    broken = facts["_hong"]
    room.put({f"/tmp/.ma-{CALLS[broken].split()[0]}": f"{facts['_ma']}\n"})
    code, out, err = _call(room, "dem.sh")
    calls = log()
    room.run("rm -f /tmp/.ma-*")
    if calls != CALLS[: broken + 1]:
        raise Miss(f"{CALLS[broken].split()[0]} hỏng, vậy mà dem.sh gọi {len(calls)} lệnh: {'; '.join(calls)[:200]}")
    if code != facts["_ma"]:
        raise Miss(f"{CALLS[broken].split()[0]} thoát với mã {facts['_ma']}, còn dem.sh thoát với mã {code}.")
    clean("Sau khi một lệnh hỏng")
    room.put({"/tmp/.cho-chup-du-lieu": "2\n"})
    room.run('cd; setsid ./dem.sh > /dev/null 2>&1 < /dev/null & p=$!; for i in $(seq 40); do grep -q chup /tmp/.nhat-ky 2> /dev/null && break; sleep 0.1; done; kill -TERM -- "-$p"; for i in $(seq 40); do kill -0 "$p" 2> /dev/null || break; sleep 0.1; done; true', user="hoc")
    room.run("rm -f /tmp/.cho-* /tmp/.nhat-ky")
    clean("Dừng dem.sh giữa chừng bằng kill")
    room.put({"/tmp/.cho-sao-luu-dem": "3\n"})
    group = room.run("cd; setsid ./dem.sh > /dev/null 2>&1 < /dev/null & echo $!; for i in $(seq 40); do grep -q sao-luu /tmp/.nhat-ky 2> /dev/null && break; sleep 0.1; done", user="hoc").strip()
    began = time.monotonic()
    code, out, err = _call(room, "dem.sh", where="/tmp")
    took = time.monotonic() - began
    calls = room.run("cat /tmp/.nhat-ky").splitlines()
    kept = room.exists("/tmp/dem.tam")
    room.run('kill -9 -- "-$1" 2> /dev/null; sleep 0.3; rm -f /tmp/.cho-* /tmp/.nhat-ky; true', group)
    if took > 1.5 or code != 75 or len(calls) != 2:
        raise Miss(f"Trong lúc một bản đang chạy, bản thứ hai chạy {took:.1f} giây, thoát với mã {code}" + (", và có gọi lệnh." if len(calls) != 2 else "."))
    if not kept:
        raise Miss("Bản thứ hai không được chạy, vậy mà nó xoá /tmp/dem.tam của bản đang chạy.")
    code, out, err = _call(room, "dem.sh")
    if log() != CALLS or code:
        raise Miss(f"Bản trước bị kill -9, giờ chạy lại thì dem.sh thoát với mã {code} và không gọi đủ ba lệnh.")
