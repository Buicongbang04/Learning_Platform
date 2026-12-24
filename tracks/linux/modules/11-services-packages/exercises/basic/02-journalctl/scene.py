from datetime import datetime, timedelta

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


LOGGER = "[Unit]\nDescription={name}\n\n[Service]\nType=oneshot\nRemainAfterExit=yes\nExecStart=/usr/local/bin/{name}\n"


def _talk(room, name, lines, fail=False):
    """Một dịch vụ in các dòng (mức, nội dung) vào journal rồi dừng."""
    body = "import sys\n" + "".join(f"print({f'<{level}>{text}'!r})\n" for level, text in lines) + ("sys.exit(1)" if fail else "")
    _program(room, f"/usr/local/bin/{name}", body)
    _unit(room, f"{name}.service", LOGGER.format(name=name))
    room.run('systemctl daemon-reload; systemctl start "$1" || true; journalctl --sync', name)


def setup_ma_loi(room, rng):
    codes = [f"E-{n}" for n in rng.sample(range(1000, 9999), 3)]
    noise = [(6, f"đã thu đơn {n}") for n in rng.sample(range(100, 999), 25)]
    _talk(room, "in-hoa-don", [*noise[:5], (3, f"dừng vì lỗi {codes[1]}")], fail=True)
    _talk(room, "thu-tien", [*noise, (3, f"không nối được ngân hàng, mã {codes[0]}"), (6, "đang dọn dẹp")], fail=True)
    _talk(room, "doi-soat", [(4, f"cảnh báo {codes[2]}")])
    return {"_dung": codes[0]}


def check_ma_loi(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_dem_loi(room, rng):
    bad = [(rng.choice([3, 3, 2]), f"không giao được đơn {n}") for n in rng.sample(range(100, 999), rng.randint(8, 25))]
    good = [(6, f"giao xong đơn {n}") for n in rng.sample(range(100, 999), 40)] + [(6, "0 error trong ca này")] * 3 + [(4, "error nhỏ, thử lại")] * 5
    lines = bad + good
    rng.shuffle(lines)
    _talk(room, "giao-hang", lines)
    _talk(room, "khac", [(3, "hỏng")] * 4)
    return {"_dung": len(bad)}


def check_dem_loi(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_khoang_gio(room, rng):
    now = datetime.strptime(room.run("date '+%F %T'").strip(), "%Y-%m-%d %H:%M:%S")
    day = now.replace(hour=0, minute=0, second=0)
    start = rng.randint(9 * 60, 16 * 60)
    end = start + rng.randint(20, 90)
    minutes = sorted({*rng.sample(range(7 * 60, 19 * 60), 45), start + 1, end - 1, start - 1, end + 1})
    codes = rng.sample(range(1000, 9999), len(minutes))
    _program(room, "/usr/local/bin/cua-hang", "import sys\nfor d in sys.stdin: print(d.strip(), flush=True)")
    lines = "\n".join(f"{(day + timedelta(minutes=minute, seconds=30)):%F %T}|khách K{code} vào xem" for minute, code in zip(minutes, codes))
    _unit(room, "cua-hang.service", "[Unit]\nDescription=Cửa hàng\n\n[Service]\nExecStart=/usr/local/bin/cua-hang\nStandardInput=file:/run/cua-hang.vao\n")
    room.run("mkfifo /run/cua-hang.vao; systemctl daemon-reload; systemctl stop systemd-timesyncd; date -s \"$3\" > /dev/null; systemctl stop systemd-journald.socket systemd-journald-dev-log.socket systemd-journald; rm -rf /var/log/journal/* /run/log/journal/*; systemctl start systemd-journald; exec 9<> /run/cua-hang.vao; systemctl start cua-hang; sleep 0.3; while IFS='|' read -r luc tin; do date -s \"$luc\" > /dev/null; echo \"$tin\" >&9; sleep 0.03; done <<< \"$1\"; date -s \"$2\" > /dev/null; sleep 0.2; journalctl --sync", lines, f"{day + timedelta(hours=20):%F %T}", f"{day + timedelta(hours=6):%F %T}")
    want = [f"K{code}" for minute, code in zip(minutes, codes) if start <= minute < end]
    return {"tu": f"{start // 60:02}:{start % 60:02}", "den": f"{end // 60:02}:{end % 60:02}", "_dung": "".join(f"{code}\n" for code in want)}


def check_khoang_gio(room, facts, shell):
    expect_text(room, "khach.txt", facts["_dung"])


def setup_lan_truoc(room, rng):
    last, now = rng.sample(range(1000, 9999), 2)
    body = "import sys\nfor n in range(int(sys.argv[1]) - 5, int(sys.argv[1]) + 1): print('đếm tới', n)"
    _program(room, "/usr/local/bin/dem-so", body)
    unit = "[Unit]\nDescription=Đếm số\n\n[Service]\nType=oneshot\nRemainAfterExit=yes\nExecStart=/usr/local/bin/dem-so {number}\n\n[Install]\nWantedBy=multi-user.target\n"
    _unit(room, "dem-so.service", unit.format(number=last))
    room.run("mkdir -p /var/log/journal; systemd-tmpfiles --create --prefix /var/log/journal; systemctl restart systemd-journald; systemctl daemon-reload; systemctl enable --now dem-so; journalctl --sync")
    _unit(room, "dem-so.service", unit.format(number=now))
    room.run("sync")
    room.reboot()
    room.run("systemctl is-system-running --wait || true")
    return {"_dung": last}


def check_lan_truoc(room, facts, shell):
    expect_text(room, "tra-loi.txt", f"{facts['_dung']}\n")


def setup_gioi_han(room, rng):
    return {"mb": rng.choice([100, 150, 200, 300])}


def check_gioi_han(room, facts, shell):
    lines = room.run("systemd-analyze cat-config systemd/journald.conf").replace(" ", "").splitlines()
    values = [line.split("=")[1] for line in lines if line.startswith("SystemMaxUse=")]
    if not values:
        raise Miss("journald chưa có giới hạn nào về dung lượng trên đĩa.")
    if values[-1] != f"{facts['mb']}M":
        raise Miss(f"SystemMaxUse đang là {values[-1]}.")
    room.run("journalctl --sync")
    used = room.run("journalctl -b -o cat SYSLOG_IDENTIFIER=systemd-journald | grep -oP '^System Journal .* max \\K[0-9.]+[A-Z]' | tail -1").strip()
    if used != f"{facts['mb']}.0M":
        raise Miss(f"Tệp cấu hình có ghi {facts['mb']}M, nhưng journald đang chạy với giới hạn {used}: nó chưa đọc, hoặc không nhận dòng đó.")
