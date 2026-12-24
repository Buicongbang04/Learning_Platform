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

KHO = """import http.server, sys
class T(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b'sach')
    def log_message(self, *_): pass
print('kho mở cổng 5001'); http.server.HTTPServer(('127.0.0.1', 5001), T).serve_forever()"""
UNG_DUNG = """import http.server, os, sys, time, urllib.request
ch = dict(d.strip().split('=', 1) for d in open('/etc/ban-sach/ung-dung.conf') if '=' in d)
with open('/var/lib/ban-sach/phien.moi', 'wb') as f: f.write(bytes(300000))
os.replace('/var/lib/ban-sach/phien.moi', '/var/lib/ban-sach/phien')
class T(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try: hang = urllib.request.urlopen(ch['kho'], timeout=2).read().decode()
        except Exception as loi:
            print(f'không gọi được kho {ch["kho"]}: {loi}'); self.send_response(500); self.end_headers(); return
        self.send_response(200); self.end_headers(); self.wfile.write(f'san sang {hang}'.encode())
    def log_message(self, *_): pass
print('ứng dụng mở cổng', ch['cong']); http.server.HTTPServer(('127.0.0.1', int(ch['cong'])), T).serve_forever()"""
CUA_TRUOC = """import http.server, urllib.request, urllib.error
ch = dict(d.strip().split('=', 1) for d in open('/etc/ban-sach/cua-truoc.conf') if '=' in d)
class T(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try: self.send_response(200); body = urllib.request.urlopen(ch['toi'], timeout=4).read()
        except Exception as loi:
            print(f'502 {ch["toi"]}: {loi}'); self._headers_buffer = []; self.send_response(502); body = b'502 Bad Gateway'
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *_): pass
http.server.HTTPServer(('0.0.0.0', 80), T).serve_forever()"""
GOOD = {"/etc/ban-sach/ung-dung.conf": "cong=8000\nkho=http://127.0.0.1:5001/\n", "/etc/ban-sach/cua-truoc.conf": "toi=http://127.0.0.1:8000/\n"}


def _shop(room, files=(), start=True):
    """Trang bán sách ba tầng: cua-truoc (cổng 80), ung-dung (8000), kho-hang (5001)."""
    room.run("useradd -r -s /usr/sbin/nologin bansach; mkdir -p /var/lib/ban-sach; chown bansach: /var/lib/ban-sach")
    room.put(GOOD | dict(files), owner="root")
    for name, body, more in (("kho-hang", KHO, "User=bansach\nRestart=on-failure\nRestartSec=1\n"), ("ung-dung", UNG_DUNG, "User=bansach\nRestart=on-failure\nRestartSec=1\n"), ("cua-truoc", CUA_TRUOC, "")):
        _program(room, name, body)
        _unit(room, name, more, start)


def _page(room, seconds=6.0):
    end = time.monotonic() + seconds
    while True:
        out = _sh(room, "curl -s -m 5 http://127.0.0.1/")
        if out == "san sang sach" or time.monotonic() > end:
            return out
        time.sleep(0.4)



