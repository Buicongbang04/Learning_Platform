import time

from linuxkit import Miss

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


ROOTFS = r"""
goc() {  # thư-mục: hệ thống tệp nhỏ, đủ bash và vài lệnh
    mkdir -p "$1"/{bin,lib,lib64,etc,proc,tmp,var,root,dev,srv}; ln -sfn bin "$1/sbin"; mkdir -p "$1/usr"; ln -sfn ../bin "$1/usr/bin"; ln -sfn ../lib "$1/usr/lib"
    for c in bash cat ls ps sleep hostname id touch mkdir rm echo head nc ip env perl; do p=$(readlink -f "$(command -v $c)"); cp "$p" "$1/bin/$c"; ldd "$p" 2> /dev/null | grep -oE '/lib[^ ]+' ; done | sort -u | while read -r l; do mkdir -p "$1$(dirname "$l")"; cp -L "$l" "$1$l"; done
    ln -sfn bash "$1/bin/sh"; mknod -m 666 "$1/dev/null" c 1 3; mknod -m 666 "$1/dev/zero" c 1 5; echo 'root:x:0:0:root:/root:/bin/bash' > "$1/etc/passwd"; echo 'Hop nho 1.0' > "$1/etc/ten-he"
}
"""


def setup_chroot_thieu(room, rng):
    room.run(ROOTFS + "goc /srv/goc")
    lost = rng.choice(["/lib64/ld-linux-x86-64.so.2", "/lib/x86_64-linux-gnu/libtinfo.so.6", "/lib/x86_64-linux-gnu/libc.so.6"])
    room.run('rm "/srv/goc$1"; [ "$1" = /lib64/ld-linux-x86-64.so.2 ] || rm -f /srv/goc/lib64/ld-linux-x86-64.so.2', lost)
    return {}


def check_chroot_thieu(room, facts, shell):
    out = _sh(room, "timeout 5 chroot /srv/goc /bin/bash -c 'cat /etc/ten-he' 2>&1")
    if out != "Hop nho 1.0":
        raise Miss(f"Lệnh trong đề vẫn chưa chạy được: {out[:200]}")
    if _sh(room, "findmnt -rno TARGET | grep '^/srv/goc'"):
        raise Miss("Chạy được, nhưng nhờ gắn thư mục của máy vào trong /srv/goc. Hệ thống tệp này phải tự đủ.")


def setup_lop_phu(room, rng):
    room.run(ROOTFS + "goc /srv/goc")
    return {"_goc": _sh(room, "find /srv/goc | sort | md5sum")}


def check_lop_phu(room, facts, shell):
    options = _sh(room, "findmnt -rno FSTYPE,OPTIONS -M /srv/chay")
    if not options.startswith("overlay "):
        raise Miss("/srv/chay chưa phải là một điểm gắn overlay.")
    room.run("echo thu > /srv/chay/etc/thu-ghi; rm -f /srv/chay/etc/ten-he")
    wrote = _sh(room, "cat /srv/lop-ghi/etc/thu-ghi 2> /dev/null") == "thu"
    kept = _sh(room, "cat /srv/goc/etc/ten-he") == "Hop nho 1.0" and not room.exists("/srv/goc/etc/thu-ghi")
    room.run("rm -f /srv/chay/etc/thu-ghi; echo 'Hop nho 1.0' > /srv/chay/etc/ten-he")
    if not wrote or not kept:
        raise Miss("Ghi thử vào /srv/chay thì thay đổi không nằm ở /srv/lop-ghi, hoặc /srv/goc bị đụng tới.")
    if _sh(room, "find /srv/goc | sort | md5sum") != facts["_goc"]:
        raise Miss("/srv/goc đã bị thay đổi. Gõ redo để làm lại.")


OVER = "mkdir -p /srv/lop-ghi /srv/lop-tam /srv/chay; mount -t overlay overlay -o lowerdir=/srv/goc,upperdir=/srv/lop-ghi,workdir=/srv/lop-tam /srv/chay\n"


def setup_so_mot(room, rng):
    room.run(ROOTFS + "goc /srv/goc\n" + OVER)
    return {"ten": rng.choice(["hop-mot", "quan-nho", "thu-8"])}


def _boxed(room, facts, pid):
    """Điều đầu tiên chưa đúng của container có tiến trình `pid`, trống nếu đúng hết."""
    if _sh(room, 'cat "/proc/$1/root/etc/ten-he" 2> /dev/null', pid) != "Hop nho 1.0":
        return "Gốc của sleep 100000 không phải là /srv/chay."
    inner = _sh(room, "awk '/^NSpid/ {print NF - 1, $NF}' \"/proc/$1/status\"", pid).split()
    if inner[:1] == ["1"]:
        return "sleep 100000 không ở trong PID namespace riêng."
    if inner != ["2", "1"]:
        return f"Trong container, sleep 100000 mang PID {inner[-1]}."
    if _ns(room, pid, "uts") == _ns(room, "1", "uts") or _sh(room, 'nsenter -t "$1" -u hostname', pid) != facts["ten"]:
        return f"Trong container, máy đang tên là {_sh(room, 'nsenter -t $1 -u hostname', pid)}."
    seen = _sh(room, 'ls "/proc/$1/root/proc" | grep -E "^[0-9]+$"', pid).split()
    if "1" not in seen or len(seen) > 5:
        return f"/proc bên trong container đang thấy {len(seen)} tiến trình." if seen else "/proc bên trong container trống."
    return ""


