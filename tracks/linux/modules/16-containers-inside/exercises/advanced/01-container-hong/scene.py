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


HOP = r"""#!/bin/bash
# hop: chạy container bằng những lệnh có sẵn của Linux. Cấu hình: /etc/hop/TÊN.conf
cach_dung() { echo "Cách dùng: sudo hop ls | len TÊN | tat TÊN | log TÊN" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "hop cần quyền root: sudo hop $*" >&2; exit 1; }
viec=$1 ten=$2 don_vi=hop-$2 o=/var/lib/hop/$2
[ "$viec" = ls ] || [ -f "/etc/hop/$ten.conf" ] || cach_dung
doc() { sed -n "s/^$1=//p" "${2:-/etc/hop/$ten.conf}"; }
ma() { [ "$(systemctl show -p Result --value "$1")" = oom-kill ] && echo 137 || systemctl show -p ExecMainStatus --value "$1"; }
so_mot() { for p in $(cat "/sys/fs/cgroup/system.slice/$don_vi.service/cgroup.procs" 2> /dev/null); do awk -v p="$p" '/^NSpid/ && NF == 3 && $3 == 1 {print p}' "/proc/$p/status" 2> /dev/null; done; }
tat() {
    p=$(so_mot)
    if [ -n "$p" ]; then
        kill -TERM "$p"
        for _ in $(seq 60); do kill -0 "$p" 2> /dev/null || break; sleep 0.1; done
        kill -0 "$p" 2> /dev/null && { echo "$ten không chịu dừng sau 6 giây, giết hẳn"; kill -KILL "$p"; }
    fi
    systemctl stop "$don_vi" 2> /dev/null
    systemctl reset-failed "$don_vi" 2> /dev/null
    true
}
case $viec in
ls)
    printf '%-10s %-12s %-14s %-8s %s\n' TÊN TRẠNG-THÁI MÃ-THOÁT RAM ĐỊA-CHỈ
    for f in /etc/hop/*.conf; do
        n=$(basename "$f" .conf)
        printf '%-10s %-12s %-14s %-8s %s\n' "$n" "$(systemctl is-active "hop-$n")" "$(ma "hop-$n")" "$(doc ram "$f")" "$(doc dia_chi "$f")"
    done ;;
log) journalctl -u "$don_vi" -o cat --no-pager -n 30 | grep -v "sigprocmask unblock" ;;
tat) tat ;;
len)
    tat
    mountpoint -q "$o/goc" && umount -l "$o/goc"
    rm -rf --one-file-system "$o"; mkdir -p "$o"/{lop-ghi,lop-tam,goc}
    mount -t overlay overlay -o "lowerdir=$(doc anh),upperdir=$o/lop-ghi,workdir=$o/lop-tam" "$o/goc"
    ip link del "v-$ten" 2> /dev/null; ip netns del "$don_vi" 2> /dev/null; ip netns add "$don_vi"
    ip link add "v-$ten" type veth peer name eth0 netns "$don_vi"
    ip link set "v-$ten" master hop0 up
    IFS=. read -r a b c d <<< "$(doc dia_chi)"
    ip -n "$don_vi" link set eth0 address "$(printf '02:42:%02x:%02x:%02x:%02x' "$a" "$b" "$c" "$d")"
    ip -n "$don_vi" link set lo up; ip -n "$don_vi" addr add "$(doc dia_chi)/24" dev eth0; ip -n "$don_vi" link set eth0 up; ip -n "$don_vi" route add default via 10.88.0.1
    nft add table ip "$don_vi"; nft delete table ip "$don_vi"
    cong=$(doc cong)
    [ -z "$cong" ] || nft "add table ip $don_vi; add chain ip $don_vi vao { type nat hook prerouting priority -100; }; add rule ip $don_vi vao iifname wan0 tcp dport ${cong%%:*} dnat to $(doc dia_chi):${cong##*:}"
    gan=$(doc thu_muc)
    # shellcheck disable=SC2016
    systemd-run -q --unit="$don_vi" -p MemoryMax="$(doc ram)" -p MemorySwapMax=0 -p NetworkNamespacePath="/run/netns/$don_vi" -p Environment="$(doc bien)" \
        unshare -p -f -u -m bash -c '
            hostname "$1"
            if [ -n "$3" ]; then mkdir -p "$2/${3##*:}"; mount --bind "${3%%:*}" "$2/${3##*:}" || exit 125; fi
            mount -t proc proc "$2/proc"
            exec chroot "$2" "$4"' bash "$ten" "$o/goc" "$gan" "$(doc lenh)" || exit 1
    sleep 0.5
    systemctl is-active -q "$don_vi" || { echo "$ten đã dừng ngay, mã $(ma "$don_vi"). Xem: sudo hop log $ten" >&2; exit 1; } ;;
*) cach_dung ;;
esac
"""

