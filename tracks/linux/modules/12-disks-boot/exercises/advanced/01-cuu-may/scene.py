import re

from linuxkit import Miss

def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def _mounted(room, folder):
    """(thiết bị, loại, tuỳ chọn) đang gắn ở đúng thư mục này, hoặc None."""
    row = _sh(room, 'findmnt -rno SOURCE,FSTYPE,OPTIONS -M "$1"', folder).split(" ")
    return tuple(row) if len(row) == 3 else None


def _fstab(room, folder):
    """Các dòng fstab còn hiệu lực cho thư mục này."""
    rows = [line.split() for line in room.read("/etc/fstab").splitlines() if line.strip() and not line.lstrip().startswith("#")]
    return [row for row in rows if len(row) > 2 and row[1].rstrip("/") == folder]


def _survives(room, folder):
    """Thử `mount -a` như lúc khởi động trong một mount namespace riêng, nên thứ người học đang gắn không bị đụng tới."""
    before = _mounted(room, folder)
    rows = _fstab(room, folder)
    if not rows:
        raise Miss(f"{folder} đang được gắn, nhưng khởi động lại máy thì mất: /etc/fstab chưa có dòng nào cho nó.")
    if len(rows) > 1:
        raise Miss(f"/etc/fstab có {len(rows)} dòng cho {folder}.")
    if rows[0][0].startswith("/dev/vd") or rows[0][0].startswith("/dev/sd"):
        raise Miss(f"/etc/fstab gọi đĩa bằng tên {rows[0][0]}. Tên này có thể đổi khi thêm bớt đĩa.")
    script = 'umount -l "$1"; mount -a 2>&1; echo "ma=$?"; findmnt -rno SOURCE -M "$1" || true'
    out = room.run('systemctl daemon-reload; unshare -m bash -c "$2" bash "$1"', folder, script)
    said, _, rest = out.rpartition("ma=")
    if rest.split() != ["0", before[0]]:
        raise Miss(f"Thử gắn lại theo /etc/fstab như lúc khởi động thì {folder} không về đúng như cũ: {said.strip()[:200] or 'không có gì được gắn'}")


MENU = """
rm -f /etc/default/grub.d/15_timeout.cfg
sed -i "s/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=$1/" /etc/default/grub
update-grub 2> /dev/null
"""


def _normal(room):
    state = _sh(room, "systemctl is-system-running")
    target = _sh(room, "systemctl is-active multi-user.target")
    if target != "active":
        raise Miss(f"Máy chưa ở chế độ bình thường, trạng thái đang là {state}.")


def setup_fstab_hong(room, rng):
    room.run('printf "label: gpt\\n,,L\\n" | sfdisk -q /dev/vdb; udevadm settle; mkfs.ext4 -q /dev/vdb1; mkdir -p /srv/kho; mount /dev/vdb1 /srv/kho; echo "Sổ kho" > /srv/kho/so.txt; umount /srv/kho; udevadm settle')
    uuid = room.run("blkid -s UUID -o value /dev/vdb1").strip()
    place = rng.randrange(24, 35)
    wrong = uuid[:place] + ("0" if uuid[place] != "0" else "1") + uuid[place + 1 :]
    row = rng.choice([f"UUID={wrong} /srv/kho ext4 defaults,x-systemd.device-timeout=4s 0 2", f"UUID={uuid} /srv/kho xfs defaults,x-systemd.device-timeout=4s 0 2"])
    room.run('echo "$1" >> /etc/fstab', row)
    return {"_uuid": uuid}


def check_fstab_hong(room, facts, shell):
    _normal(room)
    if not _mounted(room, "/srv/kho") or not room.exists("/srv/kho/so.txt"):
        raise Miss("Máy đã lên, nhưng /srv/kho không được gắn từ đĩa của nó.")
    _survives(room, "/srv/kho")


def setup_quen_mat_khau(room, rng):
    room.run('echo "root:$1" | chpasswd; rm /etc/sudoers.d/hoc; gpasswd -d hoc adm > /dev/null', f"khong-ai-biet-{rng.randrange(10**9)}")
    room.run(MENU, "30")
    return {"mk": f"moi-{rng.randint(1000, 9999)}"}


def check_quen_mat_khau(room, facts, shell):
    script = "import crypt, sys, warnings\nh = [d.split(':')[1] for d in open('/etc/shadow') if d.startswith('root:')][0]\nprint('dung' if crypt.crypt(sys.argv[1], h) == h else 'sai')"
    if room.run('python3 -W ignore -c "$1" "$2"', script, facts["mk"]).strip() != "dung":
        raise Miss("Mật khẩu root chưa phải là mật khẩu đề yêu cầu.")
    _normal(room)


def setup_luon_sua_chua(room, rng):
    room.run("systemctl set-default rescue.target 2> /dev/null")
    return {}


def check_luon_sua_chua(room, facts, shell):
    target = _sh(room, "systemctl get-default")
    if target not in ("multi-user.target", "graphical.target"):
        raise Miss(f"Lần khởi động sau máy lại vào {target}.")
    _normal(room)


def setup_dong_boot_sai(room, rng):
    bad = rng.choice(["init=/bin/false", "root=/dev/khong-co"])
    room.run('sed -i "s|^GRUB_CMDLINE_LINUX=\\"\\(.*\\)\\"|GRUB_CMDLINE_LINUX=\\"\\1 panic=5 $1\\"|" /etc/default/grub', bad)
    room.run(MENU, "30")
    return {"_sai": bad, "_xoa": "\x7f" * (len(bad) + 1)}


def check_dong_boot_sai(room, facts, shell):
    _normal(room)
    if facts["_sai"] in room.read("/boot/grub/grub.cfg"):
        raise Miss("Lần này máy lên được, nhưng lần khởi động sau vẫn dùng dòng sai.")
    if facts["_sai"] in room.read("/etc/default/grub"):
        raise Miss("/etc/default/grub vẫn còn tham số sai: lần cập nhật kernel sau nó sẽ quay lại.")


def setup_cau_hinh_grub(room, rng):
    return {"giay": rng.choice([3, 7, 12]), "tham_so": rng.choice(["quiet", "loglevel=4", "panic=10"])}


def check_cau_hinh_grub(room, facts, shell):
    current = room.read("/boot/grub/grub.cfg")
    fresh = room.run("grub-mkconfig 2> /dev/null")
    for text, late in ((current, False), (fresh, True)):
        after = "Lần cập nhật kernel sau, " if late else "Trong grub.cfg, "
        times = re.findall(r"set timeout=(\d+)", text)
        if not times or times[-1] != str(facts["giay"]) and str(facts["giay"]) not in times:
            raise Miss(f"{after}thời gian chờ là {times[0] if times else 'không rõ'} giây.")
        lines = [line for line in text.splitlines() if re.match(r"\s*linux\s", line)]
        if any("console=ttyS0,115200" not in line.split() for line in lines):
            raise Miss(f"{after}dòng khởi động đã mất tham số có sẵn console=ttyS0,115200.")
        if any(facts["tham_so"] not in line.split() for line in lines if "recovery" not in line and " single" not in line):
            raise Miss(f"{after}dòng khởi động chưa có {facts['tham_so']}.")
