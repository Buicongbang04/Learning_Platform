import re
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


MACHINE = r"""
may() {  # tên [cổng-ssh]: một máy có cây tệp riêng, chạy sshd
    dir="/run/may/$1"; mkdir -p "$dir/tren" "$dir/tam" "$dir/goc"
    mount -t overlay overlay -o "lowerdir=/,upperdir=$dir/tren,workdir=$dir/tam" "$dir/goc"
    rm -rf "$dir/goc/home/hoc" "$dir"/goc/etc/ssh/ssh_host_*; cp -r /etc/skel "$dir/goc/home/hoc"; chown -R hoc: "$dir/goc/home/hoc"; chmod 700 "$dir/goc/home/hoc"
    echo "$1" > "$dir/goc/etc/hostname"; printf '127.0.0.1 localhost\n127.0.1.1 %s\n' "$1" > "$dir/goc/etc/hosts"
    sed -i '/^__lab_state()/,$d' "$dir/goc/etc/bash.bashrc"
    for word in task check hint redo skip quit; do echo "$word() { echo 'Bạn đang ở máy $1. Gõ exit để về máy lab trước.'; }"; done >> "$dir/goc/etc/bash.bashrc"
    ssh-keygen -q -t ed25519 -N "" -f "$dir/goc/etc/ssh/ssh_host_ed25519_key"
    mkdir -p "$dir/goc/run/sshd" "$dir/goc/dev" "$dir/goc/proc"
    systemd-run -q --collect --unit="may-$1" -p NetworkNamespacePath="/run/netns/$1" unshare -u -m -p -f --kill-child bash -c 'hostname "$1"; mount --rbind /dev "$2/dev"; mount -t proc proc "$2/proc"; exec chroot "$2" /usr/sbin/sshd -D -p "$3" -o PasswordAuthentication=yes' bash "$1" "$dir/goc" "${2:-22}"
    for i in $(seq 100); do ip netns exec "$1" ssh-keyscan -p "${2:-22}" 127.0.0.1 2> /dev/null | grep -q ed25519 && return; sleep 0.05; done; return 1
}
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


def _show(room, unit, field):
    return _sh(room, 'systemctl show -p "$2" --value -- "$1"', unit, field)


def _listing(room, folder):
    """{đường dẫn: (quyền, chủ, giờ sửa, md5)} của mọi tệp thường bên trong."""
    script = 'cd "$1" 2> /dev/null && find . -type f -printf "%P\\t%m\\t%u:%g\\t%Ts\\t" -exec sh -c \'md5sum < "$1"\' sh {} \\; || true'
    return {row.split("\t")[0]: tuple(row.split("\t")[1:4]) + (row.split("\t")[4][:32],) for row in room.run(script, folder).splitlines() if row.count("\t") == 4}


WRITE = """#!/usr/bin/python3
import time
try: n = int(open('/var/lib/ghi-don/so').read())
except (OSError, ValueError): n = 0
f = open('/srv/don-hang/hom-nay.log', 'a')
while True:
    n += 1; f.write(f'đơn {n}\\n'); f.flush()
    with open('/var/lib/ghi-don/so', 'w') as so: so.write(str(n))
    time.sleep(0.3)
