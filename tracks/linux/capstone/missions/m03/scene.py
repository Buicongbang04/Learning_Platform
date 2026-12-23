import re
import time

from linuxkit import Miss


def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _as(room, user, script, *args):
    """Mã thoát khi `user` chạy lệnh này."""
    return room.run('u=$1; s=$2; shift 2; runuser -u "$u" -- bash -c "$s" bash "$@" > /dev/null 2>&1 < /dev/null; echo $?', user, script, *args).strip() == "0"


def _show(room, unit, field):
    return _sh(room, 'systemctl show -p "$2" --value -- "$1"', unit, field)


def _at_boot(room, unit):
    return unit in room.run("systemctl list-dependencies --plain --no-pager default.target").split()


PEOPLE = ["lan", "minh", "hoa", "tuan", "vy", "khoa"]


def setup_to_lam_viec(room, rng):
    a, b = rng.sample(PEOPLE, 2)
    room.put({f"/srv/sach/{name}": f"{name}\n" for name in ("muc-luc.txt", "nhap/thang-1.csv", "nhap/thang 2.csv", "anh/bia/1.txt")}, owner="root")
    room.run("chmod 600 '/srv/sach/nhap/thang 2.csv'; chmod 700 /srv/sach/anh")
    return {"a": a, "b": b}


def check_to_lam_viec(room, facts, shell):
    a, b = facts["a"], facts["b"]
    for name in (a, b):
        fields = _sh(room, 'getent passwd "$1"', name).split(":")
        if len(fields) < 7:
            raise Miss(f"Chưa có tài khoản {name}.")
        if not fields[6].endswith("/bash"):
            raise Miss(f"Shell của {name} đang là {fields[6] or 'trống'}.")
        if _sh(room, 'stat -c %U "$1"', fields[5]) != name:
            raise Miss(f"{name} chưa có thư mục nhà của mình.")
    for path in room.run("find /srv/sach -type f -print0 | tr '\\0' '\\n'").splitlines():
        for name in (a, b):
            if not _as(room, name, 'cat "$1" && [ -w "$1" ]', path):
                raise Miss(f"{name} chưa đọc và sửa được {path}.")
    for folder in room.run("find /srv/sach -type d").splitlines():
        for name, other in ((a, b), (b, a)):
            made = _as(room, name, 'umask 027; echo x > "$1/.thu"', folder)
            seen = _as(room, other, 'cat "$1/.thu"', folder)
            gone = _as(room, other, 'rm -f "$1/.thu"', folder)
            room.run('rm -f "$1/.thu"', folder)
            if not made:
                raise Miss(f"{name} chưa tạo được tệp trong {folder}.")
            if not seen:
                raise Miss(f"Tệp mà {name} mới tạo trong {folder} thì {other} không đọc được.")
            if not gone:
                raise Miss(f"{other} không xoá được tệp của {name} trong {folder}.")
    if _as(room, "hoc", "ls /srv/sach") or _as(room, "hoc", "cat /srv/sach/muc-luc.txt"):
        raise Miss("User hoc vẫn xem được /srv/sach.")
    if _as(room, "nobody", "ls /srv/sach"):
        raise Miss("Tài khoản khác trên máy vẫn xem được /srv/sach.")


def setup_nguoi_cu(room, rng):
    old = rng.choice(["quang", "dung", "thao"])
    script = """
    useradd -m -s /bin/bash "$1"; echo "$1:mat-khau-cu" | chpasswd; ssh-keygen -q -t ed25519 -N "" -f /root/khoa-cu
    mkdir -m 700 /home/$1/.ssh; cp /root/khoa-cu.pub /home/$1/.ssh/authorized_keys; mkdir /home/$1/viec; for f in so-do hop-dong; do echo "$f cua $1" > /home/$1/viec/$f.txt; done
    printf '#!/usr/bin/python3\\nimport time\\nwhile True: time.sleep(5)\\n' > /home/$1/dong-bo.py; chmod +x /home/$1/dong-bo.py; chown -R $1: /home/$1
    echo "$1 ALL=(ALL) NOPASSWD: ALL" > "/etc/sudoers.d/$2"; chmod 440 "/etc/sudoers.d/$2"; systemctl start ssh
    setsid runuser -u "$1" -- /home/$1/dong-bo.py > /dev/null 2>&1 < /dev/null &
    sleep 0.3
    """
    room.run(script, old, rng.choice(["quan-ly", "tam", "90-cu"]))
    return {"cu": old, "_uid": _sh(room, 'id -u "$1"', old)}


