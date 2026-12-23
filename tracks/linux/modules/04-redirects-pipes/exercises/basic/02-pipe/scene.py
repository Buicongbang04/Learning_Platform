from collections import Counter

from linuxkit import Miss, expect_text

NAMES = ["An", "Bình", "Chi", "Dũng", "Giang", "Hoa", "Khánh", "Lan", "Minh", "Nga", "Phúc", "Quyên", "Sơn", "Thảo"]


def _swipes(room, rng):
    people = rng.sample(NAMES, rng.randint(8, 12))
    counts = rng.sample(range(9, 60), len(people))
    lines = [name for name, count in zip(people, counts) for _ in range(count)]
    rng.shuffle(lines)
    room.put({"cham-cong.txt": "\n".join(lines) + "\n"})
    return lines


def setup_dem_dong_khop(room, rng):
    return {"_dung": len(_swipes(room, rng))}


def check_dem_dong_khop(room, facts, shell):
    answer = room.read("tra-loi.txt").replace("cham-cong.txt", "").strip()
    if answer != str(facts["_dung"]):
        raise Miss(f"tra-loi.txt đang ghi {answer[:60]!r}, chưa đúng.")


def setup_bao_nhieu_nguoi(room, rng):
    return {"_dung": len(set(_swipes(room, rng)))}


def check_bao_nhieu_nguoi(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_top_ba(room, rng):
    return {"_dung": [(str(count), name) for name, count in Counter(_swipes(room, rng)).most_common(3)]}


def check_top_ba(room, facts, shell):
    rows = [tuple(line.split()) for line in room.read("top.txt").splitlines()]
    if len(rows) != 3:
        raise Miss(f"top.txt có {len(rows)} dòng, cần 3.")
    for number, (got, want) in enumerate(zip(rows, facts["_dung"]), 1):
        if got != want:
            swapped = " (đang là tên rồi số)" if got == want[::-1] else ""
            raise Miss(f"Dòng {number} của top.txt là {' '.join(got)!r}, chưa đúng{swapped}.")


def setup_khong_tep_tam(room, rng):
    numbers = rng.sample(range(10000, 89999), 26) + rng.sample(range(9000, 9999), 2) + rng.sample(range(900, 999), 2)
    top = max(numbers)
    lines = numbers + [top, top, *rng.sample(numbers, 5)]
    rng.shuffle(lines)
    room.put({"/usr/local/bin/lay-so": "#!/bin/bash\nprintf '%s\\n' " + " ".join(map(str, lines)) + "\n"}, owner="root", mode=0o755)
    return {"_dung": sorted(set(numbers))[-2]}


def check_khong_tep_tam(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def _download(room, code):
    script = f"#!/bin/bash\necho cam\necho bưởi\necho 'tai-du-lieu: đứt kết nối giữa chừng' >&2\nexit {code}\n"
    room.put({"/usr/local/bin/tai-du-lieu": script}, owner="root", mode=0o755)


def setup_ma_thoat(room, rng):
    code = rng.randint(3, 120)
    _download(room, code)
    return {"_dung": code}


def check_ma_thoat(room, facts, shell):
    expect_text(room, "ma.txt", f"{facts['_dung']}\n")


def setup_dung_khi_hong(room, rng):
    _download(room, rng.randint(3, 120))
    return {}


def check_dung_khi_hong(room, facts, shell):
    if "pipefail" not in shell.vars.get("SHELLOPTS", "").split(":"):
        raise Miss("Trong shell này, pipe vẫn chỉ lấy exit code của lệnh cuối.")
