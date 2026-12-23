import json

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
LISTEN = r"""#!/usr/bin/python3
import socket, sys, time
for place in sys.argv[1:]:
    host, port = place.rsplit(":", 1)
    s = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if ":" in host: s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
    s.bind((host, int(port))); s.listen(); globals()[place] = s
while True: time.sleep(1000)
"""


def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _resolve(room, name):
    return _sh(room, "getent ahostsv4 \"$1\" | awk '{print $1}' | sort -u", name).split()


def _lan(room, rng):
    """Máy lab, máy kho và máy chủ tên cùng một mạng; trả về phần đầu địa chỉ và ba địa chỉ."""
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, kho, names = (f"{head}.{host}" for host in rng.sample(range(10, 250), 3))
    _net(room, 'noi lan lab lan0 "$1/24"; noi lan kho eth0 "$2/24"; noi lan ten eth0 "$3/24"', me, kho, names)
    return head, me, kho, names


def _name(rng):
    return rng.choice(["kho", "web", "in-an", "sao-luu", "bep"]) + ".quan.lab"


def _keep(room):
    return [line.split() for line in room.read("/etc/hosts").splitlines() if line.strip() and not line.startswith("#")]


def setup_dat_ten(room, rng):
    head, me, kho, names = _lan(room, rng)
    room.run('echo "$1 may-in.quan.lab may-in" >> /etc/hosts', f"{head}.251")
    return {"ten": _name(rng), "dich": kho, "_in": f"{head}.251"}


def check_dat_ten(room, facts, shell):
    for name, address in (("localhost", "127.0.0.1"), ("lab", "127.0.1.1"), ("may-in", facts["_in"]), ("may-in.quan.lab", facts["_in"])):
        if address not in _resolve(room, name):
            raise Miss(f"Tên {name} không còn trỏ về {address} như trước.")
    found = _resolve(room, facts["ten"])
    if found != [facts["dich"]]:
        raise Miss(f"Tên {facts['ten']} đang ra {', '.join(found)}." if found else f"Máy vẫn chưa hiểu tên {facts['ten']}.")


def setup_hoi_dns(room, rng):
    head, me, kho, names = _lan(room, rng)
    name = _name(rng)
    _dns(room, "ten", names, {name: kho, "quan.lab": names})
    room.run('echo "$1 $2" >> /etc/hosts', f"{head}.252", name)
    return {"dns": names, "ten": name, "_dung": kho}