"""


def setup_don_nha(room, rng):
    room.run("useradd -r -s /usr/sbin/nologin donhang; mkdir -p /srv/don-hang")
    names = [f"{year}/{month:02}/{kind}.csv" for year in (2025, 2026) for month in rng.sample(range(1, 13), 4) for kind in ("ban", "tra lai")] + [".cau-hinh"]
    room.put({f"/srv/don-hang/{name}": "".join(f"{rng.randrange(10**6)};{rng.randrange(900)}\n" for _ in range(40)) for name in names}, owner="root")
    room.put({"/usr/local/bin/ghi-don": WRITE}, owner="root", mode=0o755)
    room.put({"/etc/systemd/system/ghi-don.service": "[Unit]\nDescription=Ghi đơn\nRequiresMountsFor=/srv/don-hang\n\n[Service]\nUser=donhang\nStateDirectory=ghi-don\nExecStart=/usr/local/bin/ghi-don\nRestart=on-failure\nRestartSec=1\n\n[Install]\nWantedBy=multi-user.target\n"}, owner="root")
    script = """
    head -c 60M /dev/urandom > /srv/don-hang/2025/anh.bin; chown -R donhang: /srv/don-hang; chmod 750 /srv/don-hang; chmod 600 /srv/don-hang/.cau-hinh; chown root: /srv/don-hang/2025/anh.bin
    cd /srv/don-hang; find . -type f | sort | while IFS= read -r f; do touch -d "2026-0$((RANDOM % 8 + 1))-1$((RANDOM % 10)) 08:30" "$f"; done
    systemctl daemon-reload; systemctl enable -q --now ghi-don; sleep 0.7
    """
    room.run(script)
    return {"_goc": _listing(room, "/srv/don-hang"), "_quyen": _sh(room, "stat -c '%a %U:%G' /srv/don-hang"), "_dung": int(_sh(room, "sync; df --output=used -BM / | tail -1").rstrip("M"))}


def check_don_nha(room, facts, shell):
    source = _sh(room, "findmnt -rno SOURCE -M /srv/don-hang")
    if not source or "vdb" not in _sh(room, 'lsblk -snro NAME "$1"', source).split() and not source.startswith("/dev/vdb"):
        raise Miss("/srv/don-hang chưa nằm trên đĩa mới.")
    got, want = _listing(room, "/srv/don-hang"), dict(facts["_goc"])
    want.pop("hom-nay.log")
    if missing := sorted(set(want) - set(got)):
        raise Miss(f"/srv/don-hang thiếu {len(missing)} tệp, ví dụ {missing[0]}.")
    if "hom-nay.log" not in got:
        raise Miss("/srv/don-hang thiếu hom-nay.log.")
    numbers = {int(line.split()[1]) for line in room.read("/srv/don-hang/hom-nay.log").splitlines() if line.startswith("đơn ") and line.split()[1].isdigit()}
    lost = set(range(1, max(numbers, default=1) + 1)) - numbers
    if lost:
        raise Miss(f"hom-nay.log mất {len(lost)} dòng: ghi-don vẫn ghi vào chỗ cũ trong lúc bạn chép, hoặc tệp đã bị làm rỗng.")
    for name, (mode, owner, when, digest) in want.items():
        if got[name][3] != digest:
            raise Miss(f"Nội dung của {name} đã khác lúc đầu.")
        if got[name][:2] != (mode, owner):
            raise Miss(f"{name} đang là {got[name][1]}, quyền {got[name][0]}; lúc đầu là {owner}, quyền {mode}.")
        if got[name][2] != when:
            raise Miss(f"Giờ sửa của {name} đã khác lúc đầu.")
    if _sh(room, "stat -c '%a %U:%G' /srv/don-hang") != facts["_quyen"]:
        raise Miss(f"Bản thân thư mục /srv/don-hang đang là {_sh(room, 'stat -c "%a %U:%G" /srv/don-hang')}, lúc đầu là {facts['_quyen']}.")
    if _show(room, "ghi-don", "ActiveState") != "active":
        raise Miss("Dịch vụ ghi-don chưa chạy lại.")
    if _show(room, "ghi-don", "UnitFileState") != "enabled":
        raise Miss("ghi-don sẽ không tự chạy khi khởi động máy, trong khi lúc đầu thì có.")
    size = _sh(room, "stat -c %s /srv/don-hang/hom-nay.log")
    time.sleep(1.5)
    if _sh(room, "stat -c %s /srv/don-hang/hom-nay.log") == size:
        raise Miss("ghi-don đang chạy nhưng không ghi vào đĩa mới: nó vẫn giữ tệp ở chỗ cũ.")
    hidden = _sh(room, "unshare -m bash -c 'umount -l /srv/don-hang; du -sm /srv/don-hang | cut -f1'")
    if int(hidden or 0) > 5:
        raise Miss(f"Bên dưới điểm gắn vẫn còn {hidden} MB của bản cũ trên ổ hệ thống.")
    if copies := _sh(room, "find / -xdev -name anh.bin -size +50M"):
        raise Miss(f"Bản cũ vẫn chiếm chỗ trên ổ hệ thống: {copies.splitlines()[0]}")
    used = int(_sh(room, "sync; df --output=used -BM / | tail -1").rstrip("M"))
    if used > facts["_dung"] - 40:
        raise Miss(f"Ổ hệ thống đang dùng {used} MB, lúc đầu là {facts['_dung']} MB: bản cũ vẫn còn ở đâu đó.")
    rows = [line.split() for line in room.read("/etc/fstab").splitlines() if line.strip() and not line.lstrip().startswith("#")]
    rows = [row for row in rows if len(row) > 2 and row[1].rstrip("/") == "/srv/don-hang"]
    if len(rows) != 1:
        raise Miss(f"/etc/fstab có {len(rows)} dòng cho /srv/don-hang.")
    if rows[0][0].startswith("/dev/vd"):
        raise Miss(f"/etc/fstab gọi đĩa bằng tên {rows[0][0]}, tên này có thể đổi.")
    out = room.run("systemctl daemon-reload; unshare -m bash -c 'umount -l /srv/don-hang; mount -a 2>&1; findmnt -rno SOURCE -M /srv/don-hang || true'")
    if out.strip() != source:
        raise Miss(f"Thử gắn lại theo /etc/fstab như lúc khởi động thì không được: {out.strip()[:200]}")


LOG = """#!/usr/bin/python3
import os, time
f = open('/var/log/quan/thu-ngan.log', 'a')
while True:
    try: f.write(f'thu {time.time():.1f}\\n'); f.flush()
    except OSError: pass
    time.sleep(0.5)
