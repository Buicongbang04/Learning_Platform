import shlex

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


QUIET = "-o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR"
FAR = "/run/may/kho/goc"


def _far(room, script, *args):
    """Chạy trên máy kho bằng root."""
    return room.run('chroot "$0" bash -c "$1" bash "${@:2}"'.replace("$0", FAR), script, *args)


def _kho(room, rng, port=22):
    """Máy lab và máy kho cùng mạng; tên kho có trong /etc/hosts. Trả về địa chỉ của kho và mật khẩu của hoc ở đó."""
    head = f"10.{rng.randint(20, 200)}.{rng.randint(1, 250)}"
    me, kho = (f"{head}.{host}" for host in rng.sample(range(10, 250), 2))
    password = f"{rng.choice(['cam', 'chanh', 'dua', 'xoai'])}-{rng.randint(100, 999)}"
    room.run(NET + MACHINE + 'noi lan lab lan0 "$1/24"; noi lan kho eth0 "$2/24"; may kho "$3"; echo "$2 kho" >> /etc/hosts', me, kho, str(port))
    _far(room, 'echo "hoc:$1" | chpasswd', password)
    return kho, password


def _key(room, name="id_ed25519", user="hoc", known=True):
    """Tạo khoá cho hoc ở lab và cho phép nó vào tài khoản `user` trên kho."""
    script = """
    mkdir -p -m 700 ~hoc/.ssh; ssh-keygen -q -t ed25519 -N "" -C hoc@lab -f ~hoc/.ssh/$1
    mkdir -p -m 700 "$3/home/$2/.ssh"; cat ~hoc/.ssh/$1.pub >> "$3/home/$2/.ssh/authorized_keys"; chmod 600 "$3/home/$2/.ssh/authorized_keys"
    [ "$4" = 1 ] && ssh-keyscan -t ed25519 kho 2> /dev/null > ~hoc/.ssh/known_hosts
    chown -R hoc: ~hoc/.ssh; chroot "$3" chown -R "$2": "/home/$2/.ssh"
    """
    room.run(script, name, user, FAR, "1" if known else "0")


def _ssh(room, host, command, options=""):
    """Chạy lệnh qua ssh như người học, không hỏi gì. Trả về (mã thoát, kết quả)."""
    out = room.run(f'cd; ssh {QUIET} {options} "$1" "$2" 2>&1 < /dev/null; echo "ma=$?"', host, command, user="hoc")
    text, _, code = out.rpartition("ma=")
    return int(code), text.strip()


def setup_vao_bang_khoa(room, rng):
    kho, password = _kho(room, rng)
    room.run('ssh-keygen -q -t ed25519 -N "" -C chu@quan -f /root/khac; mkdir -m 700 "$1/home/hoc/.ssh"; cp /root/khac.pub "$1/home/hoc/.ssh/authorized_keys"; chmod 600 "$1/home/hoc/.ssh/authorized_keys"; chroot "$1" chown -R hoc: /home/hoc/.ssh', FAR)
    return {"mk": password, "_khac": room.read("/root/khac.pub").split()[1]}


def check_vao_bang_khoa(room, facts, shell):
    allowed = room.run('cat "$1/home/hoc/.ssh/authorized_keys" 2> /dev/null || true', FAR)
    if facts["_khac"] not in allowed:
        raise Miss("Khoá của người khác đã biến mất khỏi ~/.ssh/authorized_keys trên kho. Gõ redo để làm lại.")
    code, text = _ssh(room, "kho", "hostname")
    if code == 0 and text == "kho":
        return
    script = 'cd; ssh -G kho | sed -n "s/^identityfile //p" | while read -r f; do f="${f/#\\~/$HOME}"; [ -f "$f" ] || continue; ssh-keygen -y -P "" -f "$f" > /dev/null 2>&1 || cut -d" " -f2 "$f.pub" 2> /dev/null; done; true'
    locked = room.run(script, user="hoc").split()
    strict = room.run('cd "$1/home/hoc" && find . .ssh .ssh/authorized_keys -maxdepth 0 -perm /022 | wc -l', FAR).strip() == "0"
    if strict and any(key in allowed for key in locked):
        return
    raise Miss(f"Thử ssh kho mà không gõ mật khẩu: {text.splitlines()[-1] if text else 'không vào được'}")


