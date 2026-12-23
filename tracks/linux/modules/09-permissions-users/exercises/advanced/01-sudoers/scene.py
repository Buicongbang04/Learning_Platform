import re

from linuxkit import Miss, tree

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
    wrong = [line.strip() for line in lines if not line.endswith("parsed OK") and not line.startswith("Warning:") and (strict or "bad permissions" not in line)]
    if wrong:
        raise Miss(f"visudo -c báo: {wrong[0]}")
    if _sudo(room, "hoc", "id", "-un") != (0, "root"):
        raise Miss("Chính bạn (user hoc) không còn dùng được sudo. Gõ redo để làm lại.")


def _rights(room, name):
    """{(làm ai, lệnh)} theo sudo -l, gồm cả những luật đòi mật khẩu."""
    listing = room.run('sudo -l -U "$1" 2>&1 || true', name).partition("may run the following commands")[2]
    found = set()
    for rule in re.split(r"\n    \(", listing)[1:]:
        who, _, commands = " ".join(rule.split()).partition(") ")
        who = who.partition(" : ")[0].replace("#0", "root")
        found |= {(who, re.sub(r"^(?:[A-Z_]+: ?)*(?:sha\d+:\S+ )?", "", command).removesuffix(' ""')) for command in commands.split(", ")}
    return found


def _only(room, name, *command, runas="root"):
    """`name` chạy được đúng lệnh này không cần mật khẩu; mọi luật khác của người đó đều là thừa."""
    options = [] if runas == "root" else ["-u", runas]
    code, text = _sudo(room, name, *options, *command)
    if code:
        raise Miss(f"{name} chưa chạy được: sudo {' '.join([*options, *command])}")
    if not text.endswith(runas) and command[0].startswith("/usr/local/"):
        raise Miss(f"Lệnh chạy được nhưng không phải với quyền của {runas}.")


def _nothing_else(room, name, commands, runas=("root", "ALL")):
    extra = sorted(f"({who}) {command}" for who, command in _rights(room, name) if command not in commands or who not in runas)
    if extra:
        raise Miss(f"{name} còn được cấp quyền: {extra[0]}")


def setup_mot_lenh(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    _program(room, "khoi-dong-web")
    _program(room, "tat-may")
    return {"ten": name, "_goc": tree(room, "/etc/sudoers")}


def check_mot_lenh(room, facts, shell):
    _valid(room)
    program = "/usr/local/bin/khoi-dong-web"
    _only(room, facts["ten"], program)
    _nothing_else(room, facts["ten"], {program})
    if tree(room, "/etc/sudoers") != facts["_goc"]:
        raise Miss("/etc/sudoers đã bị sửa. Đề yêu cầu một tệp riêng trong /etc/sudoers.d. Gõ redo để làm lại.")
    if room.run("find /usr/local/bin/khoi-dong-web ! -user root -o -perm /022").strip():
        raise Miss(f"{program} không thuộc về root hoặc người khác sửa được, tức là họ chạy được mọi thứ bằng root.")


def setup_lam_user_khac(room, rng):
    member, other, outsider = rng.sample(NAMES, 3)
    room.run('groupadd van-kho; useradd -m kho; for u; do useradd -m "$u"; done; usermod -aG van-kho "$1"; usermod -aG van-kho "$2"', member, other, outsider)
    _program(room, "xuat-kho")
    _program(room, "nhap-kho")
    return {"nhom": "van-kho", "_a": member, "_b": other, "_trong": [member, other], "_ngoai": outsider}


def check_lam_user_khac(room, facts, shell):
    _valid(room)
    programs = {"/usr/local/bin/xuat-kho", "/usr/local/bin/nhap-kho"}
    for name in facts["_trong"]:
        for program in sorted(programs):
            _only(room, name, program, runas="kho")
        _nothing_else(room, name, programs, runas=("kho",))
        groups = set(re.findall(r"\n    \(\S+ : ([^)]+)\)", room.run('sudo -l -U "$1" 2>&1 || true', name)))
        if groups - {"kho"}:
            raise Miss(f"{name} còn chạy được các lệnh đó với quyền của nhóm {sorted(groups)[0]}.")
    outsider = facts["_ngoai"]
    if _rights(room, outsider):
        raise Miss(f"{outsider}, người ngoài nhóm, cũng có quyền sudo.")
    room.run('usermod -aG "$1" "$2"', facts["nhom"], outsider)
    try:
        if not _rights(room, outsider):
            raise Miss(f"Luật chưa áp cho cả nhóm: người mới vào nhóm {facts['nhom']} không có quyền gì.")
    finally:
        room.run('gpasswd -d "$2" "$1"', facts["nhom"], outsider)


def setup_sai_cu_phap(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    _program(room, "in-tem")
    broken = rng.choice(["{0} ALL=(root) NOPASSWD /usr/local/bin/in-tem", "{0} ALL=(root NOPASSWD: /usr/local/bin/in-tem", "{0} ALL=(root) NOPASWD: /usr/local/bin/in-tem", "{0} ALL=(root) NOPASSWD: usr/local/bin/in-tem"])
    _rule(room, rng.choice(["may-in", "20-in-tem"]), f"# máy in tem ở kho\n{broken.format(name)}\n")
    return {"ten": name}


def check_sai_cu_phap(room, facts, shell):
    _valid(room, strict=True)
    _only(room, facts["ten"], "/usr/local/bin/in-tem")
    _nothing_else(room, facts["ten"], {"/usr/local/bin/in-tem"})


def setup_qua_rong(room, rng):
    name = rng.choice(NAMES)
    room.run('useradd -m "$1"', name)
    room.put({"/var/log/ung-dung.log": "".join(f"dòng {n}\n" for n in range(200)), "/var/log/khac.log": "x\n"}, owner="root", mode=0o600)
    _rule(room, rng.choice(["xem-log", "50-log"]), f"{name} ALL=(ALL) NOPASSWD: /usr/bin/less\n")
    return {"ten": name}


def check_qua_rong(room, facts, shell):
    _valid(room)
    _only(room, facts["ten"], "/usr/bin/tail", "-n", "100", "/var/log/ung-dung.log")
    _nothing_else(room, facts["ten"], {"/usr/bin/tail -n 100 /var/log/ung-dung.log"})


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
    _nothing_else(room, facts["khac"], {"/usr/local/bin/sao-luu"})
    out = room.run('sudo -l -U "$1" 2>&1 || true', facts["ten"])
    if "not allowed" not in out:
        rules = [line.strip() for line in out.splitlines() if line.startswith("    (")]
        raise Miss(f"{facts['ten']} vẫn còn quyền: {rules[0] if rules else out.strip()[:120]}")
