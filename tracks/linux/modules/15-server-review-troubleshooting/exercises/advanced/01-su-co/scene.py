import time
from datetime import datetime, timedelta

from linuxkit import Miss, expect_text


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


def _healthy(room):
    """Trang mở được, và vẫn mở được sau khi khởi động lại cả ba dịch vụ."""
    if (out := _page(room)) != "san sang sach":
        raise Miss(f"http://127.0.0.1/ vẫn chưa đúng, đang trả về: {out[:80] or 'không gì cả'}")
    for name in ("kho-hang", "ung-dung", "cua-truoc"):
        if _show(room, name, "UnitFileState") != "enabled":
            raise Miss(f"Trang mở được, nhưng {name} sẽ không tự chạy khi khởi động máy.")
    room.run("systemctl daemon-reload; systemctl reset-failed kho-hang ung-dung cua-truoc; systemctl restart kho-hang ung-dung cua-truoc || true")
    if (out := _page(room)) != "san sang sach":
        raise Miss(f"Khởi động lại ba dịch vụ thì trang hỏng trở lại: {out[:80] or 'không gì cả'}")


def setup_trang_502(room, rng):
    fault = rng.choice(["cong-lech", "kho-sai", "kho-chet", "quyen-du-lieu", "cau-hinh-khong-doc", "cua-truoc-sai"])
    app, front = "/etc/ban-sach/ung-dung.conf", "/etc/ban-sach/cua-truoc.conf"
    files = {"cong-lech": {app: GOOD[app].replace("cong=8000", "cong=8080")}, "kho-sai": {app: GOOD[app].replace("5001", "5010")}, "cua-truoc-sai": {front: GOOD[front].replace("127.0.0.1:8000", "127.0.0.1:8001")}}.get(fault, {})
    _shop(room, files, start=False)
    fixes = {
        "cong-lech": "sudo sed -i 's/^cong=.*/cong=8000/' /etc/ban-sach/ung-dung.conf; sudo systemctl restart ung-dung",
        "kho-sai": "sudo sed -i 's/5010/5001/' /etc/ban-sach/ung-dung.conf; sudo systemctl restart ung-dung",
        "kho-chet": "sudo systemctl enable --now kho-hang",
        "quyen-du-lieu": "sudo chown -R bansach: /var/lib/ban-sach; sudo systemctl restart ung-dung",
        "cau-hinh-khong-doc": "sudo chmod 644 /etc/ban-sach/ung-dung.conf; sudo systemctl restart ung-dung",
        "cua-truoc-sai": "sudo sed -i 's/8001/8000/' /etc/ban-sach/cua-truoc.conf; sudo systemctl restart cua-truoc",
    }
    room.run({"kho-chet": "systemctl disable -q kho-hang", "quyen-du-lieu": "touch /var/lib/ban-sach/phien; chown -R root: /var/lib/ban-sach", "cau-hinh-khong-doc": "chmod 600 /etc/ban-sach/ung-dung.conf"}.get(fault, "true"))
    room.run("systemctl start ung-dung cua-truoc; [ \"$1\" = kho-chet ] || systemctl start kho-hang; sleep 0.8; curl -s http://127.0.0.1/ > /dev/null || true", fault)
    return {"_loi": fault, "_sua": fixes[fault]}


def check_trang_502(room, facts, shell):
    _healthy(room)


NOISY = """import time
ch = dict(d.strip().split('=', 1) for d in open('/etc/theo-doi.conf') if '=' in d)
f = open('/var/lib/ban-sach/theo-doi/chi-tiet.log', 'a')
while True:
    try:
        f.write('kiểm tra: tốt\\n' if ch['muc'] != 'debug' else 'x' * 4000000); f.flush()
    except OSError: pass
    time.sleep(float(ch['cho']))"""


def setup_dia_day_lai(room, rng):
    room.run("mkdir -p /var/lib/ban-sach; truncate -s 120M /var/lib/du-lieu.img; mkfs.ext4 -q -m 0 /var/lib/du-lieu.img; echo '/var/lib/du-lieu.img /var/lib/ban-sach ext4 loop 0 0' >> /etc/fstab; systemctl daemon-reload; mount /var/lib/ban-sach; mkdir -p /var/lib/ban-sach/theo-doi /var/lib/ban-sach/anh")
    _shop(room)
    room.run("cd /var/lib/ban-sach; head -c 9M /dev/urandom > don-hang.db; for i in 1 2 3; do head -c 2M /dev/urandom > anh/$i.jpg; done; md5sum don-hang.db anh/* > /root/bam")
    level = rng.choice(["debug"])
    room.put({"/etc/theo-doi.conf": f"# mức ghi: info hoặc debug\nmuc={level}\n# số giây giữa hai lần kiểm tra\ncho=1\n"}, owner="root")
    _program(room, "theo-doi", NOISY)
    room.run("head -c 200M /dev/zero > /var/lib/ban-sach/theo-doi/chi-tiet.log.1 2> /dev/null; head -c 1M /dev/zero | tr '\\\\0' x > /dev/null; true")
    _unit(room, "theo-doi")
    room.run("systemctl restart ung-dung; sleep 2; true")
    if _sh(room, "curl -s -m 5 http://127.0.0.1/") == "san sang sach":
        raise RuntimeError("đĩa đầy mà trang vẫn mở được")
    return {}