def check_hoi_dns(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_dat_dns(room, rng):
    head, me, kho, names = _lan(room, rng)
    name = _name(rng)
    _dns(room, "ten", names, {name: kho, "tap-hoa.quan.lab": f"{head}.7"})
    return {"dns": names, "ten": name, "_dung": kho, "_khac": f"{head}.7"}


def check_dat_dns(room, facts, shell):
    if _resolve(room, facts["ten"]) != [facts["_dung"]]:
        raise Miss(f"getent hosts {facts['ten']} chưa ra kết quả của máy chủ DNS.")
    if _resolve(room, "tap-hoa.quan.lab") != [facts["_khac"]]:
        raise Miss(f"Tên {facts['ten']} đã dùng được, nhưng các tên khác mà máy chủ DNS biết thì chưa.")


def setup_ten_sai(room, rng):
    head, me, kho, names = _lan(room, rng)
    old, name = f"{head}.253", _name(rng)
    short = name.split(".")[0]
    _net(room, 'noi lan cu eth0 "$1/24"', old)
    _dns(room, "ten", names, {name: kho, "tap-hoa.quan.lab": f"{head}.7"})
    room.put({"/usr/local/lib/web-nho": WEB}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=web-moi -p NetworkNamespacePath=/run/netns/kho /usr/local/lib/web-nho 0.0.0.0 8000 "trang moi"; systemd-run -q --collect --unit=web-cu -p NetworkNamespacePath=/run/netns/cu /usr/local/lib/web-nho 0.0.0.0 8000 "trang cu"')
    row = rng.choice([f"{old} {name}", f"{old}\t{short} {name}", f"{old} may-cu.quan.lab {name}"])
    room.run('resolvectl dns lan0 "$1"; { echo "$2 may-in.quan.lab may-in"; echo "$3"; echo "$4 may-chieu.quan.lab"; } >> /etc/hosts', names, f"{head}.251", row, f"{head}.250")
    keep = {"may-in": f"{head}.251", "may-in.quan.lab": f"{head}.251", "may-chieu.quan.lab": f"{head}.250", "localhost": "127.0.0.1"}
    if "may-cu" in row:
        keep["may-cu.quan.lab"] = old
    return {"ten": name, "_dung": kho, "_giu": keep}


def check_ten_sai(room, facts, shell):
    for name, address in facts["_giu"].items():
        if address not in _resolve(room, name):
            raise Miss(f"Tên {name} không còn trỏ về {address} như trước.")
    if any(facts["ten"] in row[1:] and row[0] != facts["_dung"] for row in _keep(room)) or _resolve(room, facts["ten"]) != [facts["_dung"]]:
        raise Miss(f"Trên máy này, {facts['ten']} vẫn chưa trỏ về cùng chỗ với DNS.")
    if any(facts["ten"] in row[1:] for row in _keep(room)):
        raise Miss(f"{facts['ten']} đã đúng địa chỉ, nhưng vẫn do /etc/hosts trả lời: lần sau DNS đổi, máy này lại sai.")


def setup_cong_ngoai(room, rng):
    head, me, kho, names = _lan(room, rng)
    room.run("mkdir -p /etc/systemd/resolved.conf.d; printf '[Resolve]\\nLLMNR=no\\n' > /etc/systemd/resolved.conf.d/lab.conf; systemctl restart systemd-resolved")
    ports = rng.sample(range(2000, 9999), 7)
    ports[0] = rng.choice([80, 443, 631])
    places = [f"0.0.0.0:{ports[0]}", f"{me}:{ports[1]}", f":::{ports[2]}", f"0.0.0.0:{ports[3]}", f":::{ports[3]}", f"127.0.0.1:{ports[4]}", f"::1:{ports[5]}", f"127.0.0.1:{ports[6]}", f"127.0.0.1:{ports[1]}"]
    room.put({"/usr/local/lib/nghe": LISTEN}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=nhieu-cong /usr/local/lib/nghe "$@"; for i in $(seq 50); do [ "$(ss -Htln | wc -l)" -ge 9 ] && exit; sleep 0.1; done; exit 1', *places)
    return {"_dung": "".join(f"{port}\n" for port in sorted(ports[:4]))}


def check_cong_ngoai(room, facts, shell):
    expect_text(room, "ds.txt", facts["_dung"])


def setup_ai_giu_cong(room, rng):
    port = rng.randint(3000, 8900)
    room.put({"/usr/local/lib/nghe": LISTEN}, owner="root", mode=0o755)
    names = rng.sample(["bao-cao", "dong-bo", "xem-kho", "gui-tin"], 3)
    places = [f"0.0.0.0:{port}", f"0.0.0.0:{port + 1}", f"0.0.0.0:{port + 10}"]
    for name, place in zip(names, places):
        room.run('cp /usr/local/lib/nghe "/usr/local/bin/$1"; systemd-run -q --collect --unit="$1" "/usr/local/bin/$1" "$2"', name, place)
    room.run('for i in $(seq 50); do [ "$(ss -Htln | grep -cE ":($1|$2|$3) ")" = 3 ] && exit; sleep 0.1; done; exit 1', *(place.split(":")[1] for place in places))
    pids = {name: _sh(room, 'systemctl show -p MainPID --value "$1"', name) for name in names}
    return {"cong": port, "_giu": {name: pids[name] for name in names[1:]}}


def check_ai_giu_cong(room, facts, shell):
    for name, pid in facts["_giu"].items():
        if _sh(room, 'cat "/proc/$1/comm"', pid)[:15] != name[:15]:
            raise Miss(f"Chương trình {name} (PID {pid}) đã bị dừng, mà nó không giữ cổng này.")
    if _sh(room, 'ss -Htln "sport = :$1"', str(facts["cong"])):
        raise Miss(f"Cổng {facts['cong']} vẫn có chương trình đang nghe.")


def setup_dong_hay_chan(room, rng):
    head, me, kho, names = _lan(room, rng)
    ports = rng.sample(range(2000, 9999), 3)
    room.put({"/usr/local/lib/nghe": LISTEN}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=nghe-kho -p NetworkNamespacePath=/run/netns/kho /usr/local/lib/nghe "0.0.0.0:$1" "0.0.0.0:$2"; ip netns exec kho nft "add table inet t; add chain inet t vao { type filter hook input priority 0; }; add rule inet t vao tcp dport $2 drop"; for i in $(seq 50); do nc -z -w 1 "$3" "$1" && exit; sleep 0.1; done; exit 1', str(ports[0]), str(ports[1]), kho)
    a, b, c = sorted(ports)
    return {"kho": kho, "a": a, "b": b, "c": c, "_dung": f"{ports[1]}\n"}


def check_dong_hay_chan(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])
