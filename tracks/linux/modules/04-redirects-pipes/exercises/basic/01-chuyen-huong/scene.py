from linuxkit import Miss, expect_text, tree

STATION = """#!/bin/bash
case $1 in
{cases}
  *) echo "tram-do: không có trạm '$1'" >&2; exit 1 ;;
esac
"""
STOCK = """#!/bin/bash
kieu=im
[ -t 1 ] && kieu=ket-qua
[ -t 2 ] && kieu=loi
echo $kieu >> /var/tmp/.lan-kiem
"""
SUM = """#!/bin/bash
if [ $# -gt 0 ]; then echo "tinh-tong: không nhận tham số, chỉ đọc từ stdin" >&2; exit 2; fi
if [ -t 0 ]; then echo "Gõ các số, mỗi số một dòng, Ctrl-D để kết thúc:" >&2; fi
t=0; n=0
while read -r x; do t=$((t + x)); n=$((n + 1)); done
echo "Tổng $n số: $t"
"""


def _program(room, name, text):
    room.put({f"/usr/local/bin/{name}": text}, owner="root", mode=0o755)


def _stock(room, rng):
    lines = []
    for number in range(1, rng.randint(9, 14)):
        if rng.random() < 0.35 or number == 2:
            lines.append((2, f"LỖI: kệ {number} không đọc được mã vạch"))
        else:
            lines.append((1, f"Kệ {number}: {rng.randint(1, 90)} cuốn"))
    script = STOCK + "".join(f"echo '{text}'{' >&2' if way == 2 else ''}\n" for way, text in lines)
    _program(room, "kiem-kho", script)
    room.run("install -m 666 /dev/null /var/tmp/.lan-kiem")
    return {
        "_ra": "".join(f"{text}\n" for way, text in lines if way == 1),
        "_loi": "".join(f"{text}\n" for way, text in lines if way == 2),
        "_ca": "".join(f"{text}\n" for _, text in lines),
    }


def setup_ghi_va_noi(room, rng):
    names = rng.sample(["bac", "nam", "dong", "tay", "giua"], 3)
    values = {name: f"Trạm {name}: {rng.randint(15, 39)} độ, ẩm {rng.randint(40, 95)}%" for name in names}
    _program(room, "tram-do", STATION.format(cases="\n".join(f"  {name}) echo '{text}' ;;" for name, text in values.items())))
    return {"a": names[0], "b": names[1], "c": names[2], "_dung": "".join(f"{values[name]}\n" for name in names)}


def check_ghi_va_noi(room, facts, shell):
    expect_text(room, "do.txt", facts["_dung"])


def setup_tach_loi(room, rng):
    return _stock(room, rng)


def check_tach_loi(room, facts, shell):
    if room.exists("ket-qua.txt") and "LỖI" in room.read("ket-qua.txt"):
        raise Miss("ket-qua.txt còn lẫn thông báo lỗi.")
    expect_text(room, "ket-qua.txt", facts["_ra"])
    expect_text(room, "loi.txt", facts["_loi"])


def setup_gop_ca_hai(room, rng):
    return _stock(room, rng)


def check_gop_ca_hai(room, facts, shell):
    if room.exists("tat-ca.txt") and room.read("tat-ca.txt") == facts["_ra"]:
        raise Miss("tat-ca.txt chỉ có kết quả, chưa có thông báo lỗi.")
    expect_text(room, "tat-ca.txt", facts["_ca"])


def setup_bo_loi(room, rng):
    names = [f"phan-{i}.txt" for i in range(1, 9)]
    texts = {name: f"{name}: {rng.randrange(10**6)}\n" for name in names}
    locked = rng.sample(names, 3)
    room.put({f"kho/{name}": texts[name] for name in names if name not in locked})
    room.put({f"kho/{name}": texts[name] for name in locked}, owner="root", mode=0o600)
    return {"_dung": "".join(texts[name] for name in names if name not in locked), "_truoc": sorted(tree(room, "."))}


def check_bo_loi(room, facts, shell):
    if room.exists("gop.txt") and "Permission" in room.read("gop.txt"):
        raise Miss("gop.txt lẫn thông báo lỗi.")
    expect_text(room, "gop.txt", facts["_dung"])
    extra = sorted(set(tree(room, ".")) - set(facts["_truoc"]) - {"gop.txt"})
    extra = [name for name in extra if not name.startswith(".")]
    if extra:
        raise Miss(f"gop.txt đã đúng, nhưng có thêm tệp {extra[0]}.")


def setup_dua_vao(room, rng):
    numbers = [rng.randint(1, 999) for _ in range(rng.randint(40, 90))]
    _program(room, "tinh-tong", SUM)
    room.put({"so.txt": "".join(f"{n}\n" for n in numbers)})
    return {"_dung": f"Tổng {len(numbers)} số: {sum(numbers)}\n"}


def check_dua_vao(room, facts, shell):
    expect_text(room, "tong.txt", facts["_dung"])


def setup_loi_vao_ong(room, rng):
    return _stock(room, rng)


def check_loi_vao_ong(room, facts, shell):
    if room.exists("loi.txt") and "Kệ" in room.read("loi.txt"):
        raise Miss("loi.txt lẫn cả kết quả.")
    expect_text(room, "loi.txt", facts["_loi"])
    if "im" not in room.read("/var/tmp/.lan-kiem").split():
        raise Miss("loi.txt đã đúng, nhưng lần nào kiem-kho cũng còn in ra màn hình.")
