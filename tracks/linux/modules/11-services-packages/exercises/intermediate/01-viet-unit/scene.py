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


def _at_boot(room, unit):
    """Unit nằm trong những thứ được kéo theo khi khởi động tới mốc mặc định."""
    return unit in room.run("systemctl list-dependencies --plain --no-pager default.target").split()


def setup_viet_unit(room, rng):
    room.run("useradd -r -s /usr/sbin/nologin dem")
    _program(room, "/opt/dem-khach/chay.py", "import time\nn = 0\nwhile True:\n    n += 1\n    print('khách thứ', n)\n    time.sleep(5)")
    return {}


def check_viet_unit(room, facts, shell):
    if _show(room, "dem-khach", "LoadState") != "loaded":
        raise Miss("systemd chưa biết dịch vụ dem-khach, hoặc tệp unit có lỗi.")
    if _state(room, "dem-khach") != "active":
        raise Miss(f"dem-khach chưa chạy, trạng thái đang là {_state(room, 'dem-khach')}.")
    pid = _show(room, "dem-khach", "MainPID")
    if "/opt/dem-khach/chay.py" not in room.run('tr "\\0" " " < "/proc/$1/cmdline"', pid):
        raise Miss("Dịch vụ đang chạy nhưng không phải chương trình /opt/dem-khach/chay.py.")
    owner = room.run('stat -c %U "/proc/$1"', pid).strip()
    if owner != "dem":
        raise Miss(f"dem-khach đang chạy dưới user {owner}.")
    if _enabled(room, "dem-khach") != "enabled":
        raise Miss("dem-khach sẽ không tự chạy khi khởi động máy.")
    if not _at_boot(room, "dem-khach.service"):
        raise Miss("dem-khach gắn vào một mốc mà quá trình khởi động không đi qua. Xem lại WantedBy.")


UNIT = "[Unit]\nDescription={what}\n\n[Service]\nExecStart=/usr/local/bin/{name}\n\n[Install]\nWantedBy=multi-user.target\n"


def setup_tu_len_lai(room, rng):
    _program(room, "/usr/local/bin/chap-chon", "import time\nwhile True: time.sleep(3600)")
    _unit(room, "chap-chon.service", UNIT.format(what="Dịch vụ chập chờn", name="chap-chon"))
    room.run("systemctl daemon-reload; systemctl enable --now chap-chon")
    return {}


def check_tu_len_lai(room, facts, shell):
    if _show(room, "chap-chon", "NeedDaemonReload") == "yes":
        raise Miss("Tệp unit đã sửa nhưng systemd vẫn đang dùng bản cũ.")
    if _state(room, "chap-chon") != "active":
        raise Miss(f"chap-chon không chạy, trạng thái đang là {_state(room, 'chap-chon')}.")
    policy = _show(room, "chap-chon", "Restart")
    if policy not in ("on-failure", "always"):
        raise Miss(f"Restart đang là {policy}: còn kiểu chết bất thường mà systemd không bật nó lại.")
    if re.fullmatch(r"0|\d+(ms|us)", _show(room, "chap-chon", "RestartUSec")):
        raise Miss("systemd bật lại ngay tức khắc, chưa chờ vài giây.")
    before = _show(room, "chap-chon", "MainPID")
    room.run('kill -9 "$1"', before)
    end = time.monotonic() + 15
    while time.monotonic() < end:
        time.sleep(0.5)
        pid = _show(room, "chap-chon", "MainPID")
        if pid not in ("0", before) and _state(room, "chap-chon") == "active":
            return
    raise Miss("Thử giết chap-chon, sau 15 giây nó vẫn chưa sống lại.")


def setup_bien_moi_truong(room, rng):
    name = rng.choice(["Binh Minh", "Sach Cu", "Goc Doc", "May Trang"])
    room.put({"/etc/chao.env": f'TEN_QUAN="{name}"\n'}, owner="root")
    _program(room, "/usr/local/bin/chao", "import os, time\nopen('/run/chao.txt', 'w').write(os.environ.get('TEN_QUAN', '(chưa có tên)') + '\\n')\nwhile True: time.sleep(3600)")
    _unit(room, "chao.service", UNIT.format(what="Lời chào", name="chao"))
    room.run("systemctl daemon-reload; systemctl enable --now chao; sleep 0.3")
    return {"_dung": name}


