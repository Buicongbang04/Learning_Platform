import time

from linuxkit import Miss, expect_text


def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _ns(room, pid, kind):
    return _sh(room, 'readlink "/proc/$1/ns/$2"', pid, kind)


IDLE = "#!/usr/bin/python3\nimport sys, time\nwhile True: time.sleep(1000)\n"


def _pid(room, name):
    return _sh(room, 'pgrep -x "$1" | head -1', name)


def _service(room, name, body="sleep 1000 while 1;", *more):
    room.put({f"/usr/local/bin/{name}": f"#!/usr/bin/perl\n{body}\n", f"/etc/systemd/system/{name}.service": "\n".join(["[Service]", f"ExecStart=/usr/local/bin/{name}", *more, "[Install]", "WantedBy=multi-user.target", ""])}, owner="root", mode=0o755)
    room.run('chmod 644 "/etc/systemd/system/$1.service"; systemctl daemon-reload; systemctl enable -q "$1"; systemctl start "$1" || true', name)


def _show(room, unit, field):
    return _sh(room, 'systemctl show -p "$2" --value -- "$1"', unit, field)


def setup_nang_tep(room, rng):
    _service(room, "thu-anh", "sleep 1000 while 1;", f"LimitNOFILE={rng.choice([256, 512])}")
    return {"_pid": _show(room, "thu-anh", "MainPID")}


def check_nang_tep(room, facts, shell):
    if _show(room, "thu-anh", "MainPID") != facts["_pid"]:
        raise Miss("Tiến trình thu-anh đã bị khởi động lại, không còn là tiến trình lúc đầu. Gõ redo để làm lại.")
    soft, hard = _sh(room, "awk '/^Max open files/ {print $4, $5}' \"/proc/$1/limits\"", facts["_pid"]).split()
    if (soft, hard) != ("4096", "4096"):
        raise Miss(f"Giới hạn của thu-anh đang là {soft} (mềm) và {hard} (cứng).")


def setup_thuoc_ve(room, rng):
    names = rng.sample(["in-tem", "gui-thu", "doi-soat", "sao-luu"], 3)
    room.put({"/usr/local/bin/lam-viec": "#!/usr/bin/perl\nfork; sleep 1000 while 1;\n"}, owner="root", mode=0o755)
    for name in names:
        room.run('printf "[Service]\\nExecStart=/usr/local/bin/lam-viec\\n" > "/etc/systemd/system/$1.service"; systemctl daemon-reload; systemctl start "$1"', name)
    time.sleep(0.3)
    child = _sh(room, 'pgrep -P "$(systemctl show -p MainPID --value "$1")"', names[0])
    return {"pid": child, "_dung": names[0]}


def check_thuoc_ve(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == facts["_dung"] + ".service":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_tu_tao(room, rng):
    room.put({"/usr/local/bin/nha-khach": "#!/usr/bin/perl\nsleep 1000 while 1;\n"}, owner="root", mode=0o755)
    room.run("systemd-run -q --collect --unit=chay-nha-khach /usr/local/bin/nha-khach; sleep 0.3")
    return {"ten": rng.choice(["khach", "thu", "hop"]), "mb": rng.choice([100, 200, 300]), "so": rng.choice([20, 50]), "_pid": _pid(room, "nha-khach")}


def check_tu_tao(room, facts, shell):
    if _pid(room, "nha-khach") != facts["_pid"]:
        raise Miss("Tiến trình nha-khach lúc đầu không còn chạy. Gõ redo để làm lại.")
    base = f"/sys/fs/cgroup/{facts['ten']}"
    if _sh(room, '[ -d "$1" ] && echo co', base) != "co":
        raise Miss(f"Chưa có cgroup {base}.")
    memory, tasks = (_sh(room, 'cat "$1" 2> /dev/null', f"{base}/{name}") for name in ("memory.max", "pids.max"))
    if memory not in (str(facts["mb"] * 2**20), str(facts["mb"] * 10**6 // 4096 * 4096)):
        raise Miss(f"Trần RAM đang là {memory or 'chưa có'}" + (f", tức {int(memory) // 2**20} MB." if memory.isdigit() else "."))
    if tasks != str(facts["so"]):
        raise Miss(f"Số tiến trình tối đa đang là {tasks or 'chưa có'}.")
    if facts["_pid"] not in _sh(room, 'cat "$1/cgroup.procs"', base).split():
        raise Miss(f"nha-khach chưa nằm trong {base}, mà ở {_sh(room, 'cat /proc/$1/cgroup', facts['_pid'])}.")


def setup_cpu_dich_vu(room, rng):
    _service(room, "nen-phim", "1 while 1;")
    return {"pt": rng.choice([20, 30, 50]), "_pid": _show(room, "nen-phim", "MainPID")}


def check_cpu_dich_vu(room, facts, shell):
    def quota():
        limit, period = (_sh(room, "cat /sys/fs/cgroup/system.slice/nen-phim.service/cpu.max 2> /dev/null") or "max 1").split()
        return "không giới hạn" if limit == "max" else f"{int(limit) * 100 // int(period)}%"

    if _show(room, "nen-phim", "MainPID") != facts["_pid"]:
        raise Miss("nen-phim đã bị khởi động lại hoặc đã dừng. Gõ redo để làm lại.")
    if quota() != f"{facts['pt']}%":
        raise Miss(f"Phần CPU mà nen-phim được dùng đang là: {quota()}.")
    room.run("rm -rf /run/systemd/system.control /run/systemd/system/nen-phim.service.d; systemctl daemon-reload; systemctl restart nen-phim; sleep 0.3")
    facts["_pid"] = _show(room, "nen-phim", "MainPID")
    if quota() != f"{facts['pt']}%":
        room.run('systemctl set-property --runtime nen-phim "CPUQuota=$1%"', str(facts["pt"]))
        raise Miss("Bây giờ thì đúng, nhưng khởi động lại máy là giới hạn đó mất.")


def setup_ai_het_ram(room, rng):
    names = rng.sample(["viec-a", "viec-b", "viec-c"], 3)
    grow = "my @k; while (1) { push @k, 'x' x 5000000; select undef, undef, undef, 0.02; }"
    _service(room, names[0], grow, "MemoryMax=60M", "MemorySwapMax=0")
    _service(room, names[1], "print STDERR qq(dang dung nhieu RAM, sap het bo nho\\n); sleep 1000 while 1;", "MemoryMax=60M")
    _service(room, names[2], "sleep 1; die qq(Out of memory!\\n);")
    room.run('sleep 1.5; systemctl kill -s KILL "$1"; sleep 0.3', names[1])
    if _show(room, names[0], "Result") != "oom-kill":
        raise RuntimeError(f"Result: {_show(room, names[0], 'Result')}")
    return {"_dung": names[0]}


def check_ai_het_ram(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == facts["_dung"] + ".service":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")