def setup_khoa_bi_tu_choi(room, rng):
    kho, password = _kho(room, rng)
    _key(room)
    cause = rng.choice(["khoa", "thu-muc", "nha", "tep"])
    script = {"khoa": "chmod 644 ~hoc/.ssh/id_ed25519", "thu-muc": f"chmod 777 {FAR}/home/hoc/.ssh", "nha": f"chmod 777 {FAR}/home/hoc", "tep": f"chmod 666 {FAR}/home/hoc/.ssh/authorized_keys"}
    room.run(script[cause])
    return {"mk": password, "_khoa": room.read("/home/hoc/.ssh/id_ed25519.pub").split()[1]}


def check_khoa_bi_tu_choi(room, facts, shell):
    now = room.run("cut -d' ' -f2 ~hoc/.ssh/id_ed25519.pub 2> /dev/null || true").strip()
    if now != facts["_khoa"]:
        raise Miss("~/.ssh/id_ed25519.pub không còn là khoá cũ. Gõ redo để làm lại.")
    code, text = _ssh(room, "kho", "hostname", "-F /dev/null -o IdentitiesOnly=yes -i ~/.ssh/id_ed25519")
    if code or text != "kho":
        raise Miss(f"Thử ssh kho mà không gõ mật khẩu: {text.splitlines()[-1] if text else 'không vào được'}")


def setup_ten_ngan(room, rng):
    kho, password = _kho(room, rng, port=2222)
    _far(room, "useradd -m -s /bin/bash giao")
    room.run("sed -i '/ kho$/d' /etc/hosts")
    _key(room, "khoa-quan", "giao", known=False)
    return {"dia_chi": kho}


def check_ten_ngan(room, facts, shell):
    code, text = _ssh(room, "quan", "id -un")
    if code:
        raise Miss(f"Thử ssh quan: {text.splitlines()[-1] if text else 'không vào được'}")
    if text != "giao":
        raise Miss(f"ssh quan đang vào bằng user {text}.")


def _logs(rng, count):
    names = rng.sample([f"{shop}-{day:02}" for shop in ("ban", "thu", "kho") for day in range(1, 29)], count + 6)
    return [f"{name}.log" for name in names[:count]] + [f"{name}.log.gz" for name in names[count:count + 4]] + [f"{name}.txt" for name in names[count + 4:]]


def setup_lenh_o_xa(room, rng):
    _kho(room, rng)
    _key(room)
    far, near = rng.sample(range(11, 40), 2)
    room.put({f"{FAR}/var/log/quan/{name}": "x\n" for name in _logs(rng, far)}, owner="root")
    room.put({f"/var/log/quan/{name}": "x\n" for name in _logs(rng, near)}, owner="root")
    return {"_dung": far}


def check_lenh_o_xa(room, facts, shell):
    expect_text(room, "so.txt", f"{facts['_dung']}\n")


def setup_dong_bo(room, rng):
    _kho(room, rng)
    _key(room)
    names = [f"{folder}/{name}.jpg" for folder in ("mon", "quan/2026", "quan/cu") for name in ("a", "b 1", "c", ".bia")]
    rng.shuffle(names)
    files = {name: f"ảnh {rng.randrange(10**9)}\n" for name in names}
    room.put({f"{FAR}/home/hoc/anh/{name}": text for name, text in files.items()} | {f"anh-kho/{name}": files[name] for name in names[:5]} | {f"anh-kho/{names[5]}": "ảnh cũ, hỏng\n", "anh-kho/da-xoa.jpg": "x\n", "anh-kho/mon/tam.tmp": "x\n"})
    room.run('cd "$1/home/hoc/anh" && find . -type f | sort | while IFS= read -r f; do touch -d "2026-0$((RANDOM % 8 + 1))-11 08:3$((RANDOM % 10))" "$f"; done; chroot "$1" chown -R hoc: /home/hoc; chown -R hoc: ~hoc/anh-kho', FAR)
    return {}


def _listing(room, folder):
    out = room.run('cd "$1" 2> /dev/null && find . -type f -printf "%P\\t%Ts\\t" -exec md5sum -z {} \\; | tr "\\0" "\\n" || true', folder)
    return {line.split("\t")[0]: (line.split("\t")[1], line.split("\t")[2].split()[0].lstrip("\\")) for line in out.splitlines() if line.count("\t") >= 2}


