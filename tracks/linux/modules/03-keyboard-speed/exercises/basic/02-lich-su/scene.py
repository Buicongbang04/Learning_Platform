import shlex

from linuxkit import Miss

PACK = """#!/bin/bash
printf '%s\\n' "$@" > ~/ket-qua.txt
echo "Đã đóng gói theo $# tham số, ghi ở ~/ket-qua.txt"
"""
GRANT = """#!/bin/bash
if [ "$(id -u)" != 0 ]; then echo "cap-phep: cần quyền quản trị (root)" >&2; exit 1; fi
printf '%s\\n' "$@" > /etc/cap-phep.txt
echo "Đã cấp phép"
"""
KEY = """#!/bin/bash
[ $# -eq 1 ] || { echo "dat-khoa: cần đúng một khoá" >&2; exit 2; }
echo "$1" > ~/.khoa-may && echo "Đã đặt khoá"
"""
PLACES = ["ben-xe", "cho-lon", "ga-nam", "san-bay", "cau-giay", "pho-hien"]


def _install(room, history):
    room.put({"/usr/local/bin/dong-goi": PACK, "/usr/local/bin/cap-phep": GRANT, "/usr/local/bin/dat-khoa": KEY}, owner="root", mode=0o755)
    room.put({".bash_history": "\n".join(history) + "\n"}, mode=0o600)


def _everyday(rng):
    return rng.choice(
        [
            f"cd ~/du-an/web-{rng.randint(1, 9)}",
            f"ls -l bao-cao-{rng.randint(1, 30)}.txt",
            f"cat ghi-chu-{rng.randint(1, 99)}.md",
            f"cp tai-ve/anh-{rng.randint(1, 99)}.png web/anh/",
            f"mkdir -p sao-luu/2025-{rng.randint(1, 12):02}",
            "git status",
            "ls -lA",
            "cd ..",
        ]
    )


def _pack(rng):
    return [
        "--don", f"DH-{rng.randint(1000, 9999)}", "--toi", rng.choice(PLACES), "--nang", f"{rng.randint(2, 40)}kg",
        "--nguoi-nhan", f"Nhà sách {rng.choice(['Lá Xanh', 'Gió Mới'])} {rng.randint(2, 90)}", "--ma-kiem", f"{rng.randrange(16**10):010x}",
    ]


def _line(command, words):
    return " ".join([command, *(word if word.startswith("--") else shlex.quote(word) for word in words)])


def _ran_with(room, want, path="ket-qua.txt", command="dong-goi"):
    if not room.exists(path):
        raise Miss(f"{command} chưa chạy thành công lần nào.")
    got = room.read(path).split("\n")[:-1]
    if got != want:
        wrong = next((a for a, b in zip(got, want) if a != b), None)
        raise Miss(f"Lần chạy vừa rồi không đúng như đề: có tham số {wrong!r}." if wrong else f"Lần chạy vừa rồi có {len(got)} tham số, chưa đủ.")


def _busy_history(rng, last=None):
    history = [_everyday(rng) for _ in range(200)]
    orders = {}
    for index in rng.sample(range(5, 190), 14):
        words = _pack(rng)
        history[index] = _line("dong-goi", words)
        orders[index] = words
    return history, orders


def setup_tim_lai(room, rng):
    history, orders = _busy_history(rng)
    index = sorted(orders)[rng.randint(2, 9)]
    _install(room, history)
    return {"don": orders[index][1], "_dung": orders[index], "_lenh": history[index]}


def check_tim_lai(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_theo_so(room, rng):
    history, orders = _busy_history(rng)
    index = rng.choice(sorted(orders))
    _install(room, history)
    return {"so": index + 1, "_dung": orders[index], "_lenh": history[index]}


def check_theo_so(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_quen_sudo(room, rng):
    words = _pack(rng)
    _install(room, [_everyday(rng), _line("cap-phep", words)])
    return {"_dung": words, "_lenh": _line("cap-phep", words)}


def check_quen_sudo(room, facts, shell):
    _ran_with(room, facts["_dung"], "/etc/cap-phep.txt", "cap-phep")


def setup_tham_so_cuoi(room, rng):
    path = "/".join(f"{rng.choice(['du-an', 'khach', 'ban-ve', 'hop-dong', 'anh'])}-{rng.randrange(16**5):05x}" for _ in range(5))
    _install(room, ["ls", f"mkdir -p ~/{path}"])
    room.run('mkdir -p -- "$1"', path, user="hoc")
    return {"_noi": f"/home/hoc/{path}"}


def check_tham_so_cuoi(room, facts, shell):
    if shell.cwd != facts["_noi"]:
        raise Miss(f"Bạn đang đứng ở {shell.cwd}.")


def setup_thay_chu(room, rng):
    words = _pack(rng)
    new = rng.choice([place for place in PLACES if place != words[3]])
    fixed = [*words[:3], new, *words[4:]]
    _install(room, [_everyday(rng), _line("dong-goi", words)])
    return {"cu": words[3], "moi": new, "_dung": fixed, "_lenh": _line("dong-goi", fixed)}


def check_thay_chu(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_khong_luu(room, rng):
    _install(room, [_everyday(rng) for _ in range(5)])
    return {"khoa": f"K{rng.randrange(16**8):08x}"}


def check_khong_luu(room, facts, shell):
    if not room.exists(".khoa-may") or room.read(".khoa-may").strip() != facts["khoa"]:
        raise Miss("dat-khoa chưa chạy với đúng khoá.")
    if facts["khoa"] in shell.history:
        raise Miss("Khoá vẫn còn trong lịch sử của shell này.")
    if room.exists(".bash_history") and facts["khoa"] in room.read(".bash_history"):
        raise Miss("Khoá vẫn còn trong tệp ~/.bash_history.")
