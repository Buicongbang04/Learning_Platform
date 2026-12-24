from linuxkit import expect_text

STAFF = {"lan": "10.0.0.21", "minh": "10.0.0.34", "hoa": "113.161.7.20", "deploy": "10.0.0.9"}


def _log(room, rng):
    """auth.log của sáu ngày; trả về những gì cần để chấm."""
    rows, pid = [], 1000

    def add(day, minute, second, program, text):
        rows.append(f"2026-12-{day:02}T{minute // 60:02}:{minute % 60:02}:{second:02}.{rng.randrange(10**6):06}+07:00 quan-01 {program} {text}")

    def ssh(day, minute, second, text):
        add(day, minute, second, f"sshd[{rng.randint(1000, 99999)}]:", text)

    def address():
        return f"{rng.choice([45, 80, 103, 185, 194, 218])}.{rng.randrange(1, 250)}.{rng.randrange(1, 250)}.{rng.randrange(1, 250)}"

    bots = []
    while len(bots) < 7:
        if (new := address()) not in bots:
            bots.append(new)
    counts = [rng.randint(300, 420), rng.randint(180, 260), *(rng.randint(20, 90) for _ in range(5))]
    fake = rng.sample(["admin", "test", "oracle", "ubuntu", "postgres", "git", "user", "pi", "ftp"], 9)
    weights = [40, 28, 19, 6, 5, 4, 3, 2, 1]
    tally = dict.fromkeys(fake, 0)
    for bot, count in zip(bots, counts):
        for _ in range(count):
            day, minute, second = rng.randint(1, 6), rng.randrange(1440), rng.randrange(60)
            if rng.random() < 0.6:
                name = rng.choices(fake, weights)[0]
                tally[name] += 1
                ssh(day, minute, second, f"Invalid user {name} from {bot} port {rng.randint(1024, 65000)}")
                ssh(day, minute, second, f"Failed password for invalid user {name} from {bot} port {rng.randint(1024, 65000)} ssh2")
            else:
                ssh(day, minute, second, f"Failed password for {rng.choice(['root', *STAFF])} from {bot} port {rng.randint(1024, 65000)} ssh2")
    broken = bots[rng.choice([1, 2, 3])]
    victim = rng.choice(["minh", "hoa"])
    ssh(6, 1439, 58, f"Failed password for {victim} from {broken} port 50122 ssh2")
    ssh(6, 1439, 59, f"Accepted password for {victim} from {broken} port 50122 ssh2")
    logins = [("2026-12-06 23:59", victim, broken)]
    for day in range(1, 7):
        for name, home in STAFF.items():
            for minute in {rng.randint(7 * 60, 21 * 60 + 59) for _ in range(2)} | ({rng.choice([rng.randint(0, 419), rng.randint(22 * 60, 23 * 60 + 50)])} if rng.random() < 0.3 else set()) | ({7 * 60} if day == 2 else {21 * 60 + 59} if day == 3 else set()):
                second = rng.randint(10, 50)
                if rng.random() < 0.25:
                    ssh(day, minute, second - 6, f"Failed password for {name} from {home} port 40000 ssh2")
                ssh(day, minute, second, f"Accepted {rng.choice(['password', 'publickey'])} for {name} from {home} port {rng.randint(1024, 65000)} ssh2" + rng.choice(["", ": ED25519 SHA256:abc"]))
                logins.append((f"2026-12-{day:02} {minute // 60:02}:{minute % 60:02}", name, home, second))
                add(day, minute, second, f"systemd-logind[{pid}]:", f"New session {rng.randint(10, 999)} of user {name}.")
    commands = ["/usr/bin/systemctl restart web", "/usr/bin/apt install htop", "/usr/bin/cat /etc/shadow", "/usr/bin/bash -c 'cd /srv; ls'", "/usr/sbin/useradd -m tam", "/usr/bin/vim /etc/hosts", "/usr/bin/journalctl -u web"]
    ran = {}
    for day in range(1, 7):
        for name in STAFF:
            for order, minute in enumerate(sorted(rng.sample(range(8 * 60, 20 * 60), 4))):
                command = rng.choice(commands)
                refused = rng.choice(["command not allowed ; ", "3 incorrect password attempts ; "]) if order == 2 else ""
                add(day, minute, 0, "sudo:", f"{name:>8} : {refused}TTY=pts/{rng.randrange(4)} ; PWD=/home/{name} ; USER=root ; COMMAND={command}")
                if not refused:
                    add(day, minute, 0, "sudo:", f"pam_unix(sudo:session): session opened for user root(uid=0) by {name}(uid=1001)")
                    ran.setdefault((day, name), []).append(command)
    rows.sort(key=lambda row: row[:19])
    room.put({"/var/log/auth.log": "\n".join(rows) + "\n"}, owner="root", mode=0o640)
    room.run("chgrp adm /var/log/auth.log")
    return bots, broken, victim, tally, ran, rows


def setup_do_nhieu_nhat(room, rng):
    bots, broken, victim, tally, ran, rows = _log(room, rng)
    count = sum("Failed password" in row and f"from {bots[0]} " in row for row in rows)
    return {"_dung": f"{bots[0]} {count}"}


def check_do_nhieu_nhat(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_da_lot(room, rng):
    bots, broken, victim, *_ = _log(room, rng)
    return {"_dung": f"{broken} {victim}", "_ip": broken}


def check_da_lot(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_ten_bi_do(room, rng):
    while True:
        tally = _log(room, rng)[3]
        top = sorted(tally.items(), key=lambda item: -item[1])[:4]
        if len({count for _, count in top}) == 4:
            return {"_dung": "".join(f"{name} {count}\n" for name, count in top[:3])}


def check_ten_bi_do(room, facts, shell):
    expect_text(room, "top.txt", facts["_dung"])


def setup_sudo_lam_gi(room, rng):
    ran = _log(room, rng)[4]
    day, name = rng.randint(1, 6), rng.choice(["lan", "minh", "hoa"])
    return {"ngay": f"2026-12-{day:02}", "ten": name, "_dung": "".join(f"{command}\n" for command in ran[(day, name)])}


def check_sudo_lam_gi(room, facts, shell):
    expect_text(room, "lenh.txt", facts["_dung"])


def setup_ngoai_gio(room, rng):
    rows = _log(room, rng)[5]
    want = []
    for row in rows:
        words = row.split()
        clock = words[0][11:16]
        if words[3] == "Accepted" and not "07:00" <= clock <= "21:59":
            want.append(f"{words[0][:10]} {clock} {words[6]} {words[8]}\n")
    return {"_dung": "".join(want)}


def check_ngoai_gio(room, facts, shell):
    expect_text(room, "ngoai-gio.txt", facts["_dung"])
