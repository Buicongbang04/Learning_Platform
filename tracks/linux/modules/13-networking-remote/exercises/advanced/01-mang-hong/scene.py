import json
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


DNS = r"""#!/usr/bin/python3
import json, socket, struct, sys
names = json.loads(sys.argv[2])
server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind((sys.argv[1], 53))
while True:
    data, peer = server.recvfrom(4096)
    labels, at = [], 12
    while data[at]:
        labels.append(data[at + 1 : at + 1 + data[at]].decode()); at += data[at] + 1
    kind, name = struct.unpack(">H", data[at + 1 : at + 3])[0], ".".join(labels).lower()
    found = names.get(name)
    answer = b"\xc0\x0c" + struct.pack(">HHIH", 1, 1, 60, 4) + socket.inet_aton(found) if found and kind == 1 else b""
    flags = 0x8580 if found else 0x8583
    server.sendto(data[:2] + struct.pack(">HHHHH", flags, 1, bool(answer), 0, 0) + data[12 : at + 5] + answer, peer)
"""


def _dns(room, machine, address, names):
    """Máy chủ DNS nhỏ trong một máy giả lập; names: {tên: địa chỉ}."""
    room.put({"/usr/local/lib/dns-nho": DNS}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=dns-noi-bo -p NetworkNamespacePath="/run/netns/$1" /usr/local/lib/dns-nho "$2" "$3"', machine, address, json.dumps(names))
    room.run('for i in $(seq 50); do dig +short +time=1 +tries=1 @"$1" thu.nghiem > /dev/null && exit; sleep 0.1; done; exit 1', address)


WEB = r"""#!/usr/bin/python3
import http.server, sys
class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write((sys.argv[3] + "\n").encode())
    def log_message(self, *_): pass
http.server.HTTPServer((sys.argv[1], int(sys.argv[2])), Page).serve_forever()
"""


def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _serve(room, machine, text):
    room.put({"/usr/local/lib/web-nho": WEB}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit="web-$1" -p NetworkNamespacePath="/run/netns/$1" /usr/local/lib/web-nho 0.0.0.0 8000 "$2"; for i in $(seq 50); do ip netns exec "$1" curl -s 127.0.0.1:8000 > /dev/null && exit; sleep 0.1; done; exit 1', machine, text)


def _ping(room, address):
    return _sh(room, 'ping -c 2 -i 0.2 -W 1 "$1" > /dev/null 2>&1 && echo thong', address) == "thong"


def _site(room, rng):
    """lab và kho cùng mạng, router cong ở giữa, web ở mạng xa."""
    near, far = f"10.{rng.randint(20, 90)}.{rng.randint(1, 250)}", f"10.{rng.randint(100, 200)}.{rng.randint(1, 250)}"
    me, gate, kho, names, web = rng.sample(range(10, 120), 5)
    script = """
    noi gan lab lan0 "$1.$3/24"; noi gan cong eth0 "$1.$4/24"; noi gan kho eth0 "$1.$5/24"; noi gan ten eth0 "$1.$6/24"; noi xa cong eth1 "$2.1/24"; noi xa web eth0 "$2.$7/24"
    ip route add default via "$1.$4"; for n in kho ten; do ip -n $n route add default via "$1.$4"; done; ip -n web route add default via "$2.1"; ip netns exec cong sysctl -qw net.ipv4.ip_forward=1
    """
    _net(room, script, near, far, *(str(host) for host in (me, gate, kho, names, web)))
    return {"me": f"{near}.{me}", "cong": f"{near}.{gate}", "kho": f"{near}.{kho}", "dns": f"{near}.{names}", "web": f"{far}.{web}", "_gan": near, "_xa": far}


def setup_tang_duoi(room, rng):
    at = _site(room, rng)
    me, gate, near = at["me"], at["cong"], at["_gan"]
    other = near.rsplit(".", 1)[0] + "." + str((int(near.rsplit(".", 1)[1]) + 1) % 256)
    host = me.rsplit(".", 1)[1]
    faults = {
        "tat": ("ip link set lan0 down", f"sudo ip link set lan0 up; sudo ip route replace default via {gate}"),
        "mang": (f"ip addr flush dev lan0; ip addr add {other}.{host}/24 dev lan0; ip route add default via {gate} dev lan0 onlink", f"sudo ip addr flush dev lan0; sudo ip addr add {me}/24 dev lan0; sudo ip route replace default via {gate}"),
        "mat-na": (f"ip addr flush dev lan0; ip addr add {me}/32 dev lan0; ip route add default via {gate} dev lan0 onlink", f"sudo ip addr flush dev lan0; sudo ip addr add {me}/24 dev lan0; sudo ip route replace default via {gate}"),
        "khong-duong": ("ip route del default", f"sudo ip route add default via {gate}"),
        "sai-cong": (f"ip route replace default via {at['kho']}", f"sudo ip route replace default via {gate}"),
        "duong-la": (f"ip route add {at['_xa']}.0/24 via {at['kho']}", f"sudo ip route del {at['_xa']}.0/24"),
        "chan-ra": (f"nft add table inet loc; nft 'add chain inet loc ra {{ type filter hook output priority 0; }}'; nft add rule inet loc ra ip daddr {at['_xa']}.0/24 drop", "sudo nft flush chain inet loc ra"),
    }
    room.run("ip netns exec kho sysctl -qw net.ipv4.ip_forward=0 net.ipv4.conf.all.send_redirects=0")
    name = rng.choice(list(faults))
    room.run(faults[name][0])
    return at | {"_loi": name, "_sua": faults[name][1]}


def check_tang_duoi(room, facts, shell):
    found = _sh(room, "ip -4 -o address show dev lan0 | awk '{print $4}'").split()
    if found != [facts["me"] + "/24"]:
        raise Miss(f"Địa chỉ của lan0 đang là {', '.join(found) or 'không có'}, khác thiết kế.")
    if not _ping(room, facts["web"]):
        raise Miss(f"Vẫn chưa ping được {facts['web']}.")
    routes = _sh(room, "ip route show default").splitlines()
    if len(routes) != 1 or f"via {facts['cong']} " not in routes[0] + " ":
        raise Miss(f"Ping được rồi, nhưng đường mặc định đang là: {' / '.join(route.strip() for route in routes) or 'không có'}.")
    if f"via {facts['cong']} " not in _sh(room, 'ip route get "$1"', facts["web"]):
        raise Miss(f"Gói tin tới {facts['web']} chưa đi qua gateway của thiết kế.")


def setup_tang_ten(room, rng):
    at = _site(room, rng)
    name = f"{rng.choice(['web', 'quan', 'dat-ban', 'thuc-don'])}.quan.lab"
    _dns(room, "ten", at["dns"], {name: at["web"], "kho.quan.lab": at["kho"]})
    token = f"Trang cua quan {rng.randrange(10**8)}"
    _serve(room, "web", token)
    right, dead = f"resolvectl dns lan0 {at['dns']}", f"{at['_gan']}.{rng.randint(200, 250)}"
    faults = {
        "hosts": (f"{right}; echo '{at['kho']} {name}' >> /etc/hosts", f"sudo sed -i '/{name}/d' /etc/hosts"),
        "dns-chet": (f"resolvectl dns lan0 {dead}", f"sudo {right}"),
        "khong-dns": ("true", f"sudo {right}"),
        "resolv": (f"{right}; rm /etc/resolv.conf; echo 'nameserver {dead}' > /etc/resolv.conf", f"echo 'nameserver {at['dns']}' | sudo tee /etc/resolv.conf"),
        "nsswitch": (f"{right}; sed -i 's/^hosts:.*/hosts: files/' /etc/nsswitch.conf", "sudo sed -i 's/^hosts:.*/hosts: files dns/' /etc/nsswitch.conf"),
    }
    fault = rng.choice(list(faults))
    room.run(faults[fault][0])
    return at | {"ten": name, "_dung": token, "_loi": fault, "_sua": faults[fault][1]}


def check_tang_ten(room, facts, shell):
    out = _sh(room, 'curl -s -m 8 "http://$1:8000/"', facts["ten"])
    if out != facts["_dung"]:
        raise Miss(f"curl http://{facts['ten']}:8000 vẫn chưa ra trang của quán.")
    hosts = [line.split("#")[0].split() for line in room.read("/etc/hosts").splitlines()]
    if any(facts["ten"] in row for row in hosts):
        raise Miss("Trang đã mở được, nhưng nhờ một dòng trong /etc/hosts chứ không nhờ DNS: lần sau địa chỉ đổi là lại hỏng.")
    if facts["kho"] not in _sh(room, "timeout 8 getent hosts kho.quan.lab"):
        raise Miss("Tên này đã dùng được, nhưng tên khác mà DNS biết, như kho.quan.lab, thì chưa.")


UNIT = "[Unit]\nDescription=Trang của quán\n\n[Service]\nEnvironmentFile=/etc/trang-quan.env\nExecStart=/usr/local/lib/web-nho $DIA_CHI $CONG 'Trang cua quan'\n\n[Install]\nWantedBy=multi-user.target\n"


def setup_tang_cong(room, rng):
    at = _site(room, rng)
    fault = rng.choice(["dung", "chi-trong-may", "sai-cong", "tuong-lua"])
    room.put({"/usr/local/lib/web-nho": WEB}, owner="root", mode=0o755)
    room.put({"/etc/trang-quan.env": f"DIA_CHI={'127.0.0.1' if fault == 'chi-trong-may' else '0.0.0.0'}\nCONG={8008 if fault == 'sai-cong' else 8000}\n", "/etc/systemd/system/trang-quan.service": UNIT}, owner="root")
    opened = "22, 8080" if fault == "tuong-lua" else "22, 8000"
    room.put({"/run/luat": f"""flush ruleset
table inet loc {{
    chain vao {{
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        ip protocol icmp accept
        tcp dport {{ {opened} }} accept
    }}
}}
"""}, owner="root")
    room.run("nft -f /run/luat; systemctl daemon-reload; systemctl enable -q trang-quan" + ("" if fault == "dung" else "; systemctl start trang-quan; sleep 0.3"))
    return at | {"_loi": fault}


def check_tang_cong(room, facts, shell):
    out = _sh(room, 'ip netns exec kho curl -s -m 3 "http://$1:8000/"', facts["me"])
    if out != "Trang cua quan":
        raise Miss(f"Từ máy kho, http://{facts['me']}:8000 vẫn chưa mở được.")
    if _sh(room, "systemctl is-active trang-quan") != "active":
        raise Miss("Trang mở được, nhưng không phải do dịch vụ trang-quan phục vụ.")
    said = _sh(room, 'ip netns exec kho nc -vz -w 1 "$1" 5432 2>&1', facts["me"])
    if "timed out" not in said:
        raise Miss("Tường lửa không còn chặn những cổng khác nữa.")


def setup_mat_o_dau(room, rng):
    head = f"10.{rng.randint(20, 90)}"
    count, dead = 4, rng.randint(1, 3)
    host = [rng.randint(2, 250) for _ in range(count + 1)]
    lines = [f'noi m0 lab lan0 "{head}.0.{host[0] % 200 + 2}/24"', f'noi m0 r1 trai "{head}.0.1/24"', f"ip route add default via {head}.0.1"]
    for n in range(1, count + 1):
        right = f"r{n + 1}" if n < count else "dich"
        lines += [f"noi m{n} r{n} phai {head}.{n}.1/24", f"noi m{n} {right} trai {head}.{n}.{host[n]}/24", f"ip netns exec r{n} sysctl -qw net.ipv4.ip_forward=1", f"ip -n {right} route add default via {head}.{n}.1"]
        lines += [f"ip -n r{n} route add {head}.{far}.0/24 via {head}.{n}.{host[n]}" for far in range(n + 1, count + 1)]
    answer = f"{head}.0.1" if dead == 1 else f"{head}.{dead - 1}.{host[dead - 1]}"
    target = f"{head}.{count}.{host[count]}"
    _net(room, "\n".join(lines))
    if not _ping(room, target):
        raise RuntimeError("chuỗi router không thông trước khi làm hỏng")
    lost = f"r{dead + 1}"
    room.run(f"ip netns exec {lost} nft 'add table inet x; add chain inet x a {{ type filter hook prerouting priority -300; }}; add rule inet x a iifname trai drop'")
    return {"dich": target, "_dung": answer}


def check_mat_o_dau(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


CALL = r"""#!/usr/bin/python3
import socket, sys, time
while True:
    for port in sys.argv[2:]:
        s = socket.socket(); s.settimeout(0.5)
        try: s.connect((sys.argv[1], int(port)))
        except OSError: pass
        s.close()
    time.sleep(1)
"""


def setup_nghe_goi_tin(room, rng):
    at = _site(room, rng)
    port, noise = rng.sample(range(2000, 9999), 2)
    room.put({"/usr/local/lib/goi": CALL}, owner="root", mode=0o755)
    who, other = rng.sample(["kho", "ten", "web"], 2)
    room.run('systemd-run -q --collect --unit=goi-1 -p NetworkNamespacePath="/run/netns/$1" /usr/local/lib/goi "$3" "$4"; systemd-run -q --collect --unit=goi-2 -p NetworkNamespacePath="/run/netns/$2" /usr/local/lib/goi "$3" "$5"', who, other, at["me"], str(port), str(noise))
    return {"cong": port, "_dung": at["dns" if who == "ten" else who]}


def check_nghe_goi_tin(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