def check_nguoi_cu(room, facts, shell):
    old = facts["cu"]
    for name in ("so-do", "hop-dong"):
        path = f"/home/{old}/viec/{name}.txt"
        if not room.exists(path) or room.read(path) != f"{name} cua {old}\n":
            raise Miss(f"{path} đã mất hoặc bị đổi. Gõ redo để làm lại.")
    if _sh(room, 'pgrep -U "$1"', facts["_uid"]):
        raise Miss(f"Vẫn còn chương trình của {old} đang chạy.")
    exists = bool(_sh(room, 'getent passwd "$1"', old))
    if exists:
        code = "import crypt, sys, time, warnings\nf = [d.rstrip('\\n').split(':') for d in open('/etc/shadow') if d.startswith(sys.argv[1] + ':')][0]\nprint('mo' if crypt.crypt('mat-khau-cu', f[1]) == f[1] and not (f[7] and int(f[7]) <= time.time() // 86400) else 'khoa')"
        shell_path = _sh(room, 'getent passwd "$1"', old).split(":")[6]
        if _sh(room, 'python3 -W ignore -c "$1" "$2"', code, old) == "mo" and not shell_path.endswith(("nologin", "false")):
            raise Miss(f"{old} vẫn vào được bằng mật khẩu.")
        ssh = 'systemctl start ssh; ssh -i /root/khoa-cu -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null '
        if _sh(room, ssh + '"$1@127.0.0.1" "echo vao-duoc" 2> /dev/null < /dev/null', old) == "vao-duoc":
            raise Miss(f"{old} vẫn vào được bằng khoá SSH.")
        if "SSH-2.0" in _sh(room, "timeout 5 bash -c '" + ssh.split("; ")[1] + '-W 127.0.0.1:22 "$1@127.0.0.1" 2> /dev/null\' bash "$1"', old):
            raise Miss(f"Khoá SSH của {old} vẫn được nhận. Người này không có shell, nhưng vẫn mở được đường hầm qua máy này.")
        if _as(room, old, "sudo -n true"):
            raise Miss(f"{old} vẫn dùng được sudo.")
    if _sh(room, 'find /etc/sudoers /etc/sudoers.d -type f ! -name "*.*" ! -name "*~" -exec grep -lE "^$1[[:space:]]" {} +', old):
        raise Miss(f"Vẫn còn luật sudo cho {old}. Tạo lại tài khoản cùng tên là có ngay quyền root.")
    if not _as(room, "hoc", "sudo -n true"):
        raise Miss("User hoc đã mất quyền sudo. Gõ redo để làm lại.")


APP = """import http.server, os, pwd, sys, time
mat_khau = [d.split('=')[1].strip() for d in open('/etc/ban-sach.conf') if d.startswith('mat_khau=')][0]
with open('/var/lib/ban-sach/khoi-dong.txt', 'a') as so: so.write(f'{time.time()}\\n')
class Trang(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(f'ban-sach {pwd.getpwuid(os.getuid()).pw_name}'.encode())
    def log_message(self, *_): pass
http.server.ThreadingHTTPServer.allow_reuse_address = True
http.server.ThreadingHTTPServer(('0.0.0.0', 8000), Trang).serve_forever()
"""


def setup_thanh_dich_vu(room, rng):
    room.put({"/opt/ban-sach/chay.py": "#!/usr/bin/python3 -u\n" + APP}, owner="root", mode=0o755)
    room.put({"/etc/ban-sach.conf": f"cong=8000\nmat_khau=bs-{rng.randrange(10**6)}\n"}, owner="root")
    room.run("mkdir -p /var/lib/ban-sach; cd /; setsid /opt/ban-sach/chay.py > /dev/null 2>&1 < /dev/null & sleep 0.7")
    return {"_goc": room.read("/opt/ban-sach/chay.py"), "_cau_hinh": room.read("/etc/ban-sach.conf")}


def _alive(room, unit, before="", seconds=15):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        pid = _show(room, unit, "MainPID")
        if pid not in ("0", before) and _show(room, unit, "ActiveState") == "active":
            return pid
        time.sleep(0.4)
    return ""


