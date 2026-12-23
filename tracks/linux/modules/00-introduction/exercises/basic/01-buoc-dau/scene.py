from linuxkit import Miss, expect_text

NAMES = ["An", "Binh", "Chi", "Dung", "Giang", "Hoa", "Khanh", "Lan"]
COLORS = ["xanh", "do", "vang", "tim"]
CARD = """#!/bin/bash
if [ "$1" = --help ] || [ $# -eq 0 ]; then
  echo "Cách dùng: lam-the [TUỲ CHỌN] TÊN"
  echo "Làm một thẻ tên, lưu vào the.txt ở thư mục nhà."
  echo
  echo "  --mau MÀU   màu của thẻ: xanh, do, vang, tim (mặc định: trang)"
  echo "  --help      in hướng dẫn này"
  exit 0
fi
color=trang
if [ "$1" = --mau ]; then color=$2; shift 2; fi
case $1 in -*) echo "lam-the: tuỳ chọn lạ '$1'" >&2; exit 2 ;; esac
[ $# -eq 1 ] || { echo "lam-the: cần đúng một tên" >&2; exit 2; }
echo "Thẻ màu $color của $1" > ~/the.txt
echo "Đã làm thẻ màu $color cho $1, lưu ở ~/the.txt"
"""


def _box(room, rng):
    kinds = ["but", "thuoc", "tay", "giay", "keo", "ghim", "so", "muc", "bang", "kep", "phan", "la-ban"]
    names = sorted(rng.sample(kinds, rng.randint(5, 11)))
    room.put({f"hop/{name}": "" for name in names})
    return names


def setup_doc_va_ghi(room, rng):
    code = rng.randint(1000, 9999)
    room.put({"thu.txt": f"Chào bạn,\n\nMã vào cửa hôm nay là {code}.\nĐừng đưa cho ai nhé.\n"})
    return {"_ma": code}


def check_doc_va_ghi(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_ma']}\n")


def setup_dem_tep(room, rng):
    return {"_so": len(_box(room, rng))}


def check_dem_tep(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_so']}\n")


def setup_di_toi(room, rng):
    places = rng.sample(["bep", "phong-khach", "san-vuon", "gac-xep"], 4)
    room.put({f"{place}/ghi-chu.txt": f"{place}\n" for place in places})
    return {"cho": places[0]}


def check_di_toi(room, facts, shell):
    if shell.cwd != f"/home/hoc/{facts['cho']}":
        raise Miss(f"Bạn đang đứng ở {shell.cwd}.")


def setup_tham_so(room, rng):
    room.put({"/usr/local/bin/lam-the": CARD}, owner="root", mode=0o755)
    return {"mau": rng.choice(COLORS), "ten": rng.choice(NAMES)}


def check_tham_so(room, facts, shell):
    if not room.exists("the.txt"):
        raise Miss("Chưa có thẻ nào được làm.")
    card = room.read("the.txt").strip()
    if card != f"Thẻ màu {facts['mau']} của {facts['ten']}":
        raise Miss(f"Thẻ vừa làm ghi: {card}.")


def setup_tim_trong_tep_dai(room, rng):
    lines = [f"Trang nhật ký {i}: trời {rng.choice(['nắng', 'mưa', 'gió'])}, đi được {rng.randint(5, 30)} dặm." for i in range(1, rng.randint(400, 600))]
    number = rng.randint(100, 999)
    lines[rng.randint(200, 380)] = f"Trang nhật ký bí mật: KHO-BAU chôn cách cây dừa {number} bước."
    room.put({"dai.txt": "\n".join(lines) + "\n"})
    return {"_so": number}


def check_tim_trong_tep_dai(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_so']}\n")


def setup_luu_danh_sach(room, rng):
    return {"_ten": _box(room, rng)}


def check_luu_danh_sach(room, facts, shell):
    got = room.read("danh-sach.txt").split()
    if not got:
        raise Miss("danh-sach.txt đang trống.")
    want = facts["_ten"]
    if "total" in got or len(got) > 3 * len(want):
        raise Miss("danh-sach.txt có cả thông tin chi tiết, đề chỉ cần tên tệp.")
    missing, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want))
    if missing:
        raise Miss(f"danh-sach.txt còn thiếu {len(missing)} tên, ví dụ {missing[0]}.")
    if extra:
        raise Miss(f"danh-sach.txt thừa {extra[0]}.")
    if len(room.read("danh-sach.txt").splitlines()) != len(want):
        raise Miss("Đủ tên nhưng chưa phải mỗi tên một dòng.")
