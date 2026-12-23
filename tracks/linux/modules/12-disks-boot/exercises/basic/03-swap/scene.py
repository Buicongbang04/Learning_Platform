from linuxkit import Miss

def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _active(room):
    """{đường dẫn: cỡ MB} của swap đang bật."""
    rows = [row.split() for row in _sh(room, "swapon --show=NAME,SIZE --bytes --noheadings").splitlines()]
    return {name: int(size) // 2**20 for name, size in rows}


def _after_boot(room, name):
    """Tắt mọi swap rồi `swapon -a` như lúc khởi động."""
    before = _active(room)
    room.run("systemctl daemon-reload; swapoff -a; swapon -a 2> /dev/null || true")
    after = _active(room)
    for lost in before.keys() - after.keys():
        room.run('swapon "$1"', lost)
    if name not in after:
        raise Miss(f"Thử tắt rồi bật lại theo /etc/fstab như lúc khởi động thì {name} không lên.")


def setup_tep_swap(room, rng):
    return {}


def check_tep_swap(room, facts, shell):
    if not room.exists("/swapfile"):
        raise Miss("Chưa có /swapfile.")
    if "/swapfile" not in _active(room):
        raise Miss("/swapfile chưa được bật làm swap.")
    if not 250 <= _active(room)["/swapfile"] <= 256:
        raise Miss(f"Swap ở /swapfile đang có cỡ {_active(room)['/swapfile']} MB.")
    owner, mode = room.run("stat -c '%U %a' /swapfile").split()
    if owner != "root" or mode not in ("600", "400"):
        raise Miss(f"/swapfile thuộc về {owner} với quyền {mode}.")


def setup_swap_mai(room, rng):
    room.run("fallocate -l 200M /swapfile; chmod 600 /swapfile; mkswap -q /swapfile; swapon /swapfile")
    return {}


def check_swap_mai(room, facts, shell):
    if not room.exists("/swapfile"):
        raise Miss("/swapfile đã mất. Gõ redo để làm lại.")
    _after_boot(room, "/swapfile")


def setup_dia_swap(room, rng):
    return {}


def check_dia_swap(room, facts, shell):
    disk = next((name for name, size in _active(room).items() if name.startswith("/dev/vdc") and size > 450), None)
    if not disk:
        raise Miss("/dev/vdc chưa được bật làm swap.")
    rows = [line.split() for line in room.read("/etc/fstab").splitlines() if line.strip() and not line.lstrip().startswith("#")]
    swaps = [row[0] for row in rows if len(row) > 2 and row[2] == "swap"]
    if not swaps:
        raise Miss("/etc/fstab chưa có dòng swap nào.")
    if any(name.startswith("/dev/vd") for name in swaps):
        raise Miss("/etc/fstab gọi đĩa bằng tên /dev/vd…, tên này có thể đổi.")
    _after_boot(room, disk)


def setup_bo_swap(room, rng):
    room.run("fallocate -l 150M /srv/swap-cu; chmod 600 /srv/swap-cu; mkswap -q /srv/swap-cu; echo '/srv/swap-cu none swap sw 0 0' >> /etc/fstab; systemctl daemon-reload; swapon -a")
    return {}


def check_bo_swap(room, facts, shell):
    if any("swap-cu" in name for name in _active(room)):
        raise Miss("/srv/swap-cu vẫn đang được dùng làm swap.")
    if any("swap-cu" in line for line in room.read("/etc/fstab").splitlines() if not line.lstrip().startswith("#")):
        raise Miss("/etc/fstab vẫn còn dòng của /srv/swap-cu.")
    if room.exists("/srv/swap-cu"):
        raise Miss("Tệp /srv/swap-cu vẫn chiếm chỗ.")


def setup_it_swap(room, rng):
    return {"muc": rng.choice([5, 10, 20])}


def check_it_swap(room, facts, shell):
    now = room.run("sysctl -n vm.swappiness").strip()
    if now != str(facts["muc"]):
        raise Miss(f"vm.swappiness đang là {now}.")
    room.run("sysctl -q -w vm.swappiness=60; sysctl -q --system > /dev/null 2>&1 || true")
    after = room.run("sysctl -n vm.swappiness").strip()
    room.run('sysctl -q -w "vm.swappiness=$1"', str(facts["muc"]))
    if after != str(facts["muc"]):
        raise Miss("Giá trị hiện tại đúng, nhưng khởi động lại máy là mất.")