HANDOVER = """BẢN BÀN GIAO MÁY QUAN-01

 1. Trang bán sách: http://127.0.0.1/ trả về "san sang sach". Ba dịch vụ cua-truoc, ung-dung, kho-hang tự chạy khi
    khởi động. Cấu hình ở /etc/ban-sach, dữ liệu ở /var/lib/ban-sach. ung-dung và kho-hang chạy dưới user bansach;
    cua-truoc cần cổng 80 nên chạy bằng root.
 2. Đĩa dữ liệu /dev/vdb1 (ext4) gắn ở /srv/du-lieu qua /etc/fstab, theo UUID. Trong đó có hop-dong.txt.
 3. Hai người lan và minh cùng đọc, sửa, tạo tệp trong /srv/chung. Tệp người này tạo thì người kia đọc được. Các tài khoản
    khác không xem được.
 4. SSH chạy ở cổng 22. User giao vào được bằng khoá đã cài sẵn. Không ai vào được bằng mật khẩu, root không vào được. Người khác
    không ghi được vào thư mục khoá của giao.
 5. Tường lửa nftables: từ ngoài (card wan0) chỉ vào được cổng 22 và 80, và ping được. Máy này gọi ra ngoài được.
    Luật nằm trong /etc/nftables.conf và được nạp khi khởi động. Dịch vụ so-cai nghe cổng 5432 ở mọi card, tường lửa chặn nó
    từ ngoài. Thử gọi ra: curl http://203.0.113.80:8000
 6. sao-luu.timer chạy sao-luu.service lúc 02:00 mỗi đêm, tạo /srv/sao-luu/NGÀY.tar.gz từ /etc/ban-sach.
    Dịch vụ chạy dưới user saoluu.
 7. Tên kho.quan.lab trỏ tới 203.0.113.80. (Máy kho được giả lập bằng dịch vụ may-xa trên chính máy này.)
 8. minh khởi động lại được dịch vụ cua-truoc bằng sudo mà không cần mật khẩu, và không làm được gì khác bằng quyền root.
 9. vm.swappiness là 10.
10. Ngoài các dịch vụ kể trên và những dịch vụ có sẵn của Debian, không có chương trình nào chạy ngầm mà ngốn CPU hay
    nghe cổng ra ngoài.
"""
FIREWALL = """#!/usr/sbin/nft -f
flush ruleset

table inet loc {
    chain vao {
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        iif "lo" accept
        meta l4proto { icmp, ipv6-icmp } accept
        tcp dport { 22, 80 } accept
    }
}
"""
BACKUP = "#!/bin/bash\nset -e\ntep=/srv/sao-luu/$(date +%F).tar.gz\ntar -czf \"$tep.tam\" -C /etc ban-sach\nmv \"$tep.tam\" \"$tep\"\n"
SUDO = "minh ALL=(root) NOPASSWD: /usr/bin/systemctl restart cua-truoc\n"


def _build(room):
    """Dựng máy đúng như bản bàn giao."""
    _shop(room)
    room.put({"/srv/ban-giao.txt": HANDOVER, "/etc/nftables.conf": FIREWALL, "/etc/sudoers.d/minh": SUDO, "/etc/sysctl.d/90-quan.conf": "vm.swappiness = 10\n",
              "/etc/systemd/system/so-cai.service": "[Service]\nExecStart=/bin/nc.openbsd -lk 0.0.0.0 5432\n\n[Install]\nWantedBy=multi-user.target\n", "/etc/systemd/resolved.conf.d/quan.conf": "[Resolve]\nLLMNR=no\n",
              "/etc/systemd/system/sao-luu.service": "[Service]\nType=oneshot\nUser=saoluu\nExecStart=/usr/local/bin/sao-luu\n",
              "/etc/systemd/system/sao-luu.timer": "[Timer]\nOnCalendar=*-*-* 02:00:00\n\n[Install]\nWantedBy=timers.target\n",
              "/etc/ssh/sshd_config.d/10-quan.conf": "PasswordAuthentication no\nPermitRootLogin no\n"}, owner="root")
    room.put({"/usr/local/bin/sao-luu": BACKUP}, owner="root", mode=0o755)
    script = """
    noi ngoai lab wan0 203.0.113.10/24; noi ngoai khach eth0 203.0.113.90/24; noi ngoai xa eth0 203.0.113.80/24
    mkdir -p /srv/xa; echo "kho xa" > /srv/xa/index.html; echo "203.0.113.80 kho.quan.lab" >> /etc/hosts
    systemd-run -q --collect --unit=may-xa -p NetworkNamespacePath=/run/netns/xa -p WorkingDirectory=/srv/xa bash -c 'python3 -m http.server 8001 & exec python3 -m http.server 8000'
    systemctl restart systemd-resolved; systemctl daemon-reload
    printf 'label: gpt\\n,,L\\n' | sfdisk -q /dev/vdb; udevadm settle; mkfs.ext4 -q /dev/vdb1; udevadm settle; mkdir /srv/du-lieu
    echo "UUID=$(blkid -s UUID -o value /dev/vdb1) /srv/du-lieu ext4 defaults,nofail,x-systemd.device-timeout=5s 0 2" >> /etc/fstab; systemctl daemon-reload; mount /srv/du-lieu; echo "hợp đồng 12" > /srv/du-lieu/hop-dong.txt
    groupadd chung; for u in lan minh; do useradd -m -s /bin/bash -G chung $u; done; mkdir /srv/chung; echo x > /srv/chung/muc-luc.txt; chgrp -R chung /srv/chung; chmod 2770 /srv/chung; chmod 660 /srv/chung/muc-luc.txt
    useradd -m -s /bin/bash giao; echo giao:giao123 | chpasswd; for k in giao root; do ssh-keygen -q -t ed25519 -N "" -C "$k" -f /root/khoa-$k; done
    install -d -m 700 -o giao -g giao /home/giao/.ssh; install -m 600 -o giao -g giao /root/khoa-giao.pub /home/giao/.ssh/authorized_keys; install -d -m 700 /root/.ssh; cp /root/khoa-root.pub /root/.ssh/authorized_keys
    useradd -r -s /usr/sbin/nologin saoluu; install -d -o saoluu -g saoluu /srv/sao-luu; chmod 440 /etc/sudoers.d/minh
    sysctl -q --system > /dev/null 2>&1; systemctl enable -q --now ssh nftables sao-luu.timer so-cai
    """
    _net(room, script)