"""


def setup_log_day(room, rng):
    room.put({"/usr/local/bin/thu-ngan": LOG}, owner="root", mode=0o755)
    room.put({"/etc/systemd/system/thu-ngan.service": "[Unit]\nDescription=Thu ngân\n\n[Service]\nExecStart=/usr/local/bin/thu-ngan\n\n[Install]\nWantedBy=multi-user.target\n"}, owner="root")
    script = """
    truncate -s 160M /var/lib/log-quan.img; mkfs.ext4 -q -m 0 /var/lib/log-quan.img; mkdir -p /var/log/quan; mount -o loop /var/lib/log-quan.img /var/log/quan
    for n in 1 2 3; do head -c 900K /dev/urandom | base64 > /var/log/quan/thu-ngan.log.$n; done; echo "lần cuối dọn: $1" > /var/log/quan/ghi-chu.txt
    systemctl daemon-reload; systemctl enable -q --now thu-ngan; sleep 0.4; head -c 300M /dev/zero >> /var/log/quan/thu-ngan.log 2> /dev/null; rm /var/log/quan/thu-ngan.log; touch /var/log/quan/thu-ngan.log
    """
    room.run(script + "true", f"{rng.randint(1, 28)}/3")
    return {"_goc": {name: row[3] for name, row in _listing(room, "/var/log/quan").items() if name != "thu-ngan.log"}}


def check_log_day(room, facts, shell):
    got = _listing(room, "/var/log/quan")
    for name, digest in facts["_goc"].items():
        if name not in got or got[name][3] != digest:
            raise Miss(f"/var/log/quan/{name} đã mất hoặc bị đổi. Gõ redo để làm lại.")
    if not _sh(room, "findmnt -rno SOURCE -M /var/log/quan"):
        raise Miss("/var/log/quan không còn được gắn.")
    used = int(_sh(room, "df --output=pcent /var/log/quan | tail -1").rstrip("%") or 100)
    if used > 30:
        raise Miss(f"/var/log/quan vẫn đang dùng {used}%.")
    if _show(room, "thu-ngan", "ActiveState") != "active":
        raise Miss("Dịch vụ thu-ngan không chạy.")
    size = _sh(room, "stat -c %s /var/log/quan/thu-ngan.log")
    time.sleep(1.3)
    if _sh(room, "stat -c %s /var/log/quan/thu-ngan.log") == size:
        raise Miss("Đã có chỗ trống, nhưng thu-ngan vẫn ghi vào tệp đã bị xoá: thu-ngan.log không có dòng mới.")


def setup_khoa_ssh(room, rng):
    name = rng.choice(["10-cu.conf", "05-quan.conf", "00-tam.conf"])
    room.put({f"/etc/ssh/sshd_config.d/{name}": "PasswordAuthentication yes\nPermitRootLogin yes\n"}, owner="root")
    script = """
    useradd -m -s /bin/bash giao; echo 'giao:giao123' | chpasswd
    for k in khoa-giao khoa-root; do ssh-keygen -q -t ed25519 -N "" -C "$k" -f /root/$k; done
    mkdir -p -m 700 /root/.ssh; cp /root/khoa-root.pub /root/.ssh/authorized_keys; cp /root/khoa-giao.pub ~hoc/giao.pub; chown hoc: ~hoc/giao.pub; systemctl enable -q --now ssh
    """
    room.run(script)
    return {}


def _enter(room, user, key):
    return _sh(room, 'ssh -i "$2" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=4 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "$1@127.0.0.1" "echo vao-duoc" 2>&1 < /dev/null | tail -1', user, key)


def check_khoa_ssh(room, facts, shell):
    if _show(room, "ssh", "ActiveState") != "active":
        raise Miss("Dịch vụ ssh không chạy.")
    if (said := _enter(room, "giao", "/root/khoa-giao")) != "vao-duoc":
        raise Miss(f"giao chưa vào được bằng khoá của mình: {said}")
    if _enter(room, "root", "/root/khoa-root") == "vao-duoc":
        raise Miss("root vẫn vào được qua SSH.")
    for user in ("giao", "root", "hoc"):
        said = _enter(room, user, "/khong-co")
        if "password" in said or "keyboard" in said:
            raise Miss(f"SSH đang chạy vẫn nhận mật khẩu: {said}")
    if "invalid" in _sh(room, "sshd -t 2>&1 && echo tot || echo invalid"):
        raise Miss("Cấu hình của sshd có lỗi: lần khởi động sau nó sẽ không lên.")
    live = _enter(room, "root", "/khong-co")
    for user in ("giao", "root"):
        rows = dict(line.split(None, 1) for line in _sh(room, 'sshd -T -C "user=$1,host=x,addr=127.0.0.1"', user).splitlines() if " " in line)
        if rows.get("passwordauthentication") != "no" or rows.get("kbdinteractiveauthentication") != "no" or rows.get("permitrootlogin") != "no" and user == "root" and "root" not in rows.get("denyusers", ""):
            allowed = rows.get("allowusers", "")
            if rows.get("passwordauthentication") == "no" and "kbdinteractive" not in live and (not allowed or "root" in allowed.split()):
                raise Miss(f"Cấu hình vẫn cho root vào bằng khoá: PermitRootLogin đang là {rows.get('permitrootlogin')}.")
            if rows.get("passwordauthentication") != "no" or rows.get("kbdinteractiveauthentication") != "no":
                raise Miss("sshd đang chạy đúng, nhưng tệp cấu hình thì chưa: khởi động lại là mở ra như cũ.")
    if _show(room, "ssh", "UnitFileState") != "enabled":
        raise Miss("ssh sẽ không tự chạy khi khởi động máy.")


def setup_tuong_lua(room, rng):
    lan, wan = f"10.{rng.randint(20, 90)}.{rng.randint(1, 250)}", "203.0.113"
    a, b, c, d, e = rng.sample(range(10, 250), 5)
    script = """
    noi trong lab lan0 "$1.$3/24"; noi trong kho eth0 "$1.$4/24"; noi trong quay eth0 "$1.$5/24"; noi ngoai lab wan0 "$2.$6/24"; noi ngoai khach eth0 "$2.$7/24"
    nft flush ruleset
    """
    _net(room, script, lan, wan, *(str(host) for host in (a, b, c, d, e)))
    room.put({"/usr/local/lib/nghe": LISTEN}, owner="root", mode=0o755)
    ports = [22, 80, 443, 5432, 6379]
    room.run('systemd-run -q --collect --unit=cac-dich-vu /usr/local/lib/nghe "$@"; systemd-run -q --collect --unit=nghe-khach -p NetworkNamespacePath=/run/netns/khach /usr/local/lib/nghe 0.0.0.0:8000; for i in $(seq 50); do [ "$(ss -Htln | grep -c "0.0.0.0:")" -ge 5 ] && exit; sleep 0.1; done; exit 1', *(f"0.0.0.0:{port}" for port in ports))
    return {"mang": f"{lan}.0/24", "kho": f"{lan}.{b}", "_lan": f"{lan}.{a}", "_wan": f"{wan}.{d}", "_khach": f"{wan}.{e}"}


def _open_v6(room):
    """Máy khach có vào được một cổng mới mở của máy này qua IPv6 không."""
    script = """
    systemd-run -q --unit=cong-moi /usr/local/lib/nghe ":::7000"; for i in $(seq 50); do ss -Htln | grep -q ":7000 " && break; sleep 0.1; done
    a=$(ip -6 -o addr show dev wan0 scope link | awk '{print $4}' | cut -d/ -f1); ip netns exec khach nc -z -w 1 "$a%eth0" 7000 && echo mo; systemctl stop cong-moi
    """
    return room.run(script + "true").strip() == "mo"


def _walls(room, facts, when):
    if _open_v6(room):
        raise Miss(f"{when}: qua IPv6, máy khach vẫn vào được một cổng không nằm trong danh sách.")
    opened = {"kho": {22, 80, 443, 5432}, "quay": {22, 80, 443}, "khach": {80, 443}}
    for machine, want in opened.items():
        address = facts["_wan" if machine == "khach" else "_lan"]
        got = room.run('m=$1; a=$2; for p in 22 80 443 5432 6379; do (ip netns exec "$m" nc -z -w 1 "$a" $p && echo $p) & done; wait', machine, address).split()
        for port in sorted({int(p) for p in got} ^ want):
            raise Miss(f"{when}: từ máy {machine}, cổng {port} {'không vào được' if port in want else 'vẫn vào được'}.")
        if _sh(room, 'ip netns exec "$1" ping -c 1 -W 1 "$2" > /dev/null && echo thong', machine, address) != "thong":
            raise Miss(f"{when}: máy {machine} không ping được máy này.")
    if _sh(room, 'nc -z -w 2 "$1" 8000 && echo mo', facts["_khach"]) != "mo":
        raise Miss(f"{when}: máy này gọi ra ngoài thì không nhận được trả lời.")
    if _sh(room, "nc -z -w 2 127.0.0.1 6379 && echo mo") != "mo":
        raise Miss(f"{when}: chương trình trên máy này không nối được tới 127.0.0.1.")


def check_tuong_lua(room, facts, shell):
    _walls(room, facts, "Luật đang chạy")
    if _show(room, "nftables", "UnitFileState") != "enabled":
        raise Miss("Luật đang chạy đã đúng, nhưng dịch vụ nftables sẽ không nạp lại chúng khi khởi động máy.")
    room.run("nft list ruleset > /run/dang-chay; nft flush ruleset; systemctl restart nftables || true")
    try:
        _walls(room, facts, "Sau khi nạp lại như lúc khởi động")
    finally:
        room.run("nft flush ruleset; nft -f /run/dang-chay")


def setup_ban_sao(room, rng):
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, kho = (f"{head}.{host}" for host in rng.sample(range(10, 250), 2))
    room.run("useradd -m -s /bin/bash giao")
    room.run(NET + MACHINE + 'noi lan lab lan0 "$1/24"; noi lan kho eth0 "$2/24"; may kho 2222', me, kho)
    names = [f"{folder}/{name}.pdf" for folder in ("2025", "2026/quy 1", "2026/quy 2") for name in ("a-01", "b 02", ".nhap", "c-03")]
    files = {name: f"hoá đơn {rng.randrange(10**9)}\n" for name in names}
    far = "/run/may/kho/goc/srv/ban-sao"
    rng.shuffle(names)
    room.put({f"/srv/hoa-don/{name}": text for name, text in files.items()}, owner="root")
    room.put({f"{far}/{name}": files[name] for name in names[:4]} | {f"{far}/{names[4]}": "bản hỏng\n", f"{far}/2024/cu.pdf": "x\n", f"{far}/2026/tam.tmp": "x\n"}, owner="root")
    script = """
    cd /srv/hoa-don; find . -type f | sort | while IFS= read -r f; do touch -d "2026-0$((RANDOM % 8 + 1))-1$((RANDOM % 10)) 09:15" "$f"; done; chmod 640 2025/*; chown -R hoc: /srv/hoa-don
    mkdir -p -m 700 ~hoc/.ssh; ssh-keygen -q -t ed25519 -N "" -f ~hoc/.ssh/khoa-kho; chown -R hoc: ~hoc/.ssh
    k=/run/may/kho/goc; mkdir -m 700 $k/home/giao/.ssh; cp ~hoc/.ssh/khoa-kho.pub $k/home/giao/.ssh/authorized_keys; chroot $k chown -R giao: /home/giao/.ssh /srv/ban-sao
    """
    room.run(script)
    return {"dia_chi": kho, "_goc": _listing(room, "/srv/hoa-don")}


def check_ban_sao(room, facts, shell):
    want = facts["_goc"]
    if _listing(room, "/srv/hoa-don") != want:
        raise Miss("/srv/hoa-don trên máy này đã bị thay đổi. Gõ redo để làm lại.")
    got = _listing(room, "/run/may/kho/goc/srv/ban-sao")
    if missing := sorted(set(want) - set(got)):
        raise Miss(f"/srv/ban-sao trên kho còn thiếu {len(missing)} tệp, ví dụ {missing[0]}.")
    if extra := sorted(set(got) - set(want)):
        raise Miss(f"/srv/ban-sao trên kho có {len(extra)} tệp thừa, ví dụ {extra[0]}.")
    for name in sorted(want):
        for index, what in ((3, "Nội dung"), (0, "Quyền"), (2, "Giờ sửa")):
            if got[name][index] != want[name][index]:
                raise Miss(f"{what} của {name} trên kho khác bản gốc.")
