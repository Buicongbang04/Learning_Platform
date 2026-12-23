import re
import time

from linuxkit import Miss

def _unit(room, name, text):
    room.put({f"/etc/systemd/system/{name}": text}, owner="root")


def _program(room, path, body, mode=0o755):
    room.put({path: f"#!/usr/bin/python3 -u\n{body}\n"}, owner="root", mode=mode)


def _show(room, unit, field):
    return room.run('systemctl show -p "$2" --value -- "$1"', unit, field).strip()


def _state(room, unit):
    return room.run('systemctl is-active -- "$1" || true', unit).strip()


def _enabled(room, unit):
    return room.run('systemctl is-enabled -- "$1" 2> /dev/null || true', unit).strip()


SERVE = """import http.server, socketserver, sys
class Trang(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(sys.argv[0].encode())
    def log_message(self, *_): pass
socketserver.TCPServer.allow_reuse_address = True
socketserver.TCPServer(('127.0.0.1', int(sys.argv[1])), Trang).serve_forever()"""
IDLE = "import time\nwhile True: time.sleep(3600)"


def _running(room, name, seconds=2.0):
    """Dịch vụ phải đang chạy, và vẫn là tiến trình đó sau `seconds` giây."""
    if _state(room, name) != "active":
        raise Miss(f"{name} chưa chạy, trạng thái đang là {_state(room, name)}.")
    pid = _show(room, name, "MainPID")
    time.sleep(seconds)
    if _state(room, name) != "active" or _show(room, name, "MainPID") != pid:
        raise Miss(f"{name} chạy được một lúc rồi lại chết.")
    return pid


def _owner(room, pid):
    return room.run('stat -c %U "/proc/$1"', pid).strip()


def setup_khong_bat(room, rng):
    cause = rng.choice(["duong-dan", "quyen", "user", "thu-muc"])
    room.run("useradd -r -s /usr/sbin/nologin ban-hang; mkdir -p /var/lib/cua-hang; chown ban-hang: /var/lib/cua-hang")
    _program(room, "/opt/cua-hang/chay.py", IDLE, mode=0o644 if cause == "quyen" else 0o755)
    unit = "[Unit]\nDescription=Cửa hàng\n\n[Service]\nUser={user}\nWorkingDirectory={folder}\nExecStart={program}\n\n[Install]\nWantedBy=multi-user.target\n"
    _unit(room, "cua-hang.service", unit.format(user="banhang" if cause == "user" else "ban-hang", folder="/var/lib/cuahang" if cause == "thu-muc" else "/var/lib/cua-hang", program="/opt/cua-hang/chay" if cause == "duong-dan" else "/opt/cua-hang/chay.py"))
    room.run("systemctl daemon-reload; systemctl enable --now cua-hang || true; sleep 0.3")
    return {"_vi": cause, "_goc": room.read("/opt/cua-hang/chay.py")}


def check_khong_bat(room, facts, shell):
    if not room.exists("/opt/cua-hang/chay.py") or room.read("/opt/cua-hang/chay.py") != facts["_goc"]:
        raise Miss("/opt/cua-hang/chay.py đã bị thay đổi. Gõ redo để làm lại.")
    pid = _running(room, "cua-hang")
    if _owner(room, pid) == "root":
        raise Miss("cua-hang đang chạy bằng root.")
    if "/opt/cua-hang/chay.py" not in room.run('cd "/proc/$1/cwd" && xargs -0 -n 1 readlink -f -- < "/proc/$1/cmdline" || true', pid).split():
        raise Miss("cua-hang đang chạy một chương trình khác.")


def setup_chet_ngay(room, rng):
    cause = rng.choice(["thu-muc-du-lieu", "cau-hinh", "thieu-thu-muc"])
    room.run("useradd -r -s /usr/sbin/nologin don; mkdir -p /etc/don-hang /var/lib/don-hang; chown don: /var/lib/don-hang")
    room.put({"/etc/don-hang/khoa": "bi-mat\n"}, owner="root", mode=0o640)
    room.run("chgrp don /etc/don-hang/khoa")
    body = """import sys, time
try:
    open('/etc/don-hang/khoa').read()
    with open('/var/lib/don-hang/so.txt', 'a') as so: so.write('mở\\n')
except OSError as loi:
    sys.exit(f'dừng: {loi.strerror}: {loi.filename}')
while True: time.sleep(3600)"""
    _program(room, "/usr/local/bin/don-hang", body)
    room.run({"thu-muc-du-lieu": "chown -R root: /var/lib/don-hang", "cau-hinh": "chown root:root /etc/don-hang/khoa; chmod 600 /etc/don-hang/khoa", "thieu-thu-muc": "rm -r /var/lib/don-hang"}[cause])
    _unit(room, "don-hang.service", "[Unit]\nDescription=Đơn hàng\n\n[Service]\nUser=don\nExecStart=/usr/local/bin/don-hang\n\n[Install]\nWantedBy=multi-user.target\n")
    room.run("systemctl daemon-reload; systemctl enable --now don-hang || true; sleep 0.5")
    return {"_vi": cause}


def check_chet_ngay(room, facts, shell):
    pid = _running(room, "don-hang")
    if _owner(room, pid) != "don":
        raise Miss(f"don-hang đang chạy dưới user {_owner(room, pid)}, không còn là don.")
    mode = room.run("stat -c %a /etc/don-hang/khoa").strip()
    if mode[-1] != "0":
        raise Miss(f"/etc/don-hang/khoa là tệp bí mật mà đang có quyền {mode}, ai cũng đọc được.")
    mode = room.run("stat -c %a /var/lib/don-hang").strip()
    if int(mode[-1]) & 2:
        raise Miss(f"/var/lib/don-hang đang có quyền {mode}: mọi user trên máy đều sửa được dữ liệu.")


