import ipaddress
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


def _addresses(room, card):
    return _sh(room, "ip -4 -o address show dev \"$1\" | awk '{print $4}'", card).split()


def _ping(room, address):
    return _sh(room, 'ping -c 2 -i 0.2 -W 1 "$1" > /dev/null 2>&1 && echo thong', address) == "thong"


def setup_doc_dia_chi(room, rng):
    x, y = rng.sample(range(10, 200), 2)
    cards = {"lan0": f"10.{x}.{rng.randrange(256)}.{rng.randint(2, 250)}/{rng.choice([20, 22, 23])}", "lan1": f"192.168.{y}.{rng.randint(2, 250)}/{rng.choice([25, 26, 27])}"}
    _net(room, 'noi a lab lan0 "$1"; noi b lab lan1 "$2"', *cards.values())
    card = rng.choice(list(cards))
    return {"card": card, "_dung": cards[card]}


def check_doc_dia_chi(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == facts["_dung"].split("/")[0]:
        raise Miss("Địa chỉ đúng, nhưng thiếu phần /n.")
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_cung_mang(room, rng):
    x, y = rng.randint(1, 200), rng.randrange(16, 200)
    n = rng.choice([22, 23, 26, 27])
    network = ipaddress.ip_interface(f"10.{x}.{y}.{rng.randint(5, 250)}/{n}").network
    size = network.num_addresses
    inside = [network[i] for i in rng.sample([i for i in range(2, size - 1) if n > 24 or 1 < i % 256 < 255], 5)]
    if n < 24:
        inside[1] = ipaddress.ip_address(int(network[0]) + (int(inside[0]) - int(network[0]) + 256) % size)
    me, near = inside[0], inside[1:]
    step = max(size, 256) if n < 24 else size
    base = int(network[0]) // 256 * 256
    if n < 24:
        far = [ipaddress.ip_address(int(network[0]) + shift * size + rng.randint(2, 250)) for shift in (-1, 1)]
        far += [ipaddress.ip_address(int(network[0]) + shift * step + 256 + rng.randint(2, 250)) for shift in (-2, 2)]
    else:
        others = [host for host in range(2, 254) if ipaddress.ip_address(base + host) not in network and (base + host) % size not in (0, size - 1)]
        far = [ipaddress.ip_address(base + host) for host in rng.sample(others, 4)]
    rows = [str(address) for address in near + far]
    rng.shuffle(rows)
    room.put({"ds.txt": "\n".join(rows) + "\n"})
    _net(room, 'noi lan lab lan0 "$1"; ip route add default via "$2"', f"{me}/{n}", str(network[1]))
    return {"_dung": "".join(f"{row}\n" for row in rows if ipaddress.ip_address(row) in network)}


def check_cung_mang(room, facts, shell):
    expect_text(room, "gan.txt", facts["_dung"])


def setup_duong_di(room, rng):
    x, a, b = rng.randint(20, 90), rng.randint(100, 180), rng.randint(1, 200)
    gates = [f"10.{x}.0.{host}" for host in rng.sample(range(1, 30), 4)]
    script = 'noi lan lab lan0 "$1"; ip route add default via "$2"; ip route add 10.0.0.0/8 via "$3"; ip route add "$6" via "$4"; ip route add "$7" via "$5"'
    _net(room, script, f"10.{x}.0.{rng.randint(50, 200)}/24", *gates, f"10.{a}.0.0/16", f"10.{a}.{b}.0/24")
    host = rng.randint(2, 250)
    targets = [f"172.{rng.randint(32, 200)}.{b}.{host}", f"10.{a - 5}.{b}.{host}", f"10.{a}.{b + 1}.{host}", f"10.{a}.{b}.{host}"]
    pick = rng.randrange(1, 4)
    return {"dich": targets[pick], "_dung": gates[pick]}


def check_duong_di(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def _lan(room, rng, up=True):
    """Mạng 10.x.y.0/24 có máy lab và máy kho; trả về phần đầu của địa chỉ."""
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, kho = rng.sample(range(10, 250), 2)
    _net(room, 'noi lan kho eth0 "$1"; noi lan lab lan0 $2; [ "$3" = 1 ] || ip link set lan0 down', f"{head}.{kho}/24", f"{head}.{me}/24" if up else "", "1" if up else "0")
    return head, f"{head}.{me}", f"{head}.{kho}"


def setup_dia_chi_mac(room, rng):
    head, me, kho = _lan(room, rng)
    other = next(f"{head}.{host}" for host in rng.sample(range(10, 250), 9) if f"{head}.{host}" not in (me, kho))
    _net(room, 'noi lan khac eth0 "$1/24"; ping -c 1 -W 1 "$1" > /dev/null', other)
    return {"kho": kho, "_dung": room.run("ip netns exec kho cat /sys/class/net/eth0/address").strip()}


def check_dia_chi_mac(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip().lower() == facts["_dung"]:
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_dat_dia_chi(room, rng):
    head, me, kho = _lan(room, rng, up=False)
    return {"dia_chi": me, "mang": f"{head}.0/24", "kho": kho}


def check_dat_dia_chi(room, facts, shell):
    if "UP" not in _sh(room, "ip -o link show lan0 | grep -o '<.*>'").strip("<>").split(","):
        raise Miss("Card lan0 vẫn đang tắt.")
    found = _addresses(room, "lan0")
    if facts["dia_chi"] not in [row.split("/")[0] for row in found]:
        raise Miss(f"lan0 chưa có địa chỉ {facts['dia_chi']}.")
    if found != [f"{facts['dia_chi']}/24"]:
        raise Miss(f"Địa chỉ của lan0 đang là {', '.join(found)}.")
    if not _ping(room, facts["kho"]):
        raise Miss(f"Vẫn chưa ping được {facts['kho']}.")


def setup_them_duong(room, rng):
    head = f"10.{rng.randint(20, 90)}.{rng.randint(1, 250)}"
    far = f"10.{rng.randint(100, 200)}.{rng.randint(1, 250)}"
    me, router = rng.sample(range(10, 250), 2)
    script = """
    noi lan lab lan0 "$1.$3/24"; noi lan cong eth0 "$1.1/24"; noi lan router eth0 "$1.$4/24"; noi xa router eth1 "$2.1/24"; noi xa web eth0 "$2.80/24"
    ip route add default via "$1.1"; ip -n web route add default via "$2.1"; ip netns exec router sysctl -qw net.ipv4.ip_forward=1
    """
    _net(room, script, head, far, str(me), str(router))
    return {"web": f"{far}.80", "mang": f"{far}.0/24", "router": f"{head}.{router}", "_cong": f"{head}.1", "_ngoai": f"10.{int(far.split('.')[1]) + 1}.7.7"}


def _via(room, address):
    words = _sh(room, 'ip route get "$1"', address).split()
    return words[words.index("via") + 1] if "via" in words else ""


def check_them_duong(room, facts, shell):
    if _via(room, "172.99.1.1") != facts["_cong"]:
        raise Miss(f"Đường mặc định không còn đi qua {facts['_cong']} nữa.")
    if _via(room, facts["web"]) != facts["router"]:
        raise Miss(f"Gói tin tới {facts['web']} chưa đi qua {facts['router']}.")
    if _via(room, facts["web"].removesuffix("80") + "200") != facts["router"]:
        raise Miss(f"Mới có đường tới riêng {facts['web']}, chưa phải cho cả mạng {facts['mang']}.")
    if _via(room, facts["_ngoai"]) != facts["_cong"]:
        raise Miss(f"Đường mới rộng hơn mạng {facts['mang']}: nó kéo theo cả {facts['_ngoai']}.")
    if not _ping(room, facts["web"]):
        raise Miss(f"Vẫn chưa ping được {facts['web']}.")


def setup_giu_lai(room, rng):
    head, me, kho = _lan(room, rng)
    _net(room, 'noi lan cong eth0 "$1/24"; ip route add default via "$1"', f"{head}.1")
    return {"dia_chi": me, "cong": f"{head}.1"}


def check_giu_lai(room, facts, shell):
    script = """
    ip address flush dev lan0; systemctl daemon-reload; networkctl reload; networkctl reconfigure lan0 2> /dev/null
    for i in $(seq 25); do ip -4 -o address show dev lan0 | grep -qF " $1/24 " && ip route show default | grep -q "via $2 dev lan0" && { echo du; exit; }; sleep 0.2; done
    """
    done = room.run(script, facts["dia_chi"], facts["cong"]).strip() == "du"
    if done and "/run/" not in _sh(room, "networkctl status lan0 --no-pager | grep 'Network File'"):
        return
    if done:
        raise Miss("Cấu hình đang nằm trong /run, thư mục này trống sạch sau mỗi lần khởi động.")
    found, route = _addresses(room, "lan0"), _sh(room, "ip route show default")
    room.run('ip address flush dev lan0; ip address add "$1/24" dev lan0; ip link set lan0 up; ip route replace default via "$2"', facts["dia_chi"], facts["cong"])
    if not found:
        raise Miss("Bộ chấm xoá địa chỉ của lan0 rồi cho systemd-networkd đặt lại, nhưng lan0 không nhận được địa chỉ nào.")
    if found != [facts["dia_chi"] + "/24"]:
        raise Miss(f"systemd-networkd đặt cho lan0 địa chỉ {', '.join(found)}.")
    raise Miss(f"Địa chỉ đã đúng. Đường mặc định do systemd-networkd đặt: {route or 'không có'}.")
