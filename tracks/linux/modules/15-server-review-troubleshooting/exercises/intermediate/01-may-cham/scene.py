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


def _show(room, unit, field):
    return _sh(room, 'systemctl show -p "$2" --value -- "$1"', unit, field)


def _program(room, name, body):
    room.put({f"/usr/local/bin/{name}": f"#!/usr/bin/python3 -u\n{body}\n"}, owner="root", mode=0o755)


def _unit(room, name, lines="", start=True):
    room.put({f"/etc/systemd/system/{name}.service": f"[Unit]\nDescription={name}\nStartLimitIntervalSec=0\n\n[Service]\nExecStart=/usr/local/bin/{name}\n{lines}\n[Install]\nWantedBy=multi-user.target\n"}, owner="root")
    room.run('systemctl daemon-reload; systemctl enable -q "$1"' + ('; systemctl start "$1" || true' if start else ""), name)


def _steady(room, name, seconds=3.0):
    """Dịch vụ đang chạy và vẫn là tiến trình đó sau `seconds` giây."""
    if _show(room, name, "ActiveState") != "active":
        raise Miss(f"{name} không chạy, trạng thái đang là {_show(room, name, 'ActiveState')}.")
    pid = _show(room, name, "MainPID")
    time.sleep(seconds)
    if _show(room, name, "MainPID") != pid or _show(room, name, "ActiveState") != "active":
        raise Miss(f"{name} chạy được một lúc rồi lại chết.")
    return pid


def setup_bi_giet(room, rng):
    _program(room, "anh-nho", "import time\nkho = []\nfor _ in range(12): kho.append(bytearray(b'x' * 10**7)); time.sleep(0.1)\nprint('sẵn sàng')\nwhile True: time.sleep(60)")
    limit = rng.choice([40, 60, 80])
    room.put({"/etc/systemd/system/anh-nho.service.d/gioi-han.conf": f"[Service]\nMemoryMax={limit}M\nMemorySwapMax=0\n"}, owner="root")
    _unit(room, "anh-nho", "Restart=on-failure\nRestartSec=3\n")
    time.sleep(1.5)
    return {"_mb": limit}


def check_bi_giet(room, facts, shell):
    if _show(room, "anh-nho", "NeedDaemonReload") == "yes":
        raise Miss("Tệp cấu hình đã sửa nhưng systemd vẫn đang dùng bản cũ.")
    _steady(room, "anh-nho", 4)
    if "sẵn sàng" not in _sh(room, "journalctl _SYSTEMD_INVOCATION_ID=$(systemctl show -p InvocationID --value anh-nho) -o cat --no-pager"):
        raise Miss("anh-nho đang chạy nhưng chưa bao giờ sẵn sàng.")
    room.run("systemctl restart anh-nho")
    _steady(room, "anh-nho", 4)


def setup_het_tep(room, rng):
    _program(room, "nhan-anh", "import sys, time\ntry:\n    kho = [open('/etc/hostname') for _ in range(500)]\nexcept OSError as loi:\n    sys.exit(f'dừng: {loi.strerror}')\nprint('đã mở 500 tệp')\nwhile True: time.sleep(60)")
    where, text = rng.choice([("/etc/systemd/system/nhan-anh.service.d/an-toan.conf", "[Service]\nLimitNOFILE=128\n"), ("/etc/systemd/system.conf.d/chung.conf", "[Manager]\nDefaultLimitNOFILE=128\n")])
    room.put({where: text}, owner="root")
    room.run("systemctl daemon-reexec; systemctl daemon-reload")
    _unit(room, "nhan-anh")
    time.sleep(0.5)
    return {}


def check_het_tep(room, facts, shell):
    if _show(room, "nhan-anh", "NeedDaemonReload") == "yes":
        raise Miss("Tệp cấu hình đã sửa nhưng systemd vẫn đang dùng bản cũ.")
    _steady(room, "nhan-anh", 1)
    if "/run/systemd/" in _show(room, "nhan-anh", "DropInPaths"):
        raise Miss("Chỗ sửa đang nằm trong /run, khởi động lại máy là mất.")
    room.run("systemctl restart nhan-anh")
    _steady(room, "nhan-anh", 1.5)
    if _show(room, "nhan-anh", "UnitFileState") != "enabled":
        raise Miss("nhan-anh sẽ không tự chạy khi khởi động máy.")


