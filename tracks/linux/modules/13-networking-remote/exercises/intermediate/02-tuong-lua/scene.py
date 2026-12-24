import re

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


LISTEN = r"""#!/usr/bin/python3
import socket, sys, time
for place in sys.argv[1:]:
    host, port = place.rsplit(":", 1)
    s = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if ":" in host: s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
    s.bind((host, int(port))); s.listen(); globals()[place] = s
while True: time.sleep(1000)
"""


def _place(room, rng, *ports):
    """lab có lan0 và wan0; kho ở mạng trong, khach và khach2 ở ngoài; mọi cổng trong `ports` đều có chương trình nghe."""
    lan, wan = f"10.{rng.randint(20, 90)}.{rng.randint(1, 250)}", f"203.0.113"
    a, b, c, d, e = rng.sample(range(10, 250), 5)
    script = """
    noi trong lab lan0 "$1.$3/24"; noi trong kho eth0 "$1.$4/24"; noi ngoai lab wan0 "$2.$5/24"; noi ngoai khach eth0 "$2.$6/24"; noi ngoai khach2 eth0 "$2.$7/24"
    nft flush ruleset
    """
    _net(room, script, lan, wan, *(str(host) for host in (a, b, c, d, e)))
    room.put({"/usr/local/lib/nghe": LISTEN}, owner="root", mode=0o755)
    room.run('systemd-run -q --collect --unit=cac-dich-vu /usr/local/lib/nghe "$@"; systemd-run -q --collect --unit=nghe-kho -p NetworkNamespacePath=/run/netns/kho /usr/local/lib/nghe 0.0.0.0:8000; for i in $(seq 50); do [ "$(ss -Htln | grep -c "0.0.0.0:")" -ge $# ] && exit; sleep 0.1; done; exit 1', *(f"0.0.0.0:{port}" for port in ports))
    return {"lan": f"{lan}.{a}", "wan": f"{wan}.{c}", "mang": f"{lan}.0/24", "kho": f"{lan}.{b}", "khach": f"{wan}.{d}", "khach2": f"{wan}.{e}"}


def _open(room, machine, address, port):
    return room.run('ip netns exec "$1" nc -z -w 1 "$2" "$3" && echo mo || true', machine, address, str(port)).strip() == "mo"


def _load(room, body):
    room.put({"/run/luat": f"flush ruleset\ntable inet loc {{\n{body}\n}}\n"}, owner="root")
    room.run("nft -f /run/luat")


def setup_doc_luat(room, rng):
    ports = sorted(rng.sample([22, 25, 80, 443, 3000, 5432, 6379, 8080, 8443, 9000, 9100], 8))
    at = _place(room, rng, *ports)
    inside, web, blocked, also, silent = rng.sample(ports, 5)
    low = [port for port in ports if port not in (inside, web, blocked, also, silent)]
    body = f"""
    chain vao {{
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        ip saddr {at['mang']} accept
        tcp dport {inside} iifname "lan0" accept
        tcp dport {blocked} drop
        tcp dport {{ {web}, {blocked} }} accept
        iifname "wan0" tcp dport {also} accept
        tcp dport {silent} reject
        tcp dport {low[0]}-{low[1]} accept
    }}"""
    _load(room, body)
    room.put({"cong.txt": "".join(f"{port}\n" for port in ports)})
    return {"_dung": "".join(f"{port}\n" for port in ports if _open(room, "khach", at["wan"], port))}


def check_doc_luat(room, facts, shell):
    expect_text(room, "ds.txt", facts["_dung"])


def setup_mo_cong(room, rng):
    port, other = rng.sample([3000, 5000, 8080, 8443, 9000, 9100], 2)
    at = _place(room, rng, 22, 80, 5432, port, other)
    last = rng.choice(["reject", "counter drop"])
    _load(room, f"""
    chain vao {{
        type filter hook input priority 0; policy accept;
        ct state established,related accept
        iif "lo" accept
        ip saddr {at['mang']} tcp dport 22 accept
        tcp dport 80 accept
        {last}
    }}""")
    return {"cong": port, "_khac": other, "_at": at}


def _expect(room, at, table):
    """table: các dòng (máy gọi, địa chỉ, cổng, có vào được không)."""
    for machine, address, port, want in table:
        if _open(room, machine, address, port) != want:
            raise Miss(f"Thử từ máy {machine}: cổng {port} {'không vào được' if want else 'vẫn vào được'}.")


def check_mo_cong(room, facts, shell):
    at = facts["_at"]
    _expect(room, at, [("khach", at["wan"], facts["cong"], True), ("kho", at["lan"], facts["cong"], True), ("khach", at["wan"], 80, True), ("kho", at["lan"], 22, True)])
    _expect(room, at, [("khach", at["wan"], 22, False), ("khach", at["wan"], 5432, False), ("kho", at["lan"], facts["_khac"], False)])


