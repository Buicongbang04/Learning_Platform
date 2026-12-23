import time

from linuxkit import Miss, expect_text

NET = r"""
set -e
noi() {  # mạng máy card [địa-chỉ…]
    lan=$1 ns=$2 card=$3; shift 3
    [ -e /run/netns/day ] || ip netns add day
    ip -n day link show dev "$lan" > /dev/null 2>&1 || ip -n day link add name "$lan" up type bridge
    if [ "$ns" = lab ]; then where=1 at=ip; else where=$ns at="ip -n $ns"; [ -e "/run/netns/$ns" ] || { ip netns add "$ns"; ip -n "$ns" link set lo up; }; fi
    port="p$(ip -n day -o link | wc -l)"
    ip -n day link add "$port" type veth peer name "$card" netns "$where"
    ip -n day link set "$port" master "$lan" up
    for address; do $at address add "$address" dev "$card"; done
    $at link set "$card" up
}
"""


def _net(room, script, *args):
    return room.run(NET + script, *args)


def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _ns(room, pid, kind):
    return _sh(room, 'readlink "/proc/$1/ns/$2"', pid, kind)


IDLE = "#!/usr/bin/python3\nimport sys, time\nwhile True: time.sleep(1000)\n"


def _pid(room, name):
    return _sh(room, 'pgrep -x "$1" | head -1', name)


def _named(room, name, where=""):
    """Chạy nền một chương trình không làm gì, tên `name`, trong network namespace `where` nếu có."""
    room.put({f"/usr/local/bin/{name}": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    more = ["-p", f"NetworkNamespacePath=/run/netns/{where}"] if where else []
    room.run('systemd-run -q --collect "$@"', f"--unit=chay-{name}", *more, f"/usr/local/bin/{name}")


def setup_chung_mang(room, rng):
    room.run("for n in a b c; do ip netns add mang-$n; done")
    names = [f"quay-{n}" for n in range(1, 5)]
    rng.shuffle(names)
    for name, where in zip([*names, "web"], ["mang-a", "mang-b", "mang-c", "", "mang-a"]):
        _named(room, name, where)
    time.sleep(0.3)
    return {"_dung": names[0]}


def check_chung_mang(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_ben_trong(room, rng):
    head, host = f"10.{rng.randint(50, 200)}.{rng.randint(1, 200)}", rng.randint(2, 250)
    name = rng.choice(["kho-7", "cua-hang", "web-a1"])
    _net(room, 'noi cau hop eth0 "$1/24"; noi cau lab cau0 "$2/24"', f"{head}.{host}", f"{head}.1")
    room.put({"/usr/local/bin/hop": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=chay-hop -p NetworkNamespacePath=/run/netns/hop unshare -u bash -c "hostname \\"\\$1\\"; exec /usr/local/bin/hop" bash "$1"; sleep 0.4', name)
    return {"_dung": f"{name} {head}.{host}"}


def check_ben_trong(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_hai_pid(room, rng):
    room.put({"/usr/local/bin/xu-ly": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    skips = rng.sample(range(3, 40), 3)
    for index, skip in enumerate(skips):
        script = f"for i in $(seq {skip}); do /bin/true; done; /usr/local/bin/xu-ly & wait"
        room.run('systemd-run -q --collect --unit="thung-$1" unshare -p -f --mount-proc bash -c "$2"', str(index), script)
    time.sleep(0.6)
    rows = [line.split() for line in room.run("for p in $(pgrep -x xu-ly); do echo $p $(awk '/^NSpid/ {print $NF}' /proc/$p/status); done").splitlines()]
    if len({inner for _, inner in rows}) != 3:
        raise RuntimeError(f"PID bên trong bị trùng: {rows}")
    outer, inner = rng.choice(rows)
    return {"trong": inner, "_dung": outer}


def check_hai_pid(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_tep_ben_trong(room, rng):
    code = f"KHO-{rng.randint(10000, 99999)}"
    room.put({"/usr/local/bin/thu-kho": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    room.run('mkdir /data; systemd-run -q --collect --unit=chay-thu-kho unshare -m bash -c "mount -t tmpfs tmpfs /data; echo \\"\\$1\\" > /data/ma-kho.txt; exec /usr/local/bin/thu-kho" bash "$1"; sleep 0.4', code)
    return {"_dung": code, "_pid": _pid(room, "thu-kho")}


def check_tep_ben_trong(room, facts, shell):
    if _pid(room, "thu-kho") != facts["_pid"]:
        raise Miss("Tiến trình thu-kho đã bị dừng. Gõ redo để làm lại.")
    expect_text(room, "ma-kho.txt", facts["_dung"] + "\n")


def setup_ten_rieng(room, rng):
    return {"ten": rng.choice(["thu-nghiem", "ban-sao", "phong-kin"])}


def check_ten_rieng(room, facts, shell):
    if _sh(room, "hostname") != "lab":
        raise Miss(f"Tên của máy thật đã đổi thành {_sh(room, 'hostname')}.")
    pids = _sh(room, "for p in $(pgrep -x sleep); do grep -qz '^100000$' /proc/$p/cmdline && echo $p; done").split()
    if not pids:
        raise Miss("Không có tiến trình sleep 100000 nào đang chạy.")
    names = [_sh(room, 'nsenter -t "$1" -u hostname', pid) for pid in pids]
    if facts["ten"] not in names:
        raise Miss(f"sleep 100000 đang thấy tên máy là {names[0]}.")