def check_dia_day_lai(room, facts, shell):
    if _sh(room, "cd /var/lib/ban-sach && md5sum --quiet -c /root/bam 2>&1"):
        raise Miss("don-hang.db hoặc ảnh trong anh/ đã mất hay bị đổi. Gõ redo để làm lại.")
    if not _sh(room, "findmnt -rno SOURCE -M /var/lib/ban-sach"):
        raise Miss("/var/lib/ban-sach không còn được gắn.")

    def used():
        return int(_sh(room, "sync; df --output=used -BK /var/lib/ban-sach | tail -1").rstrip("K"))

    before = used()
    if before > 60 * 1024:
        raise Miss(f"/var/lib/ban-sach vẫn đang dùng {before // 1024} MB trên khoảng 110 MB.")
    time.sleep(4)
    if used() - before > 2048:
        raise Miss(f"Chỗ trống đang mất dần: {(used() - before) // 1024} MB trong bốn giây. Vài phút nữa lại đầy.")
    if _show(room, "theo-doi", "ActiveState") != "active":
        raise Miss("Dịch vụ theo-doi không chạy. Công ty vẫn cần nó, chỉ không cần nó ghi quá nhiều.")
    room.run("systemctl stop theo-doi")
    before = used()
    room.run("systemctl start theo-doi")
    time.sleep(3)
    if used() - before > 2048:
        raise Miss("Khởi động lại theo-doi thì nó lại ghi ồ ạt như cũ.")
    _healthy(room)


def setup_sau_khoi_dong(room, rng):
    fault = rng.choice(["dich-vu", "dia"])
    note = "Người trực cũ ghi lại:\n- 12/3: chuyển kho hàng sang bản mới, bật bằng systemctl start kho-hang\n- 2/4: ổ cũ chậm quá, đã chuyển /var/lib/ban-sach sang volume riêng ở /var/lib/ban-sach.img\n- còn việc gì thì hỏi tôi\n"
    room.put({"/srv/ghi-chu.txt": note}, owner="root")
    _shop(room, start=False)
    script = """
    truncate -s 100M /var/lib/ban-sach.img; mkfs.ext4 -q /var/lib/ban-sach.img; mount -o loop /var/lib/ban-sach.img /var/lib/ban-sach; echo "đơn 1" > /var/lib/ban-sach/don-hang.db; chown -R bansach: /var/lib/ban-sach
    """
    room.run(script)
    if fault == "dia":
        room.run("umount /var/lib/ban-sach; chown root: /var/lib/ban-sach; chmod 700 /var/lib/ban-sach")
    else:
        room.run("echo '/var/lib/ban-sach.img /var/lib/ban-sach ext4 loop 0 0' >> /etc/fstab; systemctl daemon-reload; systemctl disable -q kho-hang")
    room.run("systemctl start ung-dung cua-truoc; [ \"$1\" = dich-vu ] || systemctl start kho-hang; sleep 0.8; true", fault)
    return {"_loi": fault, "_sua": {"dich-vu": "sudo systemctl enable --now kho-hang", "dia": "echo '/var/lib/ban-sach.img /var/lib/ban-sach ext4 loop 0 0' | sudo tee -a /etc/fstab; sudo systemctl daemon-reload; sudo mount -a; sudo systemctl restart ung-dung"}[fault]}


def check_sau_khoi_dong(room, facts, shell):
    if _sh(room, "cat /var/lib/ban-sach/don-hang.db") != "đơn 1":
        raise Miss("/var/lib/ban-sach không có dữ liệu cũ: ứng dụng đang nhìn vào một thư mục trống.")
    active = [name for name in ("kho-hang", "ung-dung", "cua-truoc") if _show(room, name, "ActiveState") in ("active", "activating")]
    room.run("systemctl stop ung-dung cua-truoc kho-hang; sleep 0.3; umount -l /var/lib/ban-sach; systemctl daemon-reload; mount -a 2> /dev/null; u=$(systemd-escape -p --suffix=mount /var/lib/ban-sach); [ \"$(systemctl is-enabled $u 2> /dev/null)\" != enabled ] || systemctl start $u || true")
    kept = _sh(room, "cat /var/lib/ban-sach/don-hang.db 2> /dev/null") == "đơn 1"
    if not kept:
        room.run("mount -o loop /var/lib/ban-sach.img /var/lib/ban-sach")
    started = [name for name in ("kho-hang", "ung-dung", "cua-truoc") if _show(room, name, "UnitFileState") == "enabled"]
    room.run('[ $# = 0 ] || systemctl start "$@" || true', *active)
    if not kept:
        raise Miss("Thử làm như lúc khởi động thì /var/lib/ban-sach không được gắn lại.")
    if len(started) < 3:
        raise Miss("Thử làm như lúc khởi động thì có dịch vụ không tự lên.")
    _healthy(room)