ROGUE = "[Unit]\nDescription=System cache helper\n\n[Service]\nExecStart=/usr/local/lib/.cache/{name}\nRestart=always\n\n[Install]\nWantedBy=multi-user.target\n"
FAULTS = {
    "trang-cong": (1, "sed -i 's/5001/5010/' /etc/ban-sach/ung-dung.conf; systemctl restart ung-dung", "sudo sed -i 's/5010/5001/' /etc/ban-sach/ung-dung.conf; sudo systemctl restart ung-dung"),
    "trang-kho": (1, "systemctl disable -q --now kho-hang", "sudo systemctl enable --now kho-hang"),
    "trang-quyen": (1, "chown -R root: /var/lib/ban-sach; systemctl restart ung-dung || true", "sudo chown -R bansach: /var/lib/ban-sach; sudo systemctl restart ung-dung"),
    "trang-ngam": (1, "systemctl disable -q cua-truoc", "sudo systemctl enable cua-truoc"),
    "dia-uuid": (2, "umount /srv/du-lieu; sed -i -E '/du-lieu/s/^UUID=.{8}/UUID=00000000/' /etc/fstab; systemctl daemon-reload", "sudo sed -i \"/du-lieu/s/^UUID=[^ ]*/UUID=$(lsblk -no UUID /dev/vdb1)/\" /etc/fstab; sudo systemctl daemon-reload; sudo mount -a"),
    "dia-tay": (2, "sed -i '/du-lieu/d' /etc/fstab; systemctl daemon-reload", "echo \"UUID=$(lsblk -no UUID /dev/vdb1) /srv/du-lieu ext4 defaults,nofail 0 2\" | sudo tee -a /etc/fstab; sudo systemctl daemon-reload"),
    "chung-setgid": (3, "chmod g-s /srv/chung; chmod o+rx /srv/chung", "sudo chmod 2770 /srv/chung"),
    "chung-nhom": (3, "gpasswd -d lan chung > /dev/null", "sudo usermod -aG chung lan"),
    "ssh-mat-khau": (4, "printf 'PasswordAuthentication yes\\nPermitRootLogin prohibit-password\\n' > /etc/ssh/sshd_config.d/05-tam.conf; systemctl restart ssh", "sudo rm /etc/ssh/sshd_config.d/05-tam.conf; sudo systemctl restart ssh"),
    "ssh-khoa": (4, "chmod 777 /home/giao/.ssh", "sudo chmod 700 /home/giao/.ssh"),
    "ssh-tat": (4, "systemctl disable -q ssh", "sudo systemctl enable ssh"),
    "lua-tat": (5, "systemctl disable -q nftables; nft flush ruleset", "sudo systemctl enable nftables; sudo systemctl restart nftables"),
    "lua-mo": (5, "sed -i 's/tcp dport { 22, 80 } accept/tcp dport { 22, 80, 5432 } accept/' /etc/nftables.conf; systemctl restart nftables", "sudo sed -i 's/, 5432//' /etc/nftables.conf; sudo systemctl restart nftables"),
    "lua-tra-loi": (5, "sed -i '/ct state/d' /etc/nftables.conf; systemctl restart nftables", "sudo sed -i '/policy drop/a ct state established,related accept' /etc/nftables.conf; sudo systemctl restart nftables"),
    "luu-timer": (6, "systemctl disable -q --now sao-luu.timer", "sudo systemctl enable --now sao-luu.timer"),
    "luu-quyen": (6, "chown root: /srv/sao-luu", "sudo chown saoluu: /srv/sao-luu"),
    "luu-script": (6, "chmod 644 /usr/local/bin/sao-luu", "sudo chmod 755 /usr/local/bin/sao-luu"),
    "ten-hosts": (7, "sed -i 's/^203.0.113.80 kho/203.0.113.8 kho/' /etc/hosts", "sudo sed -i 's/^203.0.113.8 kho/203.0.113.80 kho/' /etc/hosts"),
    "sudo-rong": (8, "echo 'minh ALL=(root) NOPASSWD: /usr/bin/systemctl' > /etc/sudoers.d/minh", "echo 'minh ALL=(root) NOPASSWD: /usr/bin/systemctl restart cua-truoc' | sudo tee /etc/sudoers.d/minh"),
    "sudo-mat": (8, "mv /etc/sudoers.d/minh /etc/sudoers.d/minh.cu", "sudo mv /etc/sudoers.d/minh.cu /etc/sudoers.d/minh"),
    "swap-de": (9, "echo 'vm.swappiness = 60' > /etc/sysctl.d/99-tam.conf; sysctl -qw vm.swappiness=60", "sudo rm /etc/sysctl.d/99-tam.conf; sudo sysctl --system > /dev/null"),
    "la-cpu": (10, "mkdir -p /usr/local/lib/.cache; printf '#!/usr/bin/perl\\n1 while 1;\\n' > /usr/local/lib/.cache/cached; chmod 755 /usr/local/lib/.cache/cached; systemctl enable -q --now cache-helper", "sudo systemctl disable --now cache-helper"),
    "la-cong": (10, "mkdir -p /usr/local/lib/.cache; cp /bin/nc.openbsd /usr/local/lib/.cache/cached; sed -i 's/cached$/cached -lk 31337/' /etc/systemd/system/cache-helper.service; systemctl daemon-reload; systemctl enable -q --now cache-helper", "sudo systemctl disable --now cache-helper"),
}


