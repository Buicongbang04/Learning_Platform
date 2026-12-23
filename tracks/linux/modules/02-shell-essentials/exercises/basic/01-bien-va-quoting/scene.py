from linuxkit import Miss, expect_text, tree

GREET = """#!/bin/bash
if [ -z "$TEN_BAN" ]; then
  echo "chao: chưa biết tên bạn (biến môi trường TEN_BAN đang trống)" >&2
  exit 1
fi
echo "Chào $TEN_BAN!"
"""


def setup_dat_bien(room, rng):
    name = rng.choice(["thanh_pho", "mon_an", "loi_nhan", "tua_de"])
    value = f"{rng.choice(['Hà Nội', 'phở bò', 'sông Hương', 'chợ Lớn'])}  số {rng.randint(10, 99)}"
    return {"ten": name, "gia_tri": value}


def check_dat_bien(room, facts, shell):
    name = facts["ten"]
    if name not in shell.vars:
        raise Miss(f"Shell này chưa có biến {name}.")
    if shell.vars[name] != facts["gia_tri"]:
        raise Miss(f"Biến {name} đang là {shell.vars[name]!r}.")


def setup_cho_chuong_trinh_con(room, rng):
    room.put({"/usr/local/bin/chao": GREET}, owner="root", mode=0o755)
    return {"ten": rng.choice(["Lan", "Minh", "Thảo", "Quân", "Vy"])}


def check_cho_chuong_trinh_con(room, facts, shell):
    if "TEN_BAN" not in shell.vars:
        raise Miss("Shell này chưa có biến TEN_BAN.")
    if shell.vars["TEN_BAN"] != facts["ten"]:
        raise Miss(f"TEN_BAN đang là {shell.vars['TEN_BAN']!r}.")
    if "TEN_BAN" not in shell.env:
        raise Miss("TEN_BAN có trong shell, nhưng chương trình con như chao chưa nhìn thấy nó.")


def setup_nhay_don_hay_kep(room, rng):
    price, home = rng.randint(2, 9) * 10, rng.choice(["$HOME", "$USER", "$PATH"])
    return {"dong": f"Giá * {price}$ mỗi cuốn, biến {home} & dấu \" giữ nguyên"}


def check_nhay_don_hay_kep(room, facts, shell):
    expect_text(room, "gia.txt", facts["dong"] + "\n")


def setup_ket_qua_lenh(room, rng):
    return {}


def check_ket_qua_lenh(room, facts, shell):
    names = [name for name in tree(room, ".") if name.startswith("nhat-ky")]
    if not names:
        raise Miss("Chưa có tệp nhat-ky-….txt trong thư mục nhà.")
    want = f"nhat-ky-{room.run('date +%F').strip()}.txt"
    if want not in names:
        raise Miss(f"Có {names[0]}, tên này chưa đúng.")


def setup_bien_trong_ten(room, rng):
    code = f"kho{rng.randint(100, 999)}"
    room.put({"dat-san.sh": f"ma={code}\n"})
    return {"_ma": code}


def check_bien_trong_ten(room, facts, shell):
    want = f"{facts['_ma']}_cu"
    if tree(room, want).get("") != "d":
        near = [name for name in tree(room, ".") if name.startswith(facts["_ma"]) or name.endswith("_cu")]
        raise Miss(f"Chưa có thư mục {want}." + (f" Đang có {near[0]}." if near else ""))


def setup_co_khoang_trang(room, rng):
    name = f"{rng.choice(['anh', 'bai', 'thu'])} {rng.choice(['he', 'dong', 'xuan'])}  {rng.randint(2015, 2025)}"
    room.put({"thu-muc.txt": f"{name}\n", f"{name}/mot.txt": "1\n", f"{name}/hai.txt": "2\n"})
    return {"_ten": name, "_truoc": tree(room, name)}


def check_co_khoang_trang(room, facts, shell):
    if not room.exists("luu-tru"):
        raise Miss("Chưa có luu-tru.")
    if tree(room, "luu-tru") != facts["_truoc"]:
        raise Miss("luu-tru không có đúng nội dung của thư mục cũ.")
    if room.exists(facts["_ten"]):
        raise Miss("Thư mục cũ vẫn còn.")
    if facts["_ten"] not in shell.vars.values():
        raise Miss("Thư mục đã đúng, nhưng không có biến nào trong shell giữ đúng tên của nó.")
