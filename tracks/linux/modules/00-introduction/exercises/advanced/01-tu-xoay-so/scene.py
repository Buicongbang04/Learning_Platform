import calendar
from datetime import date

from linuxkit import expect_text

WORDS = "bầy cá bơi qua cầu gỗ cũ rồi dừng lại nghe mưa rơi trên mái lá bên sông".split()


def _lines(rng, count):
    return [" ".join(rng.choices(WORDS, k=rng.randint(3, 11))) for _ in range(count)]


def setup_dem_dong(room, rng):
    room.put({"truyen.txt": "\n".join(_lines(rng, rng.randint(120, 400))) + "\n"})
    unit, option = rng.choice([("dòng", "-l"), ("từ", "-w"), ("ký tự (character, không phải byte)", "-m")])
    return {"don_vi": unit, "_opt": option, "_dung": room.run('wc "$1" < truyen.txt', option).strip()}


def check_dem_dong(room, facts, shell):
    text = room.read("tra-loi.txt").replace("truyen.txt", "").strip()
    room_text = f"{facts['_dung']}\n"
    if text != facts["_dung"]:
        expect_text(room, "tra-loi.txt", room_text)


def setup_ngay_trong_tuan(room, rng):
    day = date(rng.randint(1975, 2060), rng.randint(1, 12), rng.randint(1, 28))
    return {"ngay": day.isoformat(), "_dung": calendar.day_name[day.weekday()]}


def check_ngay_trong_tuan(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_day_so(room, rng):
    start, step = rng.randint(3, 40), rng.randint(3, 9)
    stop = start + step * rng.randint(20, 60)
    return {"a": start, "b": stop, "buoc": step, "_dung": "".join(f"{i}\n" for i in range(start, stop + 1, step))}


def check_day_so(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])


def setup_xem_cuoi(room, rng):
    count, lines = rng.choice([3, 4, 6, 7, 12, 15]), [f"Ngày {i}: {text}" for i, text in enumerate(_lines(rng, rng.randint(80, 200)), 1)]
    room.put({"nhat-ky.txt": "\n".join(lines) + "\n"})
    return {"n": count, "_dung": "\n".join(lines[-count:]) + "\n"}


def check_xem_cuoi(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])


def setup_so_sanh(room, rng):
    first = [f"{i}. {text}" for i, text in enumerate(_lines(rng, 150), 1)]
    second, index = list(first), rng.randint(20, 130)
    second[index] = f"{index + 1}. con mèo ngồi {rng.randint(10, 99)} phút bên cửa sổ"
    room.put({"ban-1.txt": "\n".join(first) + "\n", "ban-2.txt": "\n".join(second) + "\n"})
    return {"_dung": second[index]}


def check_so_sanh(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