def check_dong_bo(room, facts, shell):
    want, got = _listing(room, f"{FAR}/home/hoc/anh"), _listing(room, "/home/hoc/anh-kho")
    if len(want) != 12:
        raise Miss("Thư mục ~/anh trên máy kho đã bị thay đổi. Gõ redo để làm lại.")
    if missing := sorted(set(want) - set(got)):
        raise Miss(f"~/anh-kho còn thiếu {len(missing)} tệp, ví dụ {missing[0]}.")
    if extra := sorted(set(got) - set(want)):
        raise Miss(f"~/anh-kho có {len(extra)} tệp mà kho không có, ví dụ {extra[0]}.")
    if wrong := sorted(name for name in want if want[name][1] != got[name][1]):
        raise Miss(f"Nội dung của ~/anh-kho/{wrong[0]} khác bản trên kho.")
    if wrong := sorted(name for name in want if want[name][0] != got[name][0]):
        raise Miss(f"Giờ sửa của ~/anh-kho/{wrong[0]} khác bản trên kho.")


def setup_khoa_may_doi(room, rng):
    kho, password = _kho(room, rng)
    _key(room, known=False)
    script = """
    cd /root; for n in cu a b; do ssh-keygen -q -t ed25519 -N "" -C "" -f k-$n; done
    { echo "web.quan.lab $(cat k-a.pub)"; echo "kho,$1 $(cat k-cu.pub)"; echo "may-in $(cat k-b.pub)"; } | sed 's/ *$//' > ~hoc/.ssh/known_hosts; chown hoc: ~hoc/.ssh/known_hosts
    ssh-keygen -lf "$2/etc/ssh/ssh_host_ed25519_key.pub" | cut -d' ' -f2
    """
    return {"dau": room.run(script, kho, FAR).strip(), "_giu": [line for line in room.read("/home/hoc/.ssh/known_hosts").splitlines() if not line.startswith("kho")]}


def check_khoa_may_doi(room, facts, shell):
    lines = room.read("/home/hoc/.ssh/known_hosts").splitlines() if room.exists("/home/hoc/.ssh/known_hosts") else []
    if not set(facts["_giu"]) <= set(lines):
        raise Miss("~/.ssh/known_hosts đã mất khoá của những máy khác. Gõ redo để làm lại.")
    out = room.run('cd; ssh -G kho | grep -i "^stricthostkeychecking"; ssh -o BatchMode=yes -o StrictHostKeyChecking=yes kho hostname 2>&1 < /dev/null; echo "ma=$?"', user="hoc")
    if "stricthostkeychecking false" in out:
        raise Miss("ssh đang bỏ qua việc kiểm khoá máy chủ: ai giả làm kho bạn cũng không biết.")
    if not out.endswith("kho\nma=0\n"):
        raise Miss("ssh kho vẫn chưa tin khoá hiện tại của máy kho.")


PAGE = "import http.server, sys\nclass T(http.server.BaseHTTPRequestHandler):\n    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(sys.argv[1].encode())\n    def log_message(self, *_): pass\nhttp.server.HTTPServer(('127.0.0.1', 8000), T).serve_forever()\n"


def setup_duong_ham(room, rng):
    _kho(room, rng)
    _key(room)
    token = f"Trang noi bo {rng.randrange(10**8)}"
    room.put({"/usr/local/lib/trang.py": PAGE}, owner="root")
    room.run('systemd-run -q --collect --unit=trang-noi-bo -p NetworkNamespacePath=/run/netns/kho python3 /usr/local/lib/trang.py "$1"; for i in $(seq 50); do ip netns exec kho curl -s 127.0.0.1:8000 > /dev/null && exit; sleep 0.1; done; exit 1', token)
    return {"cong": rng.randint(9000, 9900), "_dung": token}


def check_duong_ham(room, facts, shell):
    out = room.run('curl -s -m 5 "http://127.0.0.1:$1/" || true', str(facts["cong"]), user="hoc")
    if out != facts["_dung"]:
        raise Miss(f"http://127.0.0.1:{facts['cong']} trả về {out[:60]!r}." if out else f"Trên máy này, http://127.0.0.1:{facts['cong']} chưa trả lời.")
