import shlex

from linuxkit import Miss

PACK = """#!/bin/bash
printf '%s\\n' "$@" > ~/ket-qua.txt
echo "Đã đóng gói theo $# tham số, ghi ở ~/ket-qua.txt"
"""


def _order(rng):
    code = f"{rng.randrange(16**6):06x}"
    return {
        "--kho": f"kho-{rng.choice(['bac', 'nam', 'trung'])}-{rng.randint(10, 99)}",
        "--nguoi-nhan": f"Nhà sách {rng.choice(['Lá Xanh', 'Gió Mới', 'Sông Quê'])} {rng.randint(2, 20)}",
        "--dia-chi": f"{rng.randint(1, 300)} đường số {rng.randint(1, 40)}, khu {rng.choice('ABCDE')}",
        "--so-luong": str(rng.randint(10, 49)),
        "--giao": rng.choice(["thuong", "nhanh"]),
        "--ma-kiem": f"{code}-{rng.randrange(16**6):06x}",
        "--ghi-chu": f"hàng dễ vỡ, gọi trước {rng.randint(10, 60)} phút",
    }


def _words(order):
    return [word for pair in order.items() for word in pair]


def _line(words, command="dong-goi"):
    return " ".join([command, *(word if word.startswith("--") else shlex.quote(word) for word in words)])


def _install(room, last):
    room.put({"/usr/local/bin/dong-goi": PACK}, owner="root", mode=0o755)
    room.put({".bash_history": f"ls\ncd\nls -l\n{last}\n"}, mode=0o600)


def _ran_with(room, want):
    if not room.exists("ket-qua.txt"):
        raise Miss("dong-goi chưa được chạy lần nào.")
    got = room.read("ket-qua.txt").split("\n")[:-1]
    for number, (a, b) in enumerate(zip(got, want), 1):
        if a != b:
            raise Miss(f"Lần chạy vừa rồi, tham số thứ {number} là {a!r}, chưa đúng.")
    if len(got) != len(want):
        raise Miss(f"Lần chạy vừa rồi có {len(got)} tham số, {'thừa' if len(got) > len(want) else 'thiếu'} so với đề.")


def setup_sai_ten_lenh(room, rng):
    words, wrong = _words(_order(rng)), rng.choice(["dong-gio", "dogn-goi", "dong-goy"])
    _install(room, _line(words, wrong))
    return {"sai": wrong, "_dung": words, "_lenh": _line(words)}


def check_sai_ten_lenh(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_sai_o_giua(room, rng):
    order = _order(rng)
    _install(room, _line(_words(order)))
    new = str(rng.randint(50, 99))
    return {"cu": order["--so-luong"], "moi": new, "_dung": _words(order | {"--so-luong": new}), "_lenh": _line(_words(order | {"--so-luong": new}))}


def check_sai_o_giua(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_bo_duoi(room, rng):
    order = _order(rng)
    words = _words(order)
    _install(room, _line([*words, "--in-tem", "--bao-hiem", str(rng.randint(100, 900))]))
    return {"_dung": words[:-2], "_lenh": _line(words[:-2])}


def check_bo_duoi(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_chuyen_cho(room, rng):
    words, code = _words(_order(rng)), f"DON-{rng.randrange(16**8):08X}-{rng.randrange(16**8):08X}"
    _install(room, _line([*words, code]))
    return {"ma": code, "_dung": [code, *words], "_lenh": _line([code, *words])}


def check_chuyen_cho(room, facts, shell):
    _ran_with(room, facts["_dung"])


def setup_nhieu_loi(room, rng):
    order = _order(rng)
    _install(room, _line(_words(order)))
    fixed = {"--kho": f"kho-tay-{rng.randint(10, 99)}", "--so-luong": str(rng.randint(50, 99)), "--giao": "hoa-toc"}
    return {"kho": fixed["--kho"], "sl": fixed["--so-luong"], "giao": "hoa-toc", "_kho": order["--kho"], "_sl": order["--so-luong"], "_giao": order["--giao"], "_dung": _words(order | fixed), "_lenh": _line(_words(order | fixed))}


def check_nhieu_loi(room, facts, shell):
    _ran_with(room, facts["_dung"])
