import struct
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


def _wtmp(room, moments):
    """Ghi thêm các lần khởi động (giây epoch) vào đầu wtmp, trước lần đang chạy."""
    rows = b"".join(struct.pack("<hxxi32s4s32s256shhiii4i20x", kind, 0, b"~", b"~~", name, b"6.1.0-54-cloud-amd64", 0, 0, 0, moment, 0, 0, 0, 0, 0) for start, stop in moments for kind, name, moment in ((2, b"reboot", start), (1, b"shutdown", stop)))
    room.put({"/run/cu": rows}, owner="root")
    room.run("cat /var/log/wtmp >> /run/cu; cat /run/cu > /var/log/wtmp")


def setup_khoi_dong_lai(room, rng):
    now = int(room.run("date +%s"))
    room.run("cp /var/log/wtmp /run/goc; : > /var/log/wtmp")
    hours = sorted(rng.sample(range(8, 160, 6), rng.randint(2, 6)) + rng.sample(range(190, 900, 20), rng.randint(3, 6)), reverse=True)
    _wtmp(room, [(now - hour * 3600, now - hour * 3600 + 5 * 3600) for hour in hours])
    room.run("utmpdump /run/goc 2> /dev/null | grep -E '~~ .*reboot' | tail -1 | utmpdump -r >> /var/log/wtmp 2> /dev/null")
    count = int(_sh(room, "last reboot -s -7days | grep -c '^reboot'"))
    if count != sum(hour < 168 for hour in hours) + 1:
        raise RuntimeError(f"wtmp dựng sai: {count}")
    return {"_dung": count}


