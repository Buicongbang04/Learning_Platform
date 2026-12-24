from linuxkit import Miss, expect_kept, fresh_shell


def _new_shell(room, script, login=False):
    out = fresh_shell(room, script, login)
    if not out:
        raise Miss("Mở shell mới thì bị lỗi hoặc bị treo, có thể do dòng vừa thêm.")
    return out.rstrip("\n")


def setup_giu_lai_bien(room, rng):
    return {"gia_tri": rng.choice(["vim", "nano"]), "_truoc": room.read(".bashrc")}


def check_giu_lai_bien(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    got = _new_shell(room, "bash --norc -c 'echo \"[$EDITOR]\"'")[1:-1]
    if not got:
        exists = _new_shell(room, 'echo "x$EDITOR"') != "x"
        raise Miss("Shell mới có EDITOR nhưng chương trình con không thấy." if exists else "Shell mới mở chưa có biến EDITOR.")
    if got != facts["gia_tri"]:
        raise Miss(f"Trong shell mới, EDITOR là {got!r}.")


def setup_nap_lai(room, rng):
    value = f"nhom-{rng.randint(100, 999)}"
    room.run('echo "export MA_NHOM=$1" >> .bashrc', value, user="hoc")
    return {"_dung": value, "_truoc": room.read(".bashrc")}


def check_nap_lai(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    if shell.env.get("MA_NHOM") != facts["_dung"]:
        raise Miss("Shell này chưa có MA_NHOM đúng như trong ~/.bashrc.")
    if shell.env.get("SHLVL") != "1":
        raise Miss("Bạn đang ở một shell mới mở bên trong shell cũ. Đề cần chính shell ban đầu.")


def setup_them_path_vinh_vien(room, rng):
    folder = f"cong-cu-{rng.randint(10, 99)}/bin"
    room.put({f"{folder}/thu": "#!/bin/bash\necho ok\n"}, mode=0o755)
    return {"thu_muc": folder, "_truoc": room.read(".bashrc")}


def check_them_path_vinh_vien(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    want = f"/home/hoc/{facts['thu_muc']}"
    script = "export PATH=/thu-nghiem:/usr/bin:/bin; timeout 5 bash -ic 'echo; echo \"$PATH\"' < /dev/null 2> /dev/null | tail -1"
    parts = room.run(script, user="hoc").strip().split(":")
    if want not in parts:
        if any(part.startswith("~") or "$" in part for part in parts):
            wrong = next(part for part in parts if part.startswith("~") or "$" in part)
            raise Miss(f"PATH của shell mới có một mục chưa được thay thành đường dẫn thật: {wrong}.")
        raise Miss(f"PATH của shell mới chưa có {want}.")
    if "/thu-nghiem" not in parts:
        raise Miss("PATH bị ghi cứng: thư mục có trong PATH từ trước khi mở shell mới đã mất.")
    if parts.index(want) < parts.index("/thu-nghiem"):
        raise Miss(f"{want} đứng trước các thư mục cũ, đề cần nó ở cuối.")


def setup_bashrc_hong(room, rng):
    broken = rng.choice(
        [
            "if [ -d ~/ghi-chu ]; then\n  export GHI_CHU=~/ghi-chu\n",
            "if [ -d ~/ghi-chu ]; then\n  export GHI_CHU=~/ghi-chu\ndone\n",
            "for d in ~/ghi-chu ~/tai-lieu; do\n  [ -d \"$d\" ] && export NOI_GHI=$d\nfi\n",
        ]
    )
    text = room.read(".bashrc")
    room.put({".bashrc": f"{text}\n# Thêm ngày hôm qua\n{broken}\nalias ll-moi='ls -lA --color=auto'\n"})
    return {"_truoc": text}


def check_bashrc_hong(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_truoc"])
    error = room.run("bash -n .bashrc 2>&1 | head -1", user="hoc").strip()
    if error:
        raise Miss(f"Vẫn còn lỗi: {error}")
    if "ls -lA" not in fresh_shell(room, "echo; alias ll-moi 2>/dev/null; echo"):
        raise Miss("Shell mới mở chưa có alias ll-moi.")


def setup_chi_khi_dang_nhap(room, rng):
    return {"chao": f"Chào ngày mới số {rng.randint(10, 99)}", "_truoc": room.read(".bashrc")}


def check_chi_khi_dang_nhap(room, facts, shell):
    login = room.run("cd; timeout 10 bash -lic exit < /dev/null 2> /dev/null", user="hoc", check=False)
    child = room.run("cd; timeout 10 bash -ic exit < /dev/null 2> /dev/null", user="hoc", check=False)
    if facts["chao"] not in login:
        raise Miss("Đăng nhập (bash -l) chưa thấy câu chào.")
    if login.count(facts["chao"]) > 1:
        raise Miss("Đăng nhập một lần mà câu chào in ra nhiều lần.")
    if facts["chao"] in child:
        raise Miss("Mở shell con bằng bash cũng thấy câu chào.")
    if fresh_shell(room, "type -t ls", login=True).strip() != "alias":
        raise Miss("Có câu chào, nhưng shell đăng nhập không còn đọc ~/.bashrc như trước.")
    expect_kept(room, ".bashrc", facts["_truoc"])
