from linuxkit import Miss, expect_text

NOW = """#!/bin/bash
echo "{word}" > ~/ket-qua.txt
echo "Đã ghi ~/ket-qua.txt"
"""


def _finds(room, shell, name):
    """Đường dẫn mà shell của người học sẽ chạy khi gõ `name`, hoặc rỗng."""
    script = 'cd "$1"; PATH=$2; hash -r; type -P -- "$3"'
    found = room.run(script, "/", shell.vars.get("PATH", ""), name, user="hoc", check=False).strip()
    return room.run('readlink -f -- "$1"', found).strip() if found else ""


def _no_shadow(shell, name):
    if name in shell.aliases or name in shell.functions:
        raise Miss(f"{name} đang là alias hoặc function, còn đề nói về PATH.")


def setup_chay_tai_cho(room, rng):
    word = f"Mã {rng.randint(1000, 9999)}"
    room.put({"cong-cu/bao-gio": NOW.format(word=word)}, mode=0o755)
    return {"_dung": word}


def check_chay_tai_cho(room, facts, shell):
    expect_text(room, "ket-qua.txt", facts["_dung"] + "\n")


def setup_them_vao_path(room, rng):
    name = rng.choice(["dem-sach", "tinh-tien", "in-nhan"])
    room.put({f"ung-dung/bin/{name}": "#!/bin/bash\necho Chạy được rồi\n"}, mode=0o755)
    return {"lenh": name}


def check_them_vao_path(room, facts, shell):
    name = facts["lenh"]
    _no_shadow(shell, name)
    if _finds(room, shell, name) != f"/home/hoc/ung-dung/bin/{name}":
        raise Miss(f"Đứng ở thư mục khác thì shell này chưa tìm ra {name}.")
    if not _finds(room, shell, "ls"):
        raise Miss("Shell không còn tìm ra ls: các thư mục cũ đã mất khỏi PATH.")


def setup_hai_ban(room, rng):
    old = rng.randint(1, 4)
    for folder, version in (("/usr/local/bin", old), ("/opt/moi/bin", old + rng.randint(1, 4))):
        room.put({f"{folder}/phien-ban": f"#!/bin/bash\necho Bản {version}\n"}, owner="root", mode=0o755)
    return {}


def check_hai_ban(room, facts, shell):
    _no_shadow(shell, "phien-ban")
    found = _finds(room, shell, "phien-ban")
    if found != "/opt/moi/bin/phien-ban":
        raise Miss(f"Shell đang chạy {found or 'không gì cả'}.")
    if not _finds(room, shell, "ls"):
        raise Miss("Shell không còn tìm ra ls: các thư mục cũ đã mất khỏi PATH.")


def setup_path_hong(room, rng):
    room.put({"hong.sh": f"PATH=/home/hoc/{rng.choice(['bin', 'cong-cu', 'app/bin'])}\nda_nap_hong=1\n"})
    return {}


def check_path_hong(room, facts, shell):
    if "da_nap_hong" not in shell.vars:
        raise Miss("Shell này chưa chạy source hong.sh.")
    lost = [name for name in ("ls", "cp", "find", "clear") if not _finds(room, shell, name)]
    if lost:
        raise Miss(f"Shell vẫn chưa tìm ra {', '.join(lost)}.")


def setup_cat_gia(room, rng):
    folder = f"/opt/{rng.choice(['tien-ich', 'do-choi', 'cu'])}-{rng.randint(1, 9)}/bin"
    room.put({f"{folder}/date": "#!/bin/bash\necho 'Thứ Tám, ngày 32 tháng 13'\n"}, owner="root", mode=0o755)
    room.put({"moi-truong.sh": f"export PATH={folder}:$PATH\n"})
    return {"_dung": f"{folder}/date"}


def check_cat_gia(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_thu_muc_rieng(room, rng):
    text = f"#!/bin/bash\necho 'Đã dọn {rng.randint(2, 40)} tệp rác'\n"
    room.put({"don-nha.sh": text})
    return {"_noi_dung": text}


def check_thu_muc_rieng(room, facts, shell):
    _no_shadow(shell, "don-nha")
    if not room.exists("bin/don-nha"):
        raise Miss("Chưa có ~/bin/don-nha.")
    if room.read("bin/don-nha") != facts["_noi_dung"]:
        raise Miss("~/bin/don-nha khác nội dung của don-nha.sh.")
    if room.run('[ -x "$1" ] && echo co || echo khong', "bin/don-nha", user="hoc").strip() != "co":
        raise Miss("~/bin/don-nha chưa được phép chạy.")
    if _finds(room, shell, "don-nha") != "/home/hoc/bin/don-nha":
        raise Miss("Shell này chưa tìm ra don-nha.")
