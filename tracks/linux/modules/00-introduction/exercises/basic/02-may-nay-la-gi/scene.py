from linuxkit import Miss, expect_text

DISTROS = {
    "apt": [("ubuntu", "debian", "Ubuntu 24.04 LTS"), ("linuxmint", "ubuntu debian", "Linux Mint 22"), ("raspbian", "debian", "Raspbian GNU/Linux 12")],
    "dnf": [("rocky", "rhel centos fedora", "Rocky Linux 9.4"), ("almalinux", "rhel centos fedora", "AlmaLinux 9.4"), ("fedora", "", "Fedora Linux 41")],
}


def setup_ban_phan_phoi(room, rng):
    key = rng.choice(["ID", "VERSION_ID", "VERSION_CODENAME", "NAME", "HOME_URL"])
    value = room.run('. /etc/os-release && printf %s "${!1}"', key)
    return {"khoa": key, "_dung": value}


def check_ban_phan_phoi(room, facts, shell):
    if room.exists("tra-loi.txt") and '"' in room.read("tra-loi.txt"):
        raise Miss("tra-loi.txt còn dấu nháy kép.")
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_nhan(room, rng):
    question, option = rng.choice([("phiên bản (release) của kernel", "-r"), ("kiến trúc máy (machine)", "-m"), ("tên kernel", "-s")])
    return {"cau_hoi": question, "_lenh": f"uname {option}", "_dung": room.run('uname "$1"', option)}


def check_nhan(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])


def setup_toi_la_ai(room, rng):
    room.run('groupadd -g "$1" "$2" && usermod -aG "$2" hoc', str(rng.randint(2000, 9000)), rng.choice(["lop-a", "lop-b", "lop-c"]))
    question, script = rng.choice(
        [
            ("tên đăng nhập của bạn trong phòng này", "id -un"),
            ("số uid của bạn", "id -u"),
            ("tên nhóm bắt đầu bằng chữ lop mà bạn thuộc về", "id -Gn | tr ' ' '\\n' | grep lop"),
        ]
    )
    return {"cau_hoi": question, "_dung": room.run(script, user="hoc").strip()}


def check_toi_la_ai(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_ho_hang(room, rng):
    picks = [("apt", rng.choice(DISTROS["apt"])), ("dnf", rng.choice(DISTROS["dnf"]))]
    kind = rng.choice(["apt", "dnf"])
    picks.append((kind, rng.choice([d for d in DISTROS[kind] if d not in [p[1] for p in picks]])))
    rng.shuffle(picks)
    names = ["may-a", "may-b", "may-c"]
    for name, (_, (ident, like, pretty)) in zip(names, picks):
        text = f'PRETTY_NAME="{pretty}"\nID={ident}\n' + (f'ID_LIKE="{like}"\n' if like else "")
        room.put({f"may-khac/{name}/os-release": text})
    index = rng.randrange(3)
    return {"may": names[index], "_dung": picks[index][0]}


def check_ho_hang(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_lenh_o_dau(room, rng):
    return {"lenh": rng.choice(["vim", "sort", "tree", "less", "tmux", "find"])}


def check_lenh_o_dau(room, facts, shell):
    answer = room.read("tra-loi.txt").strip()
    if not answer.startswith("/") or "\n" in answer:
        raise Miss("tra-loi.txt cần đúng một đường dẫn bắt đầu bằng dấu /.")
    if not room.exists(answer):
        raise Miss(f"Trên máy không có {answer}.")
    script = 'readlink -f -- "$1"; readlink -f -- "/usr/bin/$2"'
    ours, real = room.run(script, answer, facts["lenh"]).split()
    if ours != real:
        raise Miss(f"{answer} không phải chương trình chạy khi gõ {facts['lenh']}.")


def setup_lenh_cua_bash(room, rng):
    builtin = rng.choice(["cd", "export", "alias", "history", "umask"])
    names = [builtin, *rng.sample(["ls", "cat", "cp", "mv", "sort", "head", "grep", "less"], 3)]
    rng.shuffle(names)
    return {"bon": ", ".join(names), "_ten": " ".join(names), "_dung": builtin}


def check_lenh_cua_bash(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