RULES = """
sysctl -qw net.ipv4.ip_forward=1; ip link add hop0 type bridge; ip addr add 10.88.0.1/24 dev hop0; ip link set hop0 up
nft 'add table ip hop; add chain ip hop ra { type nat hook postrouting priority 100; }; add rule ip hop ra ip saddr 10.88.0.0/24 oifname != "hop0" masquerade'
"""


def _host(room):
    """Máy có lệnh hop, bridge hop0, NAT ra ngoài, và image gốc ở /srv/anh/goc."""
    room.put({"/usr/local/bin/hop": HOP}, owner="root", mode=0o755)
    room.run("mkdir -p /etc/hop /srv/anh\n" + ROOTFS + "goc /srv/anh/goc; cp -r /usr/lib/x86_64-linux-gnu/perl-base /srv/anh/goc/lib/x86_64-linux-gnu/; dmesg -n 1\n" + RULES)


def _image(room, name, files):
    room.run('cp -a /srv/anh/goc "/srv/anh/$1"', name)
    room.put({f"/srv/anh/{name}/bin/{path}": text for path, text in files.items()}, owner="root", mode=0o755)


def _conf(room, name, **values):
    values = {"anh": f"/srv/anh/{name}", "lenh": "/bin/ung-dung", "ram": "100M", "dia_chi": "10.88.0.9", "cong": "", "thu_muc": "", "bien": ""} | values
    room.put({f"/etc/hop/{name}.conf": "".join(f"{key}={value}\n" for key, value in values.items())}, owner="root")


def _one(room, name):
    """PID trên máy của tiến trình số 1 trong container, trống nếu container không chạy."""
    return _sh(room, "for p in $(cat \"/sys/fs/cgroup/system.slice/hop-$1.service/cgroup.procs\" 2> /dev/null); do awk -v p=$p '/^NSpid/ && NF == 3 && $3 == 1 {print p}' /proc/$p/status; done", name)


def _up(room, name):
    """Dựng lại container theo cấu hình đang có."""
    said = room.run('/usr/local/bin/hop len "$1" 2>&1 || true', name).strip()
    if not _one(room, name):
        raise Miss(f"Thử sudo hop len {name} thì container không chạy. {said[:200]}")


def setup_ma_137(room, rng):
    _host(room)
    _image(room, "kho-anh", {"ung-dung": "#!/bin/perl\n$| = 1; $SIG{TERM} = sub { exit 0 }; my @k; for (1 .. 20) { push @k, 'x' x 5_000_000; print \"nạp ảnh $_\\n\"; select undef, undef, undef, 0.1 } print \"sẵn sàng\\n\"; sleep 1000 while 1;\n"})
    _conf(room, "kho-anh", ram=rng.choice(["40M", "50M", "64M"]))
    room.run("hop len kho-anh; sleep 2.5; true")
    return {}


def check_ma_137(room, facts, shell):
    _up(room, "kho-anh")
    time.sleep(3.5)
    if not _one(room, "kho-anh"):
        raise Miss(f"Dựng lại thì kho-anh vẫn chết sau vài giây, mã {_sh(room, "hop ls | awk '$1 == \"kho-anh\" {print $3}'")}.")
    limit = _sh(room, "cat /sys/fs/cgroup/system.slice/hop-kho-anh.service/memory.max")
    if not limit.isdigit() or int(limit) > 300 * 2**20:
        raise Miss(f"Trần RAM của kho-anh đang là {limit if not limit.isdigit() else str(int(limit) // 2**20) + 'M'}.")