def setup_chan_may(room, rng):
    at = _place(room, rng, 22, 80, 443)
    _load(room, f"""
    chain vao {{
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        icmp type echo-request accept
        ip saddr {at['mang']} accept
        tcp dport {{ 80, 443 }} accept
    }}""")
    return {"xau": at["khach2"], "_at": at}


def _pings(room, machine, address):
    return room.run('ip netns exec "$1" ping -c 1 -W 1 "$2" > /dev/null && echo thong || true', machine, address).strip() == "thong"


def check_chan_may(room, facts, shell):
    at = facts["_at"]
    _expect(room, at, [("khach2", at["wan"], 80, False), ("khach2", at["wan"], 443, False), ("khach", at["wan"], 80, True), ("khach", at["wan"], 443, True), ("kho", at["lan"], 22, True), ("khach", at["wan"], 22, False)])
    if _pings(room, "khach2", at["wan"]):
        raise Miss(f"{facts['xau']} không vào được các cổng, nhưng vẫn ping được: chưa phải mọi gói tin.")
    if not _pings(room, "khach", at["wan"]):
        raise Miss("Máy khach không còn ping được máy này.")


def setup_tu_dau(room, rng):
    at = _place(room, rng, 22, 80, 5432, 6379)
    return {"mang": at["mang"], "_at": at}


def check_tu_dau(room, facts, shell):
    at = facts["_at"]
    _expect(room, at, [("kho", at["lan"], 22, True), ("khach", at["wan"], 22, False), ("kho", at["lan"], 80, True), ("khach", at["wan"], 80, True), ("kho", at["lan"], 5432, False), ("khach", at["wan"], 5432, False), ("khach", at["wan"], 6379, False)])
    extra = next(port for port in range(7000, 7100) if port not in (22, 80))
    room.run('systemd-run -q --unit=cong-moi /usr/local/lib/nghe "0.0.0.0:$1" ":::$1"; for i in $(seq 50); do ss -Htln | grep -q ":$1 " && exit; sleep 0.1; done', str(extra))
    link = room.run("ip -6 -o addr show dev wan0 scope link | awk '{print $4}' | cut -d/ -f1").strip()
    seen4 = _open(room, "khach", at["wan"], extra)
    seen6 = _open(room, "khach", f"{link}%eth0", extra)
    room.run("systemctl stop cong-moi")
    if seen4:
        raise Miss(f"Thử mở một dịch vụ mới ở cổng {extra} thì máy khach vào được ngay: luật chưa chặn hết phần còn lại.")
    if seen6:
        raise Miss(f"Qua IPv6, máy khach vẫn vào được cổng {extra}: luật mới chỉ xét IPv4.")
    for machine, address in (("kho", at["lan"]), ("khach", at["wan"])):
        if not _pings(room, machine, address):
            raise Miss(f"Máy {machine} không ping được máy này.")
    if room.run('nc -z -w 2 "$1" 8000 && echo mo || true', at["kho"]).strip() != "mo":
        raise Miss("Từ máy này gọi sang cổng 8000 của kho thì không được: gói trả lời bị chặn ở lối vào.")
    if room.run("nc -z -w 2 127.0.0.1 5432 && echo mo || true").strip() != "mo":
        raise Miss("Chương trình trên máy này không nối được tới 127.0.0.1:5432 nữa.")


def setup_giu_luat(room, rng):
    at = _place(room, rng, 22, 80, 5432)
    port = rng.choice([3000, 8080, 9000])
    _load(room, f"""
    set cam {{ type ipv4_addr; elements = {{ {at['khach2']} }} }}
    chain vao {{
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        ip saddr @cam drop
        ip saddr {at['mang']} tcp dport 22 accept
        tcp dport {{ 80, {port} }} accept
    }}""")
    return {"_goc": _rules(room)}


def _rules(room):
    return re.sub(r"counter packets \d+ bytes \d+", "counter", room.run("nft list ruleset"))


def check_giu_luat(room, facts, shell):
    if _rules(room) != facts["_goc"]:
        raise Miss("Bộ luật đang chạy đã khác lúc đầu. Gõ redo để làm lại.")
    if room.run("systemctl is-enabled nftables 2> /dev/null || true").strip() != "enabled":
        raise Miss("Dịch vụ nftables sẽ không tự chạy khi khởi động máy.")
    said = room.run("nft flush ruleset; systemctl restart nftables 2>&1; systemctl is-active nftables || true")
    after = _rules(room)
    room.put({"/run/goc": "flush ruleset\n" + facts["_goc"]}, owner="root")
    room.run("nft -f /run/goc")
    if not said.strip().endswith("active") or "inactive" in said or "failed" in said:
        raise Miss("Thử khởi động dịch vụ nftables thì nó báo lỗi: xem systemctl status nftables.")
    if after != facts["_goc"]:
        raise Miss("Thử nạp lại như lúc khởi động thì bộ luật không giống bộ đang chạy." if after.strip() else "Thử nạp lại như lúc khởi động thì không có luật nào.")
