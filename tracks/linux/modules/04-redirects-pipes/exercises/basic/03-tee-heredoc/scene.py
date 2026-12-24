from linuxkit import Miss, expect_text

COUNT = """#!/bin/bash
kieu=x; [ -f /dev/stdout ] && kieu=tep; echo $kieu >> /var/tmp/.lan-chay
printf '%s\\n' {items}
"""
CODE = """#!/bin/bash
[ $# -eq 0 ] || { echo "ma-hoa: chỉ đọc từ stdin" >&2; exit 2; }
read -r line
rev <<< "$line" | tr 'a-z' 'n-za-m'
"""


def _inventory(room, rng):
    items = [f"{word}:{rng.randint(1, 99)}" for word in rng.sample(["but", "vo", "thuoc", "tay", "giay", "keo", "ghim", "muc", "bang"], 7)]
    if items == sorted(items):
        items.reverse()
    room.put({"/usr/local/bin/kiem-ke": COUNT.format(items=" ".join(items))}, owner="root", mode=0o755)
    room.run("rm -f /var/tmp/.lan-chay; install -m 666 /dev/null /var/tmp/.lan-chay")
    return "".join(f"{item}\n" for item in items)


def _once(room):
    times = len(room.read("/var/tmp/.lan-chay").split())
    if times == 0:
        raise Miss("kiem-ke chưa được chạy.")
    if times > 1:
        raise Miss(f"kiem-ke đã chạy {times} lần, đề chỉ cho một lần. Gõ redo để làm lại.")


def _seen(room):
    if "tep" in room.read("/var/tmp/.lan-chay"):
        raise Miss("Kết quả của kiem-ke đi thẳng vào tệp, màn hình không có gì lúc nó chạy. Gõ redo để làm lại.")


def setup_vua_xem_vua_luu(room, rng):
    return {"_dung": _inventory(room, rng)}


def check_vua_xem_vua_luu(room, facts, shell):
    _once(room)
    expect_text(room, "kiem-ke.txt", facts["_dung"])
    _seen(room)


def setup_noi_them(room, rng):
    old = f"Ngày {rng.randint(1, 28)}: đủ hàng\nNgày {rng.randint(1, 28)}: thiếu 2 cây bút\n"
    room.put({"nhat-ky.txt": old})
    return {"_cu": old, "_dung": _inventory(room, rng)}


def check_noi_them(room, facts, shell):
    _once(room)
    text = room.read("nhat-ky.txt")
    if not text.startswith(facts["_cu"]):
        raise Miss("Các dòng cũ của nhat-ky.txt đã mất. Gõ redo để làm lại.")
    expect_text(room, "nhat-ky.txt", facts["_cu"] + facts["_dung"])
    _seen(room)


def setup_giua_duong(room, rng):
    return {"_dung": _inventory(room, rng)}


def check_giua_duong(room, facts, shell):
    _once(room)
    expect_text(room, "goc.txt", facts["_dung"])
    expect_text(room, "xep.txt", "".join(sorted(facts["_dung"].splitlines(True))))


def setup_nhieu_dong(room, rng):
    name, port = rng.choice(["quan-sach", "tiem-hoa", "xuong-gom"]), rng.randint(3000, 9000)
    text = f'ten = {name}\ncong = {port}\nghi_chu = "Giá $5 & miễn phí giao hàng"\n'
    return {"tep": f"{name}.conf", "ten": name, "cong": port, "_dung": text}


def check_nhieu_dong(room, facts, shell):
    text = room.read(facts["tep"])
    if text != facts["_dung"] and [line.strip() for line in text.splitlines()] == facts["_dung"].splitlines():
        raise Miss(f"{facts['tep']} đúng chữ nhưng có dấu cách thừa ở đầu hoặc cuối dòng.")
    expect_text(room, facts["tep"], facts["_dung"])


def setup_co_noi_suy(room, rng):
    name, money = rng.choice(["chị Lan Anh", "anh Quốc Bảo", "cô Thanh"]), f"{rng.randint(100, 900)}.000"
    room.put({"don.sh": f"KHACH='{name}'\nTIEN={money}\n"})
    return {"_dung": f"Kính gửi {name},\nQuý khách cần thanh toán {money} đồng.\n"}


def check_co_noi_suy(room, facts, shell):
    if room.exists("thu.txt") and "$" in room.read("thu.txt"):
        raise Miss("thu.txt còn nguyên tên biến, chưa có giá trị.")
    expect_text(room, "thu.txt", facts["_dung"])


def setup_mot_chuoi(room, rng):
    room.put({"/usr/local/bin/ma-hoa": CODE}, owner="root", mode=0o755)
    text = f"{rng.choice(['mai', 'toi', 'trua'])} gap o cho so {rng.randint(10, 99)}"
    return {"chuoi": text, "_dung": room.run('ma-hoa <<< "$1"', text)}


def check_mot_chuoi(room, facts, shell):
    expect_text(room, "ma.txt", facts["_dung"])
