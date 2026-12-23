from linuxkit import Miss, expect_kept, expect_text, fresh_shell


def _defined(room, name):
    if not fresh_shell(room, f"type -t {name}").strip():
        raise Miss(f"Shell mới mở chưa có {name}.")


def setup_alias_dau_tien(room, rng):
    room.put({"thu/.an": "", "thu/hien": "", "thu/b c": ""})
    return {"ten": rng.choice(["ll", "lt", "xem", "dd-ls"]), "_truoc": room.read(".bashrc")}


def check_alias_dau_tien(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"], editable=r"^\s*#?\s*alias ")
    name = facts["ten"]
    _defined(room, name)
    lines = fresh_shell(room, f"{name} thu").splitlines()
    shown = "\n".join(lines)
    if "hien" not in shown:
        raise Miss(f"{name} thu không liệt kê tệp trong thu.")
    if ".an" not in shown:
        raise Miss(f"{name} thu không thấy tệp ẩn.")
    if not any(line.startswith("-rw") and "hien" in line for line in lines):
        raise Miss(f"{name} thu chưa in dạng dài (quyền, chủ, cỡ, giờ).")


def setup_alias_an_toan(room, rng):
    before = room.read(".bashrc")
    line = rng.choice(["alias xoa='rm -rf'", "alias xoa='rm -f'", 'alias xoa="rm -r -f"'])
    room.put({".bashrc": f"{before}\n{line}\nalias chep='cp -i'\n"})
    return {"_truoc": f"{before}\nalias chep='cp -i'\n"}


def check_alias_an_toan(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    _defined(room, "xoa")
    out = fresh_shell(
        room,
        "d=$(mktemp -d); touch $d/a $d/b; echo n | xoa $d/a > /dev/null 2>&1; echo y | xoa $d/b > /dev/null 2>&1; ls $d | tr '\\n' ' '; echo het",
    ).strip()
    if out == "a b het":
        raise Miss("Trả lời y mà xoa vẫn không xoá tệp.")
    if out != "a het":
        raise Miss("Trả lời n mà xoa vẫn xoá mất tệp.")
    script = "d=$(mktemp -d); touch $d/a $d/b; printf 'n\\ny\\n' | xoa $d/a $d/b > /dev/null 2>&1; ls $d | tr '\\n' ' '; echo het"
    if fresh_shell(room, script).strip() != "a het":
        raise Miss("Đưa hai tệp, trả lời n cho tệp đầu và y cho tệp sau, thì kết quả không đúng như đã trả lời.")


def setup_bo_qua_alias(room, rng):
    room.run("echo \"alias ls='ls -F --color=always'\" >> .bashrc", user="hoc")
    names = [f"{word}-{rng.randint(1, 99)}" for word in rng.sample(["but", "thuoc", "keo", "giay", "muc", "tay"], 4)]
    room.put({f"kho/{name}": "" for name in names[:2]})
    room.put({f"kho/{names[2]}": "#!/bin/sh\n"}, mode=0o755)
    room.run('mkdir "kho/$1"', names[3], user="hoc")
    return {"_dung": "".join(f"{name}\n" for name in sorted(names))}


def check_bo_qua_alias(room, facts, shell):
    if "--color=always" not in shell.aliases.get("ls", ""):
        raise Miss("Alias ls của shell này đã bị đổi hoặc bị bỏ.")
    if "\x1b" in room.read("ds.txt"):
        raise Miss("ds.txt còn lẫn mã màu (cat -v ds.txt sẽ thấy).")
    if sorted(room.read("ds.txt").splitlines()) != sorted(facts["_dung"].splitlines()):
        expect_text(room, "ds.txt", facts["_dung"])


def setup_tao_va_vao(room, rng):
    return {"_truoc": room.read(".bashrc"), "_ten": f"x y {rng.randint(1, 99)}/con/chau {rng.randint(1, 9)}"}


def check_tao_va_vao(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    _defined(room, "mkcd")
    room.run("rm -rf /tmp/thu-mkcd; mkdir /tmp/thu-mkcd", user="hoc")
    for name in ("mot", "hai/ba", facts["_ten"]):
        got = fresh_shell(room, f"cd /tmp/thu-mkcd; mkcd '{name}' > /dev/null 2>&1; pwd").strip()
        if got != f"/tmp/thu-mkcd/{name}":
            raise Miss(f"Sau khi chạy mkcd '{name}' trong /tmp/thu-mkcd, chỗ đang đứng là {got or 'không rõ'}.")


def setup_len_tren(room, rng):
    return {"_truoc": room.read(".bashrc")}


def check_len_tren(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    _defined(room, "len")
    room.run("mkdir -p /tmp/a/b/c/d/e", user="hoc")
    for command, want in (("len", "/tmp/a/b/c/d"), ("len 1", "/tmp/a/b/c/d"), ("len 3", "/tmp/a/b"), ("len 5", "/tmp")):
        got = fresh_shell(room, f"cd /tmp/a/b/c/d/e; {command} > /dev/null 2>&1; pwd").strip()
        if got != want:
            raise Miss(f"Đứng ở /tmp/a/b/c/d/e gõ {command} thì tới {got or 'không rõ'}.")
