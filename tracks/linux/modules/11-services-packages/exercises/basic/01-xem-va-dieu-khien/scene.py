from linuxkit import Miss, expect_text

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


IDLE = "import time\nwhile True: time.sleep(3600)"
SIMPLE = "[Unit]\nDescription={what}\n\n[Service]\nExecStart=/usr/local/bin/{name}\n{more}\n[Install]\nWantedBy=multi-user.target\n"


def _service(room, name, what, body=IDLE, more=""):
    _program(room, f"/usr/local/bin/{name}", body)
    _unit(room, f"{name}.service", SIMPLE.format(what=what, name=name, more=more))


def setup_bat_ngay(room, rng):
    _service(room, "may-in", "Hàng đợi máy in")
    room.run("systemctl daemon-reload")
    return {}


def check_bat_ngay(room, facts, shell):
    if _state(room, "may-in") != "active":
        raise Miss(f"may-in chưa chạy, trạng thái đang là {_state(room, 'may-in')}.")
    if _enabled(room, "may-in") != "enabled":
        raise Miss("may-in đang chạy, nhưng khởi động lại máy thì nó sẽ không tự chạy.")


def setup_tat_han(room, rng):
    _service(room, "quang-cao", "Hiện quảng cáo")
    room.run("systemctl daemon-reload; systemctl enable --now quang-cao")
    return {}


def check_tat_han(room, facts, shell):
    if _state(room, "quang-cao") == "active":
        raise Miss("quang-cao vẫn đang chạy.")
    if _enabled(room, "quang-cao") == "enabled":
        raise Miss("quang-cao đã tắt, nhưng khởi động lại máy thì nó lại chạy.")


def setup_dang_hong(room, rng):
    names = rng.sample(["gui-thu", "sao-luu", "tinh-cong", "in-tem", "dem-kho", "xuat-bao-cao"], 5)
    for index, name in enumerate(names):
        _service(room, name, f"Dịch vụ {name}", "import sys; print('không mở được tệp dữ liệu'); sys.exit(3)" if index == 0 else IDLE)
    room.run('systemctl daemon-reload; systemctl start "$@"; sleep 0.5; systemctl stop "$2"', *names)
    return {"_dung": names[0]}


def check_dang_hong(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == f"{facts['_dung']}.service":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


RELOAD = """import signal, time
def nap(*_):
    gia = [d.split('=')[1].strip() for d in open('/etc/bao-gia.conf') if d.startswith('gia')]
    open('/run/bao-gia', 'w').write(gia[0] if gia else '?')
signal.signal(signal.SIGHUP, nap)
nap()
while True: time.sleep(3600)"""


def setup_nap_lai(room, rng):
    old, new = rng.sample(range(10, 99), 2)
    room.put({"/etc/bao-gia.conf": f"# giá hôm nay\ngia={old}\nlam_tron=co\n"}, owner="root")
    _service(room, "bao-gia", "Bảng giá", RELOAD, "ExecReload=/bin/kill -HUP $MAINPID\n")
    room.run("systemctl daemon-reload; systemctl enable --now bao-gia; sleep 0.5")
    return {"gia": new, "_pid": _show(room, "bao-gia", "MainPID")}


def check_nap_lai(room, facts, shell):
    if f"gia={facts['gia']}" not in room.read("/etc/bao-gia.conf").replace(" ", "").splitlines():
        raise Miss("/etc/bao-gia.conf chưa có giá mới.")
    if _show(room, "bao-gia", "MainPID") != facts["_pid"]:
        raise Miss("bao-gia đã bị dừng hoặc khởi động lại, đề yêu cầu nó chạy liên tục. Gõ redo để làm lại.")
    using = room.read("/run/bao-gia").strip()
    if using != str(facts["gia"]):
        raise Miss(f"Dịch vụ vẫn đang dùng giá {using}.")


def setup_chay_bang_ai(room, rng):
    owner = rng.choice(["www-data", "nobody", "daemon", "games", "backup"])
    _service(room, "phuc-vu", "Phục vụ trang", IDLE, f"User={owner}\n")
    room.run("systemctl daemon-reload; systemctl start phuc-vu")
    return {"_dung": owner}


def check_chay_bang_ai(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_cam_bat(room, rng):
    room.put({"/lib/systemd/system/dong-bo-cu.service": SIMPLE.format(what="Đồng bộ kiểu cũ", name="dong-bo-cu", more="")}, owner="root")
    _program(room, "/usr/local/bin/dong-bo-cu", IDLE)
    room.run("systemctl daemon-reload; systemctl enable --now dong-bo-cu")
    return {}


def check_cam_bat(room, facts, shell):
    if _state(room, "dong-bo-cu") == "active":
        raise Miss("dong-bo-cu vẫn đang chạy.")
    if _show(room, "dong-bo-cu", "LoadState") != "masked":
        raise Miss("dong-bo-cu đã tắt, nhưng vẫn start lại được.")