def setup_phu_thuoc(room, rng):
    name = rng.choice(["kho-du-lieu", "bo-nho-dem", "hang-doi"])
    _program(room, "/usr/local/bin/bao-cao", IDLE)
    _program(room, f"/usr/local/bin/{name}", f"import sys, time\nfor d in open('/etc/{name}.conf'):\n    khoa, _, gia = d.strip().partition('=')\n    if khoa == 'cong' and not gia.isdigit(): sys.exit(f'dòng cong sai: {{gia!r}} không phải số')\nwhile True: time.sleep(3600)")
    room.put({f"/etc/{name}.conf": f"ten={name}\ncong=54o2\n"}, owner="root")
    _unit(room, f"{name}.service", f"[Unit]\nDescription={name}\n\n[Service]\nType=exec\nExecStartPre=/bin/sh -c '! grep -Hn ^cong=.*[^0-9] /etc/{name}.conf'\nExecStart=/usr/local/bin/{name}\n\n[Install]\nWantedBy=multi-user.target\n")
    _unit(room, "bao-cao.service", f"[Unit]\nDescription=Báo cáo\nRequires={name}.service\nAfter={name}.service\n\n[Service]\nExecStart=/usr/local/bin/bao-cao\n\n[Install]\nWantedBy=multi-user.target\n")
    room.run("systemctl daemon-reload; systemctl enable bao-cao; systemctl start bao-cao || true; sleep 0.3")
    return {"_can": name}


def check_phu_thuoc(room, facts, shell):
    name = facts["_can"]
    if name not in _show(room, "bao-cao", "Requires"):
        raise Miss(f"bao-cao không còn khai báo cần {name}. Đó là quan hệ thật, không nên bỏ.")
    lines = room.read(f"/etc/{name}.conf").splitlines()
    if f"ten={name}" not in lines or not any(re.fullmatch(r"cong=\d+", line) for line in lines):
        raise Miss(f"/etc/{name}.conf cần còn đủ dòng ten={name} và dòng cong= với một số.")
    _running(room, name, 0.5)
    _running(room, "bao-cao", 0.5)


def setup_tranh_cong(room, rng):
    port = rng.randint(3000, 9000)
    for name in ("web-cu", "web-moi"):
        _program(room, f"/usr/local/bin/{name}", SERVE)
        _unit(room, f"{name}.service", f"[Unit]\nDescription={name}\n\n[Service]\nExecStart=/usr/local/bin/{name} {port}\n\n[Install]\nWantedBy=multi-user.target\n")
    room.run("systemctl daemon-reload; systemctl enable --now web-cu; sleep 0.5; systemctl enable --now web-moi || true; sleep 0.5")
    return {"_cong": port}


def check_tranh_cong(room, facts, shell):
    _running(room, "web-moi", 1)
    if _state(room, "web-cu") == "active":
        raise Miss("web-cu vẫn đang chạy.")
    if _enabled(room, "web-moi") != "enabled":
        raise Miss("web-moi sẽ không tự chạy khi khởi động máy.")
    if _enabled(room, "web-cu") == "enabled":
        raise Miss("Khởi động lại máy thì web-cu lại lên và tranh cổng với web-moi.")
    answer = room.run('curl -s -m 3 "http://127.0.0.1:$1/" || true', str(facts["_cong"]))
    if "web-moi" not in answer:
        raise Miss(f"Cổng {facts['_cong']} không do web-moi trả lời.")


def setup_qua_nhieu_lan(room, rng):
    room.put({"/etc/thu-ngan.conf": f"quay=3\nmo_cua=8h\nthue={rng.choice(['8,5', 'tam', '8.5%'])}\n"}, owner="root")
    _program(room, "/usr/local/bin/thu-ngan", "import sys, time\nfor so, d in enumerate(open('/etc/thu-ngan.conf'), 1):\n    khoa, _, gia = d.strip().partition('=')\n    if khoa == 'thue':\n        try: float(gia)\n        except ValueError: sys.exit(f'/etc/thu-ngan.conf dòng {so}: thue phải là số, ví dụ 8.5, đang là {gia!r}')\nwhile True: time.sleep(3600)")
    _unit(room, "thu-ngan.service", "[Unit]\nDescription=Thu ngân\nStartLimitIntervalSec=1h\nStartLimitBurst=4\n\n[Service]\nExecStart=/usr/local/bin/thu-ngan\nRestart=on-failure\nRestartSec=100ms\n\n[Install]\nWantedBy=multi-user.target\n")
    room.run("systemctl daemon-reload; systemctl enable --now thu-ngan || true; sleep 2.5")
    return {}


def check_qua_nhieu_lan(room, facts, shell):
    _running(room, "thu-ngan")
    lines = room.read("/etc/thu-ngan.conf").splitlines()
    if "quay=3" not in lines or "mo_cua=8h" not in lines:
        raise Miss("/etc/thu-ngan.conf bị mất dòng. Gõ redo để làm lại.")
    if not any(re.fullmatch(r"thue=\d+(\.\d+)?", line) for line in lines):
        raise Miss("/etc/thu-ngan.conf chưa có dòng thue= với một số. Viết liền, không có dấu cách quanh dấu =.")