def check_so_mot(room, facts, shell):
    pids = [pid for pid in _sh(room, "pgrep -x sleep").split() if "100000" in _sh(room, 'tr "\\0" " " < "/proc/$1/cmdline"', pid)]
    if not pids:
        raise Miss("Không có sleep 100000 nào đang chạy.")
    said = ""
    for pid in pids:
        said = _boxed(room, facts, pid)
        if not said:
            break
    if said:
        raise Miss(said + (f" (Đang có {len(pids)} tiến trình sleep 100000: tắt những cái làm thử trước đó.)" if len(pids) > 1 else ""))
    if _sh(room, "hostname") != "lab":
        raise Miss("Tên của máy thật cũng đổi theo.")
    if _sh(room, 'readlink /srv/chay/proc/1/exe') or _sh(room, "findmnt -rno TARGET -M /srv/chay/proc"):
        raise Miss("/proc của container cũng hiện ra trên máy: nó được gắn ở ngoài, không phải trong mount namespace riêng.")


def _box(room, body="sleep 1000 while 1;"):
    """Một container có mạng riêng, tiến trình tên hop-chinh."""
    room.put({"/usr/local/bin/hop-chinh": f"#!/usr/bin/perl\n{body}\n"}, owner="root", mode=0o755)
    room.run("systemd-run -q --collect --unit=hop-chinh unshare -n -u -m bash -c 'hostname hop; ip link set lo up; exec /usr/local/bin/hop-chinh'; sleep 0.4")
    return _pid(room, "hop-chinh")


def setup_day_mang(room, rng):
    head = f"10.{rng.randint(50, 200)}.{rng.randint(1, 200)}"
    return {"may": f"{head}.1", "trong": f"{head}.{rng.randint(2, 250)}", "_pid": _box(room)}


def check_day_mang(room, facts, shell):
    pid = facts["_pid"]
    if _pid(room, "hop-chinh") != pid:
        raise Miss("hop-chinh đã bị dừng hoặc khởi động lại. Gõ redo để làm lại.")
    here = _sh(room, "ip -4 -o addr show dev veth0 2> /dev/null | awk '{print $4}'")
    if here != facts["may"] + "/24":
        raise Miss(f"veth0 trên máy đang có địa chỉ: {here or 'chưa có'}.")
    there = _sh(room, 'nsenter -t "$1" -n ip -4 -o addr show dev eth0 2> /dev/null | awk \'{print $4}\'', pid)
    if there != facts["trong"] + "/24":
        raise Miss(f"eth0 trong container đang có địa chỉ: {there or 'chưa có'}.")
    if _sh(room, 'ping -c 2 -i 0.2 -W 1 "$1" > /dev/null && echo thong', facts["trong"]) != "thong":
        raise Miss("Từ máy chưa ping được container.")
    if _sh(room, 'nsenter -t "$1" -n ping -c 2 -i 0.2 -W 1 "$2" > /dev/null && echo thong', pid, facts["may"]) != "thong":
        raise Miss("Từ container chưa ping được máy.")
    if f"via {facts['may']} " not in _sh(room, 'nsenter -t "$1" -n ip route show default', pid) + " ":
        raise Miss("Container chưa có đường mặc định qua máy.")


WEB = "use IO::Socket::INET; my $s = IO::Socket::INET->new(LocalAddr => '0.0.0.0', LocalPort => 80, Listen => 9, ReuseAddr => 1) or die; while (my $c = $s->accept) { while (<$c>) { last if /^\\r?$/ } print $c qq(HTTP/1.0 200 OK\\r\\n\\r\\ntrang trong hop\\n); close $c; }"


def setup_mo_cong(room, rng):
    head = f"10.{rng.randint(50, 200)}.{rng.randint(1, 200)}"
    pid = _box(room, WEB)
    out, guest = rng.sample(range(10, 250), 2)
    script = """
    ip link add veth0 type veth peer name eth0 netns "$1"; ip addr add "$2.1/24" dev veth0; ip link set veth0 up
    nsenter -t "$1" -n sh -c "ip addr add $2.2/24 dev eth0; ip link set eth0 up; ip route add default via $2.1"
    noi ngoai lab wan0 "203.0.113.$3/24"; noi ngoai khach eth0 "203.0.113.$4/24"; sysctl -qw net.ipv4.ip_forward=0
    """
    _net(room, script, pid, head, str(out), str(guest))
    return {"trong": f"{head}.2", "ngoai": f"203.0.113.{out}", "_pid": pid}


def check_mo_cong(room, facts, shell):
    if _pid(room, "hop-chinh") != facts["_pid"]:
        raise Miss("hop-chinh đã bị dừng hoặc khởi động lại. Gõ redo để làm lại.")
    if _sh(room, 'curl -s -m 3 "http://$1/"', facts["trong"]) != "trang trong hop":
        raise Miss("Từ máy này cũng không còn mở được trang của container.")
    out = _sh(room, 'ip netns exec khach curl -s -m 3 "http://$1:8080/" 2>&1', facts["ngoai"])
    if out != "trang trong hop":
        raise Miss(f"Từ máy khách, http://{facts['ngoai']}:8080 vẫn chưa ra trang của container.")