def check_khoi_dong_lai(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_ram_con(room, rng):
    room.run("head -c 420M /dev/zero > /var/tmp/anh.img; sync; cat /var/tmp/anh.img > /dev/null")
    return {}


def check_ram_con(room, facts, shell):
    free, available = (int(value) for value in room.run("free -m | awk '/^Mem/ {print $4, $7}'").split())
    if not room.exists("tra-loi.txt"):
        raise Miss("Chưa có tra-loi.txt.")
    text = room.read("tra-loi.txt").strip()
    if not text.isdigit():
        raise Miss(f"tra-loi.txt đang ghi {text[:40]!r}, đề cần một số nguyên.")
    if abs(int(text) - available) > 80:
        raise Miss(f"Con số {text} không phải lượng RAM còn dùng được.")


def setup_ai_dang_vao(room, rng):
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, far = rng.sample(range(10, 250), 2)
    name = rng.choice(["thao", "quang", "khanh"])
    script = """
    noi lan lab lan0 "$1.$2/24"; noi lan xa eth0 "$1.$3/24"
    useradd -m -s /bin/bash "$4"; ssh-keygen -q -t ed25519 -N "" -f /root/k; mkdir -p -m 700 /home/$4/.ssh; cp /root/k.pub /home/$4/.ssh/authorized_keys; chown -R $4: /home/$4/.ssh; systemctl start ssh
    systemd-run -q --collect --unit=khach-xa -p NetworkNamespacePath=/run/netns/xa script -qc "ssh -tt -i /root/k -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $4@$1.$2 'sleep 100000'" /dev/null
    for i in $(seq 60); do who | grep -q "^$4 " && exit; sleep 0.1; done; exit 1
    """
    _net(room, script, head, str(me), str(far), name)
    return {"_dung": f"{name} {head}.{far}"}


def check_ai_dang_vao(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_chuong_trinh_la(room, rng):
    folder = rng.choice(["/var/tmp/.cache", "/tmp/.X11", "/dev/shm/.d", "/usr/local/share/.fonts"])
    fake = rng.choice(["[kworker/1:2]", "systemd-logind", "/usr/sbin/cron -f"])
    script = """
    systemctl start ssh; mkdir -p "$1"; cp /bin/nc.openbsd "$1/$2"
    systemd-run -q --collect --unit=dbus-helper bash -c 'exec -a "$1" "$2" -lk "$3"' bash "$3" "$1/$2" "$4"; for i in $(seq 50); do ss -Htln | grep -q ":$4 " && exit; sleep 0.1; done; exit 1
    """
    name = rng.choice(["upd", "kdev", "sess"])
    room.run(script, folder, name, fake, str(rng.randint(20000, 60000)))
    return {"_dung": f"{folder}/{name}"}


def check_chuong_trinh_la(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_vua_cai(room, rng):
    day = f"2026-12-{rng.randint(2, 20):02}"
    start = rng.randint(10 * 60, 20 * 60)
    pool = rng.sample(["nginx", "libssl3", "python3-requests", "tzdata", "curl", "libc6", "redis-server", "openssh-server"], 6)

    def stamp(minute, second=0, when=day):
        return f"{when} {minute // 60:02}:{minute % 60:02}:{second:02}"

    def version():
        return f"{rng.randint(1, 9)}.{rng.randint(0, 20)}.{rng.randint(0, 9)}-{rng.randint(1, 5)}"

    rows, answer = [], ""
    plan = [(start - rng.randint(5, 25), pool[0], "upgrade"), (start - rng.randint(45, 200), pool[1], "upgrade"), (start + rng.randint(5, 60), pool[2], "upgrade"), (start - rng.randint(3, 28), pool[3], "install"), (start - 300, pool[4], "upgrade")]
    for minute, name, action in plan:
        old, new = version(), version()
        rows += [f"{stamp(minute)} startup archives unpack", f"{stamp(minute, 1)} {action} {name}:amd64 {old if action == 'upgrade' else '<none>'} {new}", f"{stamp(minute, 2)} status unpacked {name}:amd64 {new}", f"{stamp(minute, 4)} status installed {name}:amd64 {new}"]
        if name == pool[0]:
            answer = f"{name} {old} {new}"
    other = f"2026-12-{int(day[-2:]) - 1:02}"
    rows += [f"{stamp(start - 10, 3, other)} upgrade {pool[5]}:amd64 {version()} {version()}"]
    room.put({"/run/dpkg": "\n".join(sorted(rows)) + "\n"}, owner="root")
    room.run("cat /run/dpkg >> /var/log/dpkg.log")
    return {"luc": f"{start // 60:02}:{start % 60:02}", "ngay": day, "_dung": answer}


def check_vua_cai(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_bao_cao(room, rng):
    names = sorted(rng.sample(["sao-luu", "gui-thu", "doi-soat", "in-tem", "dong-bo"], rng.randint(1, 3)))
    room.run("systemctl reset-failed")
    for name in names:
        room.run('printf "[Service]\\nType=oneshot\\nExecStart=/bin/false\\n" > "/etc/systemd/system/$1.service"; systemctl daemon-reload; systemctl start "$1" 2> /dev/null || true', name)
    host = rng.choice(["quan-01", "web-cu", "kho-hn"])
    room.run('hostnamectl set-hostname "$1"; echo "127.0.1.1 $1" >> /etc/hosts; head -c "$2M" /dev/urandom > /var/tmp/day', host, str(rng.randint(20, 400)))
    return {"_hong": names, "_ten": host}


def check_bao_cao(room, facts, shell):
    if not room.exists("kham.txt"):
        raise Miss("Chưa có kham.txt.")
    want = {"ten-may": facts["_ten"], "kernel": _sh(room, "uname -r"), "so-cpu": _sh(room, "nproc"), "ram-mb": _sh(room, "free -m | awk '/^Mem/ {print $2}'"), "dia-goc": _sh(room, "df --output=pcent / | tail -1"), "dich-vu-hong": " ".join(facts["_hong"])}
    lines = room.read("kham.txt").rstrip("\n").split("\n")
    if [line.split(":")[0] for line in lines] != list(want):
        raise Miss(f"kham.txt có {len(lines)} dòng, các nhãn: {', '.join(line.split(':')[0][:20] for line in lines)}.")
    for line in lines:
        name, _, value = line.partition(":")
        value = value.strip().replace(".service", "")
        if name == "dia-goc" and value.endswith("%") and value[:-1].isdigit() and abs(int(value[:-1]) - int(want[name][:-1])) <= 1:
            continue
        if value != want[name]:
            raise Miss(f"Dòng {name} chưa đúng: đang ghi {value!r}.")