def setup_bai_thi(room, rng):
    _build(room)
    numbers = rng.sample(range(1, 11), 5)
    names = [rng.choice([name for name, fault in FAULTS.items() if fault[0] == number]) for number in sorted(numbers)]
    if 10 in numbers:
        room.put({"/etc/systemd/system/cache-helper.service": ROGUE.format(name="cached")}, owner="root")
        room.run("systemctl daemon-reload")
    if bad := _wrong(room):
        raise RuntimeError(f"máy dựng xong đã sai mục {bad}")
    for name in names:
        room.run(FAULTS[name][1])
    time.sleep(0.5)
    if (bad := _wrong(room)) != sorted(numbers):
        raise RuntimeError(f"làm hỏng {names} mà bộ chấm thấy {bad}")
    return {"so": 5, "_hong": names} | {f"_sua_{index}": FAULTS[name][2] for index, name in enumerate(names, 1)}


def _runs(room, user, script, *args):
    return room.run('u=$1; s=$2; shift 2; runuser -u "$u" -- bash -c "$s" bash "$@" > /dev/null 2>&1 < /dev/null; echo $?', user, script, *args).strip() == "0"


def _boots(room, *units):
    wanted = room.run("systemctl list-dependencies --all --plain --no-pager default.target").split()
    return all(unit in wanted for unit in units)