def setup_dia_ban(room, rng):
    _program(room, "ghi-so", "import os, sys, time\nn, tep = int(sys.argv[1]), sys.argv[2]\nf = open(tep, 'wb')\nwhile True:\n    f.seek(0); f.write(os.urandom(n)); f.flush(); os.fsync(f.fileno()); time.sleep(0.25)")
    sizes = [2_000_000, 200_000, 60_000, 20_000]
    rng.shuffle(sizes)
    for index, size in enumerate(sizes):
        room.run('systemd-run -q --collect --unit="so-$1" /usr/local/bin/ghi-so "$2" "/var/tmp/so-$1"', str(index), str(size))
    time.sleep(0.5)
    return {"_dung": _show(room, f"so-{sizes.index(max(sizes))}", "MainPID")}


def check_dia_ban(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_bi_ham(room, rng):
    _program(room, "tinh-gia", "import http.server, time\nclass T(http.server.BaseHTTPRequestHandler):\n    def do_GET(self):\n        dau = time.process_time(); n = 0\n        while time.process_time() - dau < 0.15: n += 1\n        self.send_response(200); self.end_headers(); self.wfile.write(b'gia 45000\\n')\n    def log_message(self, *_): pass\nhttp.server.HTTPServer(('127.0.0.1', 7000), T).serve_forever()")
    room.put({"/etc/systemd/system/tinh-gia.service.d/tiet-kiem.conf": f"[Service]\nCPUQuota={rng.choice([3, 4, 5])}%\n"}, owner="root")
    _unit(room, "tinh-gia")
    return {}


def check_bi_ham(room, facts, shell):
    if _show(room, "tinh-gia", "ActiveState") != "active":
        raise Miss("tinh-gia không chạy.")
    for turn in ("", "Sau khi khởi động lại dịch vụ, "):
        out = _sh(room, "for i in $(seq 30); do curl -s -o /dev/null http://127.0.0.1:7000 && break; sleep 0.2; done; curl -s -m 20 -w ' %{time_total}' http://127.0.0.1:7000")
        if not out.startswith("gia 45000"):
            raise Miss(f"{turn}http://127.0.0.1:7000 không trả lời.".capitalize())
        if float(out.split()[-1]) > 0.8:
            raise Miss(f"{turn}http://127.0.0.1:7000 vẫn mất {float(out.split()[-1]):.1f} giây.".capitalize())
        room.run("systemctl daemon-reload; systemctl restart tinh-gia")


def setup_dang_cho(room, rng):
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, far = rng.sample(range(10, 250), 2)
    port, open_port = rng.choice([3306, 5432, 6379, 5672]), 8088
    script = """
    noi lan lab lan0 "$1.$2/24"; noi lan xa eth0 "$1.$3/24"; ip netns exec xa nft "add table inet x; add chain inet x a { type filter hook input priority 0; }; add rule inet x a tcp dport $4 drop"
    systemd-run -q --collect --unit=nghe-xa -p NetworkNamespacePath=/run/netns/xa nc -lk 8088
    """
    _net(room, script, head, str(me), str(far), str(port))
    _program(room, "doi-soat", f"import socket, time\nprint('bat dau')\nkhac = socket.create_connection(('{head}.{far}', {open_port}))\nwhile True:\n    s = socket.socket()\n    try: s.connect(('{head}.{far}', {port}))\n    except OSError: time.sleep(1)")
    room.run("chmod 700 /usr/local/bin/doi-soat; for i in $(seq 50); do ip netns exec xa ss -Htln | grep -q 8088 && break; sleep 0.1; done")
    _unit(room, "doi-soat")
    time.sleep(0.5)
    return {"_dung": f"{head}.{far}:{port}"}


def check_dang_cho(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