def check_thanh_dich_vu(room, facts, shell):
    if room.read("/opt/ban-sach/chay.py") != facts["_goc"] or room.read("/etc/ban-sach.conf") != facts["_cau_hinh"]:
        raise Miss("Chương trình hoặc nội dung cấu hình đã bị sửa. Gõ redo để làm lại.")
    if _show(room, "ban-sach", "LoadState") != "loaded":
        raise Miss("systemd chưa biết dịch vụ ban-sach.")
    fields = _sh(room, "getent passwd bansach").split(":")
    if len(fields) < 7:
        raise Miss("Chưa có tài khoản bansach.")
    if not fields[6].endswith(("nologin", "false")):
        raise Miss(f"bansach đang có shell {fields[6]}, đăng nhập được.")
    if int(fields[2]) >= 1000:
        raise Miss(f"bansach có uid {fields[2]}: đó là tài khoản người dùng thường, không phải tài khoản hệ thống.")
    pid = _show(room, "ban-sach", "MainPID")
    if pid == "0" or _show(room, "ban-sach", "ActiveState") != "active":
        raise Miss(f"ban-sach chưa chạy, trạng thái đang là {_show(room, 'ban-sach', 'ActiveState')}.")
    if _sh(room, "pgrep -U root -f [/]opt/ban-sach/chay.py"):
        raise Miss("Vẫn còn bản chạy bằng root.")
    if _sh(room, "for i in 1 2 3 4 5; do curl -s -m 3 http://127.0.0.1:8000 && break; sleep 0.5; done") != "ban-sach bansach":
        raise Miss("Trang ở cổng 8000 chưa do dịch vụ chạy dưới bansach trả lời.")
    if not _at_boot(room, "ban-sach.service"):
        raise Miss("ban-sach sẽ không tự chạy khi khởi động máy.")
    if _as(room, "hoc", "cat /etc/ban-sach.conf") or _as(room, "nobody", "cat /etc/ban-sach.conf"):
        raise Miss("Tài khoản khác vẫn đọc được /etc/ban-sach.conf.")
    if _as(room, "nobody", "touch /var/lib/ban-sach/thu"):
        room.run("rm -f /var/lib/ban-sach/thu")
        raise Miss("Tài khoản khác vẫn ghi được vào /var/lib/ban-sach.")
    if _show(room, "ban-sach", "NeedDaemonReload") == "yes":
        raise Miss("Tệp unit đã sửa nhưng systemd vẫn đang dùng bản cũ.")
    if _show(room, "ban-sach", "Restart") != "no" and re.fullmatch(r"0|\d+(ms|us)", _show(room, "ban-sach", "RestartUSec")):
        raise Miss("Khi ban-sach chết, systemd bật lại ngay tức khắc, chưa chờ vài giây.")
    room.run('kill -9 "$1"', pid)
    if not _alive(room, "ban-sach", pid):
        raise Miss("Thử giết ban-sach, sau 15 giây nó vẫn chưa sống lại.")


def setup_quyen_vua_du(room, rng):
    a, b = rng.sample(PEOPLE, 2)
    unit = "[Service]\nExecStart=/bin/sleep infinity\n[Install]\nWantedBy=multi-user.target\n"
    room.put({"/etc/systemd/system/ban-sach.service": unit, "/etc/systemd/system/ban-hang.service": unit}, owner="root")
    room.run('for u in "$1" "$2"; do useradd -m -s /bin/bash $u; done; echo "$1 ALL=(root) NOPASSWD: /usr/bin/journalctl" > /etc/sudoers.d/nhat-ky; chmod 440 /etc/sudoers.d/nhat-ky; systemctl daemon-reload; systemctl enable --now ban-sach ban-hang', a, b)
    return {"b": b, "_a": a}


def check_quyen_vua_du(room, facts, shell):
    b = facts["b"]
    if "parsed OK" not in room.run("visudo -c 2>&1 || true") or not _as(room, "hoc", "sudo -n true"):
        raise Miss("Cấu hình sudo đang có lỗi, hoặc hoc đã mất quyền sudo.")
    if not _as(room, facts["_a"], "sudo -n -l /usr/bin/journalctl"):
        raise Miss(f"Quyền của {facts['_a']} đã bị thay đổi.")
    before = _show(room, "ban-sach", "MainPID")
    if not _as(room, b, "sudo -n systemctl restart ban-sach") or _show(room, "ban-sach", "MainPID") == before:
        raise Miss(f"{b} chưa tự khởi động lại được ban-sach mà không bị hỏi mật khẩu.")
    for command in ("systemctl restart ban-hang", "systemctl stop ban-sach", "cat /etc/shadow", "systemctl edit ban-sach", "bash -c true", "systemctl restart ban-sach ban-hang"):
        if _as(room, b, f"sudo -n -l {command}"):
            raise Miss(f"{b} còn chạy được bằng root lệnh: {command}")
    listed = _sh(room, 'sudo -l -U "$1"', b).partition("may run the following commands")[2].splitlines()[1:]
    for line in listed:
        for command in re.sub(r"\([^)]*\)|[A-Z_]+:", "", line).split(","):
            if command.strip() and not re.fullmatch(r"(/usr)?/bin/systemctl restart ban-sach(\.service)?", command.strip()):
                raise Miss(f"{b} còn chạy được bằng root lệnh: {command.strip()}")
    for command in ("cat /etc/shadow", "systemctl restart ban-hang"):
        if _as(room, b, command):
            raise Miss(f"{b} còn làm được mà không cần cả sudo: {command}")
    if set(_sh(room, 'id -nG "$1"', b).split()) & {"sudo", "root", "adm", "disk", "shadow"}:
        raise Miss(f"{b} đang ở trong một nhóm có quyền rộng hơn cần thiết.")