OUTSIDE = 'noi ngoai lab wan0 "203.0.113.$1/24"; noi ngoai xa eth0 203.0.113.80/24; noi ngoai khach eth0 203.0.113.90/24; systemd-run -q --collect --unit=may-xa -p NetworkNamespacePath=/run/netns/xa bash -c "cd /srv/xa; exec python3 -m http.server 80"; for i in $(seq 50); do curl -s -m 1 http://203.0.113.80 > /dev/null && exit; sleep 0.1; done; exit 1'


def setup_khong_ra_ngoai(room, rng):
    _host(room)
    room.put({"/srv/xa/index.html": "may ngoai\n"}, owner="root")
    _net(room, OUTSIDE, str(rng.randint(2, 70)))
    _image(room, "ban-hang", {"ung-dung": "#!/bin/bash\nexec sleep 100000\n"})
    _conf(room, "ban-hang")
    room.run("hop len ban-hang")
    faults = {
        "chuyen-goi": ("sysctl -qw net.ipv4.ip_forward=0", "sudo sysctl -w net.ipv4.ip_forward=1"),
        "nat": ("nft flush chain ip hop ra", "sudo nft add rule ip hop ra ip saddr 10.88.0.0/24 oifname wan0 masquerade"),
        "chan": ("nft 'add table inet loc; add chain inet loc chuyen { type filter hook forward priority 0; policy drop; }; add rule inet loc chuyen iifname wan0 oifname hop0 ct state established accept'", "sudo nft add rule inet loc chuyen iifname hop0 accept"),
        "card": ("ip link set hop0 down", "sudo ip link set hop0 up"),
        "sai-nat": ("nft flush chain ip hop ra; nft add rule ip hop ra ip saddr 10.99.0.0/24 masquerade", "sudo nft add rule ip hop ra ip saddr 10.88.0.0/24 oifname wan0 masquerade"),
    }
    name = rng.choice(list(faults))
    room.run(faults[name][0])
    return {"_loi": name, "_sua": faults[name][1]}


def check_khong_ra_ngoai(room, facts, shell):
    if not _one(room, "ban-hang"):
        raise Miss("Container ban-hang không chạy.")
    if _sh(room, "curl -s -m 3 http://203.0.113.80") != "may ngoai":
        raise Miss("Bây giờ từ chính máy này cũng không gọi được máy ngoài.")
    if _sh(room, "ip netns exec hop-ban-hang curl -s -m 3 http://203.0.113.80") != "may ngoai":
        raise Miss("Từ container vẫn chưa gọi được http://203.0.113.80.")


PAGE = "#!/bin/perl\nuse IO::Socket::INET; $| = 1; $SIG{TERM} = sub { exit 0 }; my ($h, $p) = ($ENV{NGHE} || '127.0.0.1', $ENV{CONG} || 80);\nmy $s = IO::Socket::INET->new(LocalAddr => $h, LocalPort => $p, Listen => 9, ReuseAddr => 1) or die \"không mở được $h:$p\\n\"; print \"nghe ở $h:$p\\n\";\nwhile (my $c = $s->accept) { while (<$c>) { last if /^\\r?$/ } print $c \"HTTP/1.0 200 OK\\r\\n\\r\\ntrang quan\\n\"; close $c; }\n"


def setup_cong_dong(room, rng):
    _host(room)
    out = rng.randint(2, 70)
    _net(room, 'noi ngoai lab wan0 "203.0.113.$1/24"; noi ngoai khach eth0 203.0.113.90/24', str(out))
    _image(room, "trang", {"ung-dung": PAGE})
    port = rng.choice([3000, 5000, 8000])
    bad = rng.choice(["nghe", "cong", "ca-hai"])
    _conf(room, "trang", cong=f"8080:{80 if bad != 'nghe' else port}", bien=f"NGHE={'0.0.0.0' if bad == 'cong' else '127.0.0.1'} CONG={port}")
    room.run("hop len trang")
    return {"ngoai": f"203.0.113.{out}", "_cong": port}