def setup_lai_hong(room, rng):
    _shop(room)
    wrong = GOOD["/etc/ban-sach/ung-dung.conf"].replace("5001", "5100")
    source = rng.choice(["/srv/cau-hinh", "/opt/dong-bo/mau", "/usr/local/share/cau-hinh"])
    room.put({f"{source}/ban-sach/ung-dung.conf": wrong, f"{source}/ban-sach/cua-truoc.conf": GOOD["/etc/ban-sach/cua-truoc.conf"], f"{source}/issue.net": "May cua quan\n"}, owner="root")
    timer = rng.choice(["dong-bo-cau-hinh", "cau-hinh-chung", "nap-lai"])
    room.put({f"/usr/local/bin/{timer}": f"#!/bin/bash\nfor f in $(cd {source} && find . -type f); do\n    cmp -s \"{source}/$f\" \"/etc/$f\" && continue\n    cat \"{source}/$f\" > \"/etc/$f\"\n    echo \"đã cập nhật /etc/${{f#./}}\"\n    case $f in ./ban-sach/*) systemctl restart ung-dung cua-truoc ;; esac\ndone\n"}, owner="root", mode=0o755)
    room.put({f"/etc/systemd/system/{timer}.service": f"[Service]\nType=oneshot\nExecStart=/usr/local/bin/{timer}\n", f"/etc/systemd/system/{timer}.timer": "[Timer]\nOnActiveSec=1\nOnUnitActiveSec=8\nAccuracySec=100ms\n\n[Install]\nWantedBy=timers.target\n"}, owner="root")
    room.run('systemctl daemon-reload; systemctl enable -q --now "$1.timer"; systemctl start "$1.service"', timer)
    return {"_nguon": source, "_timer": timer}


def check_lai_hong(room, facts, shell):
    timer, source = facts["_timer"], facts["_nguon"]
    if (out := _page(room)) != "san sang sach":
        raise Miss(f"http://127.0.0.1/ vẫn chưa đúng, đang trả về: {out[:80] or 'không gì cả'}")
    if _show(room, f"{timer}.timer", "ActiveState") != "active" or _show(room, f"{timer}.timer", "UnitFileState") != "enabled":
        raise Miss("Việc đồng bộ cấu hình của công ty đã bị tắt.")
    room.run('echo thu > /etc/issue.net; systemctl start "$1.service"', timer)
    if room.read("/etc/issue.net") != "May cua quan\n":
        raise Miss("Việc đồng bộ cấu hình không còn cập nhật các tệp khác nữa.")
    room.run("systemctl restart ung-dung; sleep 0.5")
    if (out := _page(room)) != "san sang sach":
        raise Miss("Cho đồng bộ chạy thêm một lần thì trang lại hỏng.")
    pid = _show(room, "ung-dung", "MainPID")
    time.sleep(9)
    if _show(room, "ung-dung", "MainPID") != pid:
        raise Miss("Trang mở được, nhưng cứ mỗi lần đồng bộ là ung-dung lại bị khởi động lại.")


def setup_hong_dau_tien(room, rng):
    names = rng.sample(["luu-tru", "xep-hang", "thanh-toan", "gui-thu", "tim-kiem", "trang-chu"], 6)
    first, victims, stray = names[0], names[1:4], names[4]
    now = datetime.strptime(room.run("date '+%F %T'").strip(), "%Y-%m-%d %H:%M:%S")
    rows = [(-55, stray, 3, "không đọc được ảnh đại diện"), (-50, names[5], 4, "chậm hơn thường lệ"), (-38, stray, 3, "không đọc được ảnh đại diện")]
    rows += [(-24.5, first, 4, "đĩa sắp hết chỗ"), (-24, first, 3, "không ghi được: No space left on device")]
    for index, name in enumerate(victims):
        for turn in range(rng.randint(5, 14)):
            rows.append((-23.5 + index * 0.6 + turn * 1.4, name, rng.choice([3, 3, 2]), f"không gọi được {first if index == 0 else victims[index - 1]}: hết thời gian chờ"))
    rows += [(-20 + turn * 5, first, 3, "không ghi được: No space left on device") for turn in range(3)]
    rows += [(minute, name, 6, "vẫn chạy") for minute in range(-58, -1, 3) for name in names[:5]]
    rows.sort()
    room.run("systemctl stop systemd-timesyncd; systemctl stop systemd-journald.socket systemd-journald-dev-log.socket systemd-journald; rm -rf /var/log/journal/* /run/log/journal/*; date -s \"$1\" > /dev/null; systemctl start systemd-journald", f"{now - timedelta(minutes=59):%F %T}")
    lines = "\n".join(f"{now + timedelta(minutes=minute):%F %T}|{name}|{level}|{text}" for minute, name, level, text in rows)
    room.run('while IFS="|" read -r luc ten muc tin; do date -s "$luc" > /dev/null; logger -t "$ten" -p "user.$muc" -- "$tin"; sleep 0.01; done <<< "$1"; date -s "$2" > /dev/null; journalctl --sync', lines, f"{now:%F %T}")
    return {"_dung": first}


def check_hong_dau_tien(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
