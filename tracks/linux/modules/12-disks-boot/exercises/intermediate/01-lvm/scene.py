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


def _lvs(room):
    """{"nhóm/volume": cỡ MB}"""
    rows = [row.split() for row in _sh(room, "lvs --noheadings --units m --nosuffix -o vg_name,lv_name,lv_size").splitlines()]
    return {f"{group}/{name}": float(size) for group, name, size in rows}


def _volume(room, size, disk="/dev/vdb"):
    room.run('pvcreate -q "$2" > /dev/null; vgcreate -q kho "$2" > /dev/null; lvcreate -q -y -n anh $1 kho > /dev/null', size, disk)


def _mount(room):
    room.run("mkfs.ext4 -q /dev/kho/anh; mkdir -p /srv/anh; echo '/dev/kho/anh /srv/anh ext4 defaults 0 2' >> /etc/fstab; systemctl daemon-reload; mount /srv/anh; head -c 20M /dev/urandom > /srv/anh/phim.bin; echo 'Hợp đồng số 7' > /srv/anh/hop-dong.txt; md5sum /srv/anh/phim.bin > /root/bam; date +%s > /srv/anh/.luc")
    return room.run("stat -c %i /srv/anh/phim.bin /sys/fs/ext4/$(basename $(readlink -f /dev/kho/anh))")


def _kept(room, facts):
    found = _mounted(room, "/srv/anh")
    if not found or found[0] != "/dev/mapper/kho-anh":
        raise Miss("Volume anh không còn được gắn ở /srv/anh.")
    if "OK" not in _sh(room, "md5sum -c /root/bam 2> /dev/null"):
        raise Miss("Dữ liệu trong /srv/anh không còn nguyên. Gõ redo để làm lại.")
    if room.run("stat -c %i /srv/anh/phim.bin /sys/fs/ext4/$(basename $(readlink -f /dev/kho/anh))") != facts["_gan"]:
        raise Miss("/srv/anh đã bị gỡ ra rồi gắn lại, đề yêu cầu dùng liên tục. Gõ redo để làm lại.")


def _size(room):
    return int(room.run("df --output=size -BM /srv/anh | tail -1").strip().rstrip("M"))


def setup_dung_volume(room, rng):
    return {"nhom": rng.choice(["kho", "du-lieu", "vg0"]), "vol": rng.choice(["anh", "phim", "thu"]), "co": rng.choice([200, 300, 400])}


def check_dung_volume(room, facts, shell):
    have = _lvs(room)
    want = f"{facts['nhom']}/{facts['vol']}"
    if facts["nhom"] not in _sh(room, "vgs --noheadings -o vg_name").split():
        raise Miss(f"Chưa có nhóm volume {facts['nhom']}.")
    if want not in have:
        raise Miss(f"Trong nhóm {facts['nhom']} chưa có volume {facts['vol']}.")
    if abs(have[want] - facts["co"]) > 4:
        raise Miss(f"Volume {facts['vol']} đang có cỡ {have[want]:.0f} MB.")


def setup_gan_volume(room, rng):
    _volume(room, "-L 400M")
    return {}


def check_gan_volume(room, facts, shell):
    found = _mounted(room, "/srv/anh")
    if not found or found[0] != "/dev/mapper/kho-anh":
        raise Miss(f"Đang gắn ở /srv/anh là {found[0]}." if found else "Chưa có gì được gắn ở /srv/anh.")
    if found[1] != "ext4":
        raise Miss(f"Filesystem ở /srv/anh là {found[1]}.")
    _survives(room, "/srv/anh")


def setup_noi_rong(room, rng):
    _volume(room, "-L 300M")
    gone = _mount(room)
    return {"them": rng.choice([200, 300, 400]), "_gan": gone, "_df": _size(room)}


def check_noi_rong(room, facts, shell):
    _kept(room, facts)
    size = _lvs(room).get("kho/anh", 0)
    if abs(size - 300 - facts["them"]) > 4:
        raise Miss(f"Volume anh đang có cỡ {size:.0f} MB, lúc đầu là 300 MB.")
    if _size(room) < facts["_df"] + facts["them"] * 0.85:
        raise Miss(f"Volume đã rộng ra, nhưng df vẫn thấy /srv/anh chỉ có {_size(room)} MB.")


def setup_them_dia(room, rng):
    _volume(room, "-l 100%FREE")
    return {"_gan": _mount(room)}


def check_them_dia(room, facts, shell):
    _kept(room, facts)
    if "/dev/vdc" not in _sh(room, "pvs --noheadings -o pv_name -S vg_name=kho"):
        raise Miss("Đĩa /dev/vdc chưa nằm trong nhóm kho.")
    size = _lvs(room).get("kho/anh", 0)
    if size < 1296:
        raise Miss(f"Volume anh mới có cỡ {size:.0f} MB.")
    if _size(room) < 1150:
        raise Miss(f"Volume đã rộng ra, nhưng df vẫn thấy /srv/anh chỉ có {_size(room)} MB.")


def setup_cuu_tep(room, rng):
    _volume(room, "-L 300M")
    room.run("echo", "")
    _mount(room)
    number = rng.randint(100, 999)
    room.run('echo "Hợp đồng số $1" > /srv/anh/hop-dong.txt; sync; lvcreate -q -s -n anh-truoc -L 100M /dev/kho/anh > /dev/null; rm /srv/anh/hop-dong.txt; echo "mới $1" > /srv/anh/moi.txt; sync', str(number))
    return {"_so": number}


def check_cuu_tep(room, facts, shell):
    found = _mounted(room, "/srv/anh")
    if not found or found[0] != "/dev/mapper/kho-anh":
        raise Miss("Volume anh không còn được gắn ở /srv/anh.")
    if not room.exists("/srv/anh/moi.txt"):
        raise Miss("/srv/anh/moi.txt, tệp mới hơn snapshot, đã mất. Gõ redo để làm lại.")
    if not room.exists("/srv/anh/hop-dong.txt"):
        raise Miss("Chưa có /srv/anh/hop-dong.txt.")
    if room.read("/srv/anh/hop-dong.txt").strip() != f"Hợp đồng số {facts['_so']}":
        raise Miss("Nội dung của /srv/anh/hop-dong.txt không đúng bản đã mất.")
    if "kho/anh-truoc" in _lvs(room):
        raise Miss("Tệp đã về, nhưng snapshot anh-truoc vẫn còn.")
