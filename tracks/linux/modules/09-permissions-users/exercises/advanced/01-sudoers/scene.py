from linuxkit import Miss

NAMES = ["lan", "binh", "duc", "hoa", "khanh", "minh", "ngoc", "quynh", "son", "thao"]


def _program(room, name, text="echo xong; id -un"):
    room.put({f"/usr/local/bin/{name}": f"#!/bin/sh\n{text}\n"}, owner="root", mode=0o755)


def _rule(room, name, text):
    room.put({f"/etc/sudoers.d/{name}": text}, owner="root", mode=0o440)


def _sudo(room, name, *command):
    """(exit code, stdout) khi `name` chạy sudo -n với các tham số này."""
    out = room.run('n=$1; shift; runuser -u "$n" -- sudo -n "$@" 2> /dev/null; echo "ma=$?"', name, *command, check=False)
    text, _, code = out.rpartition("ma=")
    return int(code), text.strip()


def _valid(room, strict=False):
    """`strict`: đòi cả quyền 0440; không thì chỉ đòi đúng cú pháp."""
    lines = room.run("visudo -c 2>&1 || true").splitlines()
    wrong = [line.strip() for line in lines if not line.endswith("parsed OK") and (strict or "bad permissions" not in line)]
    if wrong:
        raise Miss(f"visudo -c báo: {wrong[0]}")
    if _sudo(room, "hoc", "id", "-un") != (0, "root"):
        raise Miss("Chính bạn (user hoc) không còn dùng được sudo. Gõ redo để làm lại.")


def _only(room, name, *allowed):
    """`name` chạy được `allowed`, không chạy được các lệnh thử khác."""
    code, text = _sudo(room, name, *allowed)
    if code:
        raise Miss(f"{name} chưa chạy được: sudo {' '.join(allowed)}")
    for command in (["id"], ["bash", "-c", "true"], ["/usr/bin/cat", "/etc/shadow"]):
        if _sudo(room, name, *command)[0] == 0:
            raise Miss(f"{name} vẫn chạy được: sudo {' '.join(command)}")
    return text


def setup_mot_lenh(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    _program(room, "khoi-dong-web")
    _program(room, "tat-may")
    return {"ten": name}


def check_mot_lenh(room, facts, shell):
    _valid(room)
    if not _only(room, facts["ten"], "/usr/local/bin/khoi-dong-web").endswith("root"):
        raise Miss("Lệnh chạy được nhưng không phải với quyền root.")
    if _sudo(room, facts["ten"], "/usr/local/bin/tat-may")[0] == 0:
        raise Miss(f"{facts['ten']} còn chạy được cả /usr/local/bin/tat-may bằng sudo.")


def setup_lam_user_khac(room, rng):
    member, other, outsider = rng.sample(NAMES, 3)
    room.run('groupadd van-kho; useradd -m kho; for u; do useradd -m "$u"; done; usermod -aG van-kho "$1"; usermod -aG van-kho "$2"', member, other, outsider)
    _program(room, "xuat-kho")
    _program(room, "nhap-kho")
    return {"nhom": "van-kho", "_trong": [member, other], "_ngoai": outsider}


def check_lam_user_khac(room, facts, shell):
    _valid(room)
    for name in facts["_trong"]:
        for program in ("xuat-kho", "nhap-kho"):
            code, text = _sudo(room, name, "-u", "kho", f"/usr/local/bin/{program}")
            if code or not text.endswith("kho"):
                raise Miss(f"{name} chưa chạy được: sudo -u kho /usr/local/bin/{program}")
        for command in (["/usr/local/bin/xuat-kho"], ["id"], ["-u", "kho", "bash", "-c", "true"]):
            if _sudo(room, name, *command)[0] == 0:
                raise Miss(f"{name} vẫn chạy được: sudo {' '.join(command)}")
    if _sudo(room, facts["_ngoai"], "-u", "kho", "/usr/local/bin/xuat-kho")[0] == 0:
        raise Miss(f"{facts['_ngoai']}, người ngoài nhóm, cũng chạy được.")


def setup_sai_cu_phap(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    _program(room, "in-tem")
    broken = rng.choice(["{0} ALL=(root) NOPASSWD /usr/local/bin/in-tem", "{0} ALL=(root NOPASSWD: /usr/local/bin/in-tem", "{0} ALL=(root) NOPASWD: /usr/local/bin/in-tem", "{0} ALL=(root) NOPASSWD: usr/local/bin/in-tem"])
    _rule(room, rng.choice(["may-in", "20-in-tem"]), f"# máy in tem ở kho\n{broken.format(name)}\n")
    return {"ten": name}


def check_sai_cu_phap(room, facts, shell):
    _valid(room, strict=True)
    if not _only(room, facts["ten"], "/usr/local/bin/in-tem").endswith("root"):
        raise Miss("in-tem chạy được nhưng không phải với quyền root.")


def setup_qua_rong(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    room.put({"/var/log/ung-dung.log": "".join(f"dòng {n}\n" for n in range(200)), "/var/log/khac.log": "x\n"}, owner="root", mode=0o600)
    _rule(room, rng.choice(["xem-log", "50-log"]), f"{name} ALL=(ALL) NOPASSWD: /usr/bin/less\n")
    return {"ten": name}


def check_qua_rong(room, facts, shell):
    _valid(room)
    _only(room, facts["ten"], "/usr/bin/tail", "-n", "100", "/var/log/ung-dung.log")
    for command in (["/usr/bin/less", "/etc/shadow"], ["/usr/bin/tail", "-n", "100", "/etc/shadow"], ["/usr/bin/tail", "/var/log/khac.log"], ["/usr/bin/tail", "-n", "100", "/var/log/ung-dung.log", "/etc/shadow"]):
        if _sudo(room, facts["ten"], *command)[0] == 0:
            raise Miss(f"{facts['ten']} vẫn chạy được: sudo {' '.join(command)}")


def setup_thu_hoi(room, rng):
    name, other = rng.sample(NAMES, 2)
    room.run('for u; do useradd -m "$u"; done; usermod -aG sudo "$1"', name, other)
    _program(room, "sao-luu")
    _rule(room, "90-tam", f"{name} ALL=(ALL) NOPASSWD: ALL\n")
    _rule(room, "sao-luu", f"# sao lưu đêm\n{name}, {other} ALL=(root) NOPASSWD: /usr/local/bin/sao-luu\n")
    return {"ten": name, "khac": other}


def check_thu_hoi(room, facts, shell):
    _valid(room)
    if not room.run('getent passwd "$1" || true', facts["ten"]):
        raise Miss(f"User {facts['ten']} đã bị xoá. Gõ redo để làm lại.")
    if _sudo(room, facts["khac"], "/usr/local/bin/sao-luu")[0]:
        raise Miss(f"{facts['khac']} không còn chạy được /usr/local/bin/sao-luu.")
    out = room.run('sudo -l -U "$1" 2>&1 || true', facts["ten"])
    if "not allowed" not in out:
        rules = [line.strip() for line in out.splitlines() if line.startswith("    (")]
        raise Miss(f"{facts['ten']} vẫn còn quyền: {rules[0] if rules else out.strip()[:120]}")
