from linuxkit import Miss, expect_kept, expect_text, fresh_shell, tree

PROMPTS = [
    ("chỗ đang đứng rồi dấu >", "/usr/bin> ", r"\w> "),
    ("tên người dùng, dấu @, tên thư mục đang đứng (không cả đường dẫn), rồi dấu $", "hoc@bin$ ", r"\u@\W$ "),
    ("chỗ đang đứng trong ngoặc vuông, rồi dấu $", "[/usr/bin]$ ", r"[\w]$ "),
]


def _defined(room, facts, name):
    expect_kept(room, ".bashrc", facts["_truoc"])
    if not fresh_shell(room, f"type -t {name}").strip():
        raise Miss(f"Shell mới mở chưa có {name}.")
    room.run("rm -rf /tmp/thu; mkdir -p /tmp/thu/con; touch /tmp/thu/co-san", user="hoc")


def _start(room, rng):
    return {"_truoc": room.read(".bashrc"), "_so": rng.randint(10, 99)}


def setup_sao_luu_nhanh(room, rng):
    return _start(room, rng)


def check_sao_luu_nhanh(room, facts, shell):
    _defined(room, facts, "bk")
    files = {"mot.txt": "1\n", f"hai ba {facts['_so']}.txt": "2\n", "con/bon.txt": "4\n"}
    room.put({f"/tmp/thu/{name}": text for name, text in files.items()})
    before = tree(room, "/tmp/thu")
    want = before | {f"{name}.bak": before[name] for name in files}
    names = " ".join(f"'{name}'" for name in files)
    fresh_shell(room, f"cd /tmp/thu; bk {names} > /dev/null 2>&1")
    got = tree(room, "/tmp/thu")
    lost = sorted(set(want) - set(got))
    if lost:
        raise Miss(f"Chạy bk với ba tệp (một tệp có dấu cách trong tên) mà không có {lost[0]!r}.")
    if got != want:
        odd = next(name for name in sorted(got) if got[name] != want.get(name))
        raise Miss(f"Sau khi chạy bk, {odd!r} không đúng như mong đợi.")


def setup_ghi_nhanh(room, rng):
    room.put({"nhat-ky.txt": "2025-12-31 dòng cũ\n"})
    return _start(room, rng)


def check_ghi_nhanh(room, facts, shell):
    _defined(room, facts, "ghi")
    before = room.read("nhat-ky.txt")
    fresh_shell(room, f"cd /tmp/thu; ghi họp nhóm lúc {facts['_so']} phút; ghi 'mua * và $x'")
    after = room.read("nhat-ky.txt")
    room.put({"nhat-ky.txt": before})
    if not after.startswith(before):
        raise Miss("Chạy ghi thì các dòng cũ của ~/nhat-ky.txt bị mất.")
    day = room.run("date +%F").strip()
    want = [f"{day} họp nhóm lúc {facts['_so']} phút", f"{day} mua * và $x"]
    got = after[len(before):].splitlines()
    if len(got) != 2:
        raise Miss(f"Chạy ghi hai lần từ /tmp/thu thì ~/nhat-ky.txt có thêm {len(got)} dòng.")
    for line, right in zip(got, want):
        if line != right:
            raise Miss(f"ghi đã viết {line!r}, chưa đúng dạng.")


def setup_khung_du_an(room, rng):
    return _start(room, rng)


def check_khung_du_an(room, facts, shell):
    _defined(room, facts, "duan")
    for name in (f"web-{facts['_so']}", f"sach moi {facts['_so']}"):
        cwd = fresh_shell(room, f"cd /tmp/thu; duan '{name}' > /dev/null 2>&1; pwd").strip()
        got = tree(room, f"/tmp/thu/{name}")
        for item in ("", "src", "docs", "README.md"):
            if item not in got:
                raise Miss(f"Sau duan '{name}' không có {name}/{item}".rstrip("/") + ".")
        extra = sorted(set(got) - {"", "src", "docs", "README.md"})
        if extra:
            raise Miss(f"Sau duan '{name}' có thêm {name}/{extra[0]}.")
        if got["src"] != "d" or got["docs"] != "d":
            raise Miss("src và docs phải là thư mục.")
        expect_text(room, f"/tmp/thu/{name}/README.md", f"# {name}\n")
        if cwd != f"/tmp/thu/{name}":
            raise Miss(f"Sau duan '{name}', chỗ đang đứng là {cwd or 'không rõ'}.")


def setup_di_va_nhin(room, rng):
    return _start(room, rng)


def check_di_va_nhin(room, facts, shell):
    _defined(room, facts, "cdl")
    folder = f"/tmp/thu/kho sach {facts['_so']}"
    room.put({f"{folder}/.an": "", f"{folder}/hien": ""})
    out = fresh_shell(room, f"cdl '{folder}' 2>&1; pwd")
    if out.strip().split("\n")[-1] != folder:
        raise Miss(f"Sau cdl '{folder}', chỗ đang đứng không phải thư mục đó.")
    if "hien" not in out or ".an" not in out:
        raise Miss("cdl không liệt kê đủ tệp, kể cả tệp ẩn.")
    out = fresh_shell(room, "cd /tmp; cdl 2>&1; pwd")
    if out.strip().split("\n")[-1] != "/home/hoc" or ".bashrc" not in out:
        raise Miss("cdl không tham số chưa đưa về thư mục nhà và liệt kê.")
    out = fresh_shell(room, "cd /tmp/thu; cdl khong-co 2> /dev/null; echo \"ma=$?\"; pwd").strip().split("\n")
    if out[-1] != "/tmp/thu":
        raise Miss("cdl với thư mục không tồn tại vẫn đổi chỗ đứng.")
    if any("co-san" in line for line in out):
        raise Miss("cdl với thư mục không tồn tại vẫn liệt kê.")
    if out[-2] == "ma=0":
        raise Miss("cdl với thư mục không tồn tại có exit code 0.")


def setup_dau_nhac(room, rng):
    text, example, model = rng.choice(PROMPTS)
    return _start(room, rng) | {"mau": text, "vi_du": example.rstrip(), "_vi_du": example, "_ps1": model}


def check_dau_nhac(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"], editable="PS1=")
    got = fresh_shell(room, "cd /usr/bin; printf '%s\\n' \"${PS1@P}\"").rstrip("\n").replace("\x01", "").replace("\x02", "")
    if got != facts["_vi_du"]:
        raise Miss(f"Shell mới, đứng ở /usr/bin, có dấu nhắc {got!r}.")
    home = fresh_shell(room, "cd /usr; printf '%s\\n' \"${PS1@P}\"").rstrip("\n")
    if home == got:
        raise Miss("Đứng ở thư mục khác mà dấu nhắc không đổi theo.")
