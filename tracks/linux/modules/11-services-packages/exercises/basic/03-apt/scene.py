from linuxkit import Miss, expect_text

def _unit(room, name, text):
    room.put({f"/etc/systemd/system/{name}": text}, owner="root")


def _program(room, path, body, mode=0o755):
    room.put({path: f"#!/usr/bin/python3 -u\n{body}\n"}, owner="root", mode=mode)


def _show(room, unit, field):
    return room.run('systemctl show -p "$2" --value -- "$1"', unit, field).strip()


def _state(room, unit):
    return room.run('systemctl is-active -- "$1" || true', unit).strip()


def _enabled(room, unit):
    return room.run('systemctl is-enabled -- "$1" 2> /dev/null || true', unit).strip()


def _version(room, name):
    """Phiên bản đang cài, "" nếu chưa cài hoặc đã gỡ."""
    out = room.run('dpkg-query -W -f "\\${db:Status-Abbrev}|\\${Version}" "$1" 2> /dev/null || true', name)
    status, _, version = out.partition("|")
    return version if status.startswith("ii") or status.startswith("hi") else ""


def _install(room, *names):
    room.run('DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$@" > /dev/null 2>&1', *names)


def setup_cai_goi(room, rng):
    return {}


def check_cai_goi(room, facts, shell):
    if not _version(room, "gui-thu"):
        raise Miss("Gói gui-thu chưa được cài.")


def setup_tim_goi(room, rng):
    return {}


def check_tim_goi(room, facts, shell):
    if not _version(room, "doi-ten-anh"):
        raise Miss("Gói làm việc đó chưa được cài.")


def setup_ghim_ban(room, rng):
    return {}


def check_ghim_ban(room, facts, shell):
    version = _version(room, "in-nhan")
    if version != "1.4":
        raise Miss(f"in-nhan đang ở bản {version}." if version else "in-nhan chưa được cài.")
    if "in-nhan" in room.run("DEBIAN_FRONTEND=noninteractive apt-get -s dist-upgrade | grep ^Inst || true"):
        raise Miss("in-nhan đúng bản rồi, nhưng lần apt upgrade tới nó sẽ bị nâng cấp.")


def setup_go_sach(room, rng):
    _install(room, "dem-kho", "gui-thu")
    return {}


def check_go_sach(room, facts, shell):
    if _version(room, "dem-kho"):
        raise Miss("dem-kho vẫn còn được cài.")
    if room.exists("/etc/dem-kho.conf"):
        raise Miss("dem-kho đã gỡ, nhưng còn để lại /etc/dem-kho.conf.")
    if room.run("dpkg -l dem-kho 2> /dev/null | grep ^rc || true"):
        raise Miss("dpkg vẫn ghi dem-kho ở trạng thái rc: đã gỡ nhưng còn cấu hình.")
    if not _version(room, "gui-thu"):
        raise Miss("Gói gui-thu cũng bị gỡ mất rồi. Gõ redo để làm lại.")


def setup_goi_nao(room, rng):
    path, name = rng.choice([("/usr/bin/tree", "tree"), ("/usr/bin/pstree", "psmisc"), ("/usr/bin/scp", "openssh-client"), ("/usr/bin/top", "procps"), ("/usr/bin/tcpdump", "tcpdump"), ("/usr/bin/htop", "htop"), ("/usr/bin/man", "man-db"), ("/usr/bin/iostat", "sysstat")])
    _install(room, "htop")
    if not room.exists(path):
        path, name = "/usr/bin/pstree", "psmisc"
    return {"tep": path, "_dung": name}


def check_goi_nao(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_nang_mot_goi(room, rng):
    _install(room, "in-nhan=1.0", "dem-kho=0.9")
    return {}


def check_nang_mot_goi(room, facts, shell):
    if _version(room, "in-nhan") != "1.0":
        raise Miss(f"in-nhan đã đổi sang bản {_version(room, 'in-nhan') or 'không còn'}. Gõ redo để làm lại.")
    if _version(room, "dem-kho") != "1.2":
        raise Miss(f"dem-kho đang ở bản {_version(room, 'dem-kho') or 'không còn được cài'}.")