REPORT = """#!/bin/bash
set -e
source /etc/bao-cao-dem.conf
echo "Bao cao $(date +%F) cua $QUAN" > "/srv/bao-cao/$(date +%F).txt"
"""


def setup_bao_cao_dem(room, rng):
    cause = rng.choice(["thu-muc", "cau-hinh", "quyen-chay"])
    room.put({"/usr/local/bin/bao-cao-dem": REPORT}, owner="root", mode=0o644 if cause == "quyen-chay" else 0o755)
    room.put({"/etc/bao-cao-dem.conf": "QUAN='Cua hang sach'\n"}, owner="root", mode=0o600 if cause == "cau-hinh" else 0o644)
    room.put({"/etc/systemd/system/bao-cao-dem.service": "[Unit]\nDescription=Báo cáo đêm\n\n[Service]\nType=oneshot\nUser=baocao\nExecStart=/usr/local/bin/bao-cao-dem\n",
              "/etc/systemd/system/bao-cao-dem.timer": "[Unit]\nDescription=Báo cáo đêm\n\n[Timer]\nOnCalendar=*-*-* 23:30:00\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n"}, owner="root")
    timer = rng.choice(["systemctl start bao-cao-dem.timer", "systemctl enable -q bao-cao-dem.timer", "true"])
    room.run('useradd -r -s /usr/sbin/nologin baocao; mkdir -p /srv/bao-cao; [ "$1" = thu-muc ] || chown baocao: /srv/bao-cao; systemctl daemon-reload; mkdir -p /var/lib/systemd/timers; touch /var/lib/systemd/timers/stamp-bao-cao-dem.timer; systemctl start bao-cao-dem.service || true; ' + timer, cause)
    return {"_vi": cause, "_goc": REPORT}


def check_bao_cao_dem(room, facts, shell):
    if room.read("/usr/local/bin/bao-cao-dem") != facts["_goc"]:
        raise Miss("Script /usr/local/bin/bao-cao-dem đã bị sửa. Gõ redo để làm lại.")
    if _show(room, "bao-cao-dem.service", "User") != "baocao":
        raise Miss("Dịch vụ bao-cao-dem không còn chạy dưới user baocao.")
    owner = _sh(room, "stat -c %U /srv/bao-cao/$(date +%F).txt 2> /dev/null")
    if owner not in ("", "baocao"):
        raise Miss(f"Báo cáo của hôm nay do {owner} tạo, nên dịch vụ chạy dưới baocao không ghi được vào nó.")
    room.run("rm -f /srv/bao-cao/$(date +%F).txt; systemctl reset-failed bao-cao-dem.service; systemctl start bao-cao-dem.service || true")
    if _sh(room, "cat /srv/bao-cao/$(date +%F).txt 2> /dev/null") != _sh(room, "echo \"Bao cao $(date +%F) cua Cua hang sach\""):
        raise Miss("Chạy thử dịch vụ bao-cao-dem thì vẫn không có báo cáo đúng của hôm nay.")
    if _show(room, "bao-cao-dem.timer", "ActiveState") != "active":
        raise Miss("Dịch vụ đã chạy được, nhưng tối nay không có gì gọi nó: bao-cao-dem.timer chưa bật.")
    if not _at_boot(room, "bao-cao-dem.timer"):
        raise Miss("Tối nay có báo cáo, nhưng khởi động lại máy thì bao-cao-dem.timer không bật.")
    if "OnCalendar=*-*-* 23:30:00" not in _show(room, "bao-cao-dem.timer", "TimersCalendar"):
        raise Miss("Lịch của bao-cao-dem.timer không còn là 23:30 mỗi đêm.")