def _page_ok(room):
    if not _boots(room, "cua-truoc.service", "ung-dung.service", "kho-hang.service"):
        return False
    if any(_show(room, name, "User") != "bansach" for name in ("ung-dung", "kho-hang")):
        return False
    if _page(room, 4) != "san sang sach":
        return False
    room.run("systemctl reset-failed cua-truoc ung-dung kho-hang; systemctl restart ung-dung kho-hang || true")
    return _page(room, 4) == "san sang sach"


def _disk_ok(room):
    rows = [row for line in room.read("/etc/fstab").splitlines() if len(row := line.split("#")[0].split()) > 2 and row[1].rstrip("/") == "/srv/du-lieu"]
    if len(rows) != 1 or not rows[0][0].startswith("UUID="):
        return False
    if _sh(room, "findmnt -rno SOURCE -M /srv/du-lieu") != "/dev/vdb1" or _sh(room, "cat /srv/du-lieu/hop-dong.txt") != "hợp đồng 12":
        return False
    return _sh(room, "systemctl daemon-reload; unshare -m bash -c 'umount -l /srv/du-lieu; mount -a 2> /dev/null; findmnt -rno SOURCE -M /srv/du-lieu'") == "/dev/vdb1"


def _shared_ok(room):
    if any(_runs(room, user, "ls /srv/chung") for user in ("giao", "nobody", "hoc")):
        return False
    for mine, other in (("lan", "minh"), ("minh", "lan")):
        made = _runs(room, mine, "umask 027; [ -w /srv/chung/muc-luc.txt ] && echo x > /srv/chung/.thu")
        seen = _runs(room, other, "cat /srv/chung/.thu")
        room.run("rm -f /srv/chung/.thu")
        if not made or not seen:
            return False
    return True


def _ssh_ok(room):
    enter = 'ssh -i "$2" -p "$3" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "$1@127.0.0.1" "echo vao-duoc" 2>&1 < /dev/null | tail -1'
    if _show(room, "ssh", "UnitFileState") != "enabled" and _show(room, "ssh.socket", "UnitFileState") != "enabled":
        return False
    if _sh(room, "find /home/giao /home/giao/.ssh /home/giao/.ssh/authorized_keys -maxdepth 0 -perm /022"):
        return False
    room.run("mkdir -p /run/sshd; systemd-run -q --collect --unit=sshd-thu /usr/sbin/sshd -D -p 2299 -o ListenAddress=0.0.0.0:2299; for i in $(seq 30); do ss -Htln | grep -q ':2299 ' && exit; sleep 0.1; done")
    try:
        for port in ("22", "2299"):
            if _sh(room, enter, "giao", "/root/khoa-giao", port) != "vao-duoc" or _sh(room, enter, "root", "/root/khoa-root", port) == "vao-duoc":
                return False
            if any(word in _sh(room, enter, "giao", "/khong-co", port) for word in ("password", "keyboard")):
                return False
    finally:
        room.run("systemctl stop sshd-thu || true")
    return True