def check_bien_moi_truong(room, facts, shell):
    if _state(room, "chao") != "active":
        raise Miss(f"chao không chạy, trạng thái đang là {_state(room, 'chao')}.")
    if "/etc/chao.env" not in _show(room, "chao", "EnvironmentFiles"):
        raise Miss("Dịch vụ chao chưa dùng tệp /etc/chao.env.")
    time.sleep(0.3)
    if room.read("/run/chao.txt").strip() != facts["_dung"]:
        raise Miss(f"/run/chao.txt đang ghi {room.read('/run/chao.txt').strip()!r}: dịch vụ đang chạy vẫn chưa có biến mới.")


def setup_chinh_them(room, rng):
    _program(room, "/usr/local/bin/nen-anh", "import time\nwhile True: time.sleep(3600)")
    room.put({"/lib/systemd/system/nen-anh.service": UNIT.format(what="Nén ảnh", name="nen-anh")}, owner="root")
    room.run("systemctl daemon-reload; systemctl enable --now nen-anh")
    return {"muc": rng.choice([5, 10, 15]), "_goc": room.read("/lib/systemd/system/nen-anh.service")}


def check_chinh_them(room, facts, shell):
    path = "/lib/systemd/system/nen-anh.service"
    if not room.exists(path) or room.read(path) != facts["_goc"]:
        raise Miss(f"{path} đã bị sửa, lần nâng cấp sau sẽ mất thay đổi. Gõ redo để làm lại.")
    if _state(room, "nen-anh") != "active":
        raise Miss(f"nen-anh không chạy, trạng thái đang là {_state(room, 'nen-anh')}.")
    nice = room.run('ps -o ni= -p "$1"', _show(room, "nen-anh", "MainPID")).strip()
    if nice != str(facts["muc"]):
        raise Miss(f"Tiến trình nen-anh đang có độ nice {nice}.")
    if _show(room, "nen-anh", "Nice") != str(facts["muc"]):
        raise Miss("Độ nice đúng rồi, nhưng chỉ cho lần chạy này: khởi động lại dịch vụ là mất.")


def setup_moi_ngay(room, rng):
    _program(room, "/usr/local/bin/don-rac", "open('/run/da-don', 'a').write('x')")
    return {"gio": f"{rng.randint(1, 5):02}:{rng.choice([10, 20, 30, 45])}"}


def check_moi_ngay(room, facts, shell):
    if _show(room, "don-rac.timer", "LoadState") != "loaded":
        raise Miss("systemd chưa biết don-rac.timer, hoặc tệp có lỗi.")
    if _show(room, "don-rac.service", "LoadState") != "loaded":
        raise Miss("systemd chưa biết don-rac.service, hoặc tệp có lỗi.")
    if _state(room, "don-rac.timer") != "active":
        raise Miss("don-rac.timer chưa được bật.")
    if _enabled(room, "don-rac.timer") != "enabled":
        raise Miss("don-rac.timer sẽ không tự bật khi khởi động máy.")
    if not _at_boot(room, "don-rac.timer"):
        raise Miss("don-rac.timer gắn vào một mốc mà quá trình khởi động không đi qua. Xem lại WantedBy.")
    calendar = room.run("systemctl show -p TimersCalendar --value don-rac.timer")
    if f"OnCalendar=*-*-* {facts['gio']}:00" not in calendar:
        raise Miss(f"Lịch của timer đang là: {calendar.strip() or 'trống'}")
    if _show(room, "don-rac.timer", "Persistent") != "yes":
        raise Miss("Máy tắt đúng lúc đó thì lần chạy ấy bị bỏ qua luôn.")
    if _show(room, "don-rac.timer", "Unit") != "don-rac.service":
        raise Miss(f"Timer đang gọi {_show(room, 'don-rac.timer', 'Unit')}.")
    room.run("rm -f /run/da-don; systemctl start don-rac.service || true; sleep 0.3")
    if not room.exists("/run/da-don"):
        raise Miss("Chạy don-rac.service thì script don-rac không chạy xong.")