def check_cong_dong(room, facts, shell):
    get = 'for i in 1 2 3 4 5; do ip netns exec khach curl -s -m 2 "http://$1:8080/" && break; sleep 0.3; done'
    if _sh(room, get, facts["ngoai"]) != "trang quan":
        raise Miss(f"Từ máy khách, http://{facts['ngoai']}:8080 vẫn chưa ra trang.")
    _up(room, "trang")
    if _sh(room, get, facts["ngoai"]) != "trang quan":
        raise Miss("Bây giờ thì được, nhưng dựng lại container là hỏng như cũ: chỗ sửa chưa nằm trong cấu hình.")


NOTE = "#!/bin/bash\ntrap 'exit 0' TERM\nmkdir -p /data\nn=0\nwhile true; do n=$((n + 1)); echo \"lượt $HOSTNAME $RANDOM\" >> /data/so.txt; sleep 0.5; done\n"


def setup_mat_du_lieu(room, rng):
    _host(room)
    _image(room, "so-tay", {"ung-dung": NOTE})
    _conf(room, "so-tay")
    room.run("hop len so-tay; sleep 1.5")
    pid = _one(room, "so-tay")
    old = [f"đơn quan trọng {rng.randrange(10**8)}" for _ in range(3)]
    room.run('printf "%s\\n" "$2" "$3" "$4" >> "/proc/$1/root/data/so.txt"', pid, *old)
    return {"_cu": old}


def check_mat_du_lieu(room, facts, shell):
    def lines():
        return room.read("/srv/so-tay/so.txt").splitlines() if room.exists("/srv/so-tay/so.txt") else []

    if not _one(room, "so-tay"):
        raise Miss("Container so-tay không chạy.")
    missing = [line for line in facts["_cu"] if line not in lines()]
    if missing:
        raise Miss(f"/srv/so-tay/so.txt thiếu {len(missing)} trong 3 dòng quan trọng đã có trong container. Nếu bạn đã dựng lại container trước khi chép thì chúng mất rồi: gõ redo.")
    before = len(lines())
    time.sleep(1.5)
    if len(lines()) <= before:
        raise Miss("Container đang chạy nhưng không ghi vào /srv/so-tay.")
    _up(room, "so-tay")
    time.sleep(1.2)
    if len(lines()) <= before or any(line not in lines() for line in facts["_cu"]):
        raise Miss("Dựng lại container thì dữ liệu không còn nối tiếp.")


CASH = "#!/bin/perl\n$| = 1; $SIG{TERM} = sub { print \"đã ghi sổ\\n\"; exit 0 }; print \"mở quầy\\n\"; sleep 1 while 1;\n"
WRAP = ["#!/bin/bash\necho \"khởi động\"\n/bin/ung-dung\n", "#!/bin/bash\nexport NGON_NGU=vi\necho \"khởi động\"\n/bin/ung-dung\necho \"kết thúc\"\n", "#!/bin/bash\necho \"khởi động\"\n/bin/ung-dung &\nwait\n"]


def setup_dung_cham(room, rng):
    _host(room)
    _image(room, "thu-ngan", {"ung-dung": CASH, "khoi-dong": rng.choice(WRAP)})
    _conf(room, "thu-ngan", lenh="/bin/khoi-dong")
    room.run("hop len thu-ngan")
    return {}


def check_dung_cham(room, facts, shell):
    if room.read("/srv/anh/thu-ngan/bin/ung-dung") != CASH:
        raise Miss("Ứng dụng đã bị sửa. Chỗ cần sửa là cách khởi động nó.")
    _up(room, "thu-ngan")
    time.sleep(0.5)
    room.run("journalctl --rotate; journalctl --vacuum-time=1s > /dev/null 2>&1; true")
    began = time.monotonic()
    said = room.run("hop tat thu-ngan 2>&1")
    took = time.monotonic() - began
    log = room.run("journalctl --sync; journalctl -o cat --no-pager --since -20s | grep 'đã ghi sổ' || true")
    room.run("hop len thu-ngan")
    if "giết hẳn" in said or took > 2.5:
        raise Miss(f"Thử sudo hop tat thu-ngan thì mất {took:.1f} giây: SIGTERM vẫn chưa tới được ứng dụng.")
    if "đã ghi sổ" not in log:
        raise Miss("Container dừng nhanh, nhưng ứng dụng không kịp ghi sổ.")