def _wall_ok(room):
    extra = str(6000 + time.time_ns() // 1000 % 50000)

    def right():
        opened = room.run("for p in 22 80 5432; do (ip netns exec khach nc -z -w 1 203.0.113.10 $p && echo $p) & done; wait").split()
        if sorted(opened) != ["22", "80"] or _sh(room, "ip netns exec khach ping -c 1 -W 1 203.0.113.10 > /dev/null && echo thong") != "thong":
            return False
        if any(_sh(room, 'nc -z -w 1 203.0.113.80 "$1" && echo mo', port) != "mo" for port in ("8000", "8001")):
            return False
        room.run('systemd-run -q --unit=cong-thu nc -lk 0.0.0.0 "$1"; for i in $(seq 30); do ss -Htln | grep -q ":$1 " && exit; sleep 0.1; done', extra)
        seen = _sh(room, 'ip netns exec khach nc -z -w 1 203.0.113.10 "$1" && echo mo', extra)
        room.run("systemctl stop cong-thu || true")
        if seen == "mo":
            return False
        return _sh(room, "nc -z -w 1 127.0.0.1 5432 && echo mo") == "mo"

    if _show(room, "nftables", "UnitFileState") != "enabled" or not right():
        return False
    room.run("nft list ruleset > /run/dang-chay; nft flush ruleset; systemctl restart nftables || true")
    good = right()
    if not good:
        room.run("nft flush ruleset; nft -f /run/dang-chay")
    return good


def _backup_ok(room):
    if _show(room, "sao-luu.timer", "ActiveState") != "active" or not _boots(room, "sao-luu.timer") or "*-*-* 02:00:00" not in _show(room, "sao-luu.timer", "TimersCalendar"):
        return False
    room.run("f=/srv/sao-luu/$(date +%F).tar.gz; [ ! -e $f ] || mv $f /run/ban-cu.gz; systemctl reset-failed sao-luu.service; systemctl start sao-luu.service || true")
    good = "ban-sach/ung-dung.conf" in _sh(room, "tar -tzf /srv/sao-luu/$(date +%F).tar.gz 2> /dev/null") and _show(room, "sao-luu.service", "User") == "saoluu"
    room.run("f=/srv/sao-luu/$(date +%F).tar.gz; rm -f $f; [ ! -e /run/ban-cu.gz ] || mv /run/ban-cu.gz $f")
    return good


def _name_ok(room):
    return _sh(room, "getent ahostsv4 kho.quan.lab | awk '{print $1}' | sort -u") == "203.0.113.80"


def _sudo_ok(room):
    if not _runs(room, "hoc", "sudo -n true") or not any(_runs(room, "minh", f"sudo -n -l systemctl restart {name}") for name in ("cua-truoc", "cua-truoc.service")):
        return False
    listed = [part.strip() for line in _sh(room, "sudo -l -U minh").partition("may run the following commands")[2].splitlines()[1:] for part in re.sub(r"\([^)]*\)|NOPASSWD:", "", line).split(",")]
    allowed = {f"{folder}/systemctl restart cua-truoc{end}" for folder in ("/usr/bin", "/bin") for end in ("", ".service")}
    return bool(listed) and all(part in allowed for part in listed if part) and not set(_sh(room, "id -nG minh").split()) & {"sudo", "root", "adm", "disk", "shadow"}


def _swap_ok(room):
    now = _sh(room, "sysctl -n vm.swappiness")
    room.run("sysctl -qw vm.swappiness=61; systemctl restart systemd-sysctl || true")
    after = _sh(room, "sysctl -n vm.swappiness")
    room.run('sysctl -qw "vm.swappiness=$1"', now)
    return now == after == "10"


def _alien_ok(room):
    if _show(room, "cache-helper", "LoadState") != "loaded":
        return not _sh(room, "pgrep -f [/]usr/local/lib/.cache/")
    return _show(room, "cache-helper", "ActiveState") != "active" and not _boots(room, "cache-helper.service") and not _sh(room, "pgrep -f [/]usr/local/lib/.cache/")


def _wrong(room):
    """Số của những mục chưa đúng với bản bàn giao."""
    checks = [_page_ok, _disk_ok, _shared_ok, _ssh_ok, _wall_ok, _backup_ok, _name_ok, _sudo_ok, _swap_ok, _alien_ok]
    return [number for number, good in enumerate(checks, 1) if not good(room)]


def check_bai_thi(room, facts, shell):
    if room.read("/srv/ban-giao.txt") != HANDOVER:
        raise Miss("/srv/ban-giao.txt đã bị sửa. Gõ redo để thi lại.")
    if left := len(_wrong(room)):
        raise Miss(f"Còn {left} mục chưa đúng với bản bàn giao.")
