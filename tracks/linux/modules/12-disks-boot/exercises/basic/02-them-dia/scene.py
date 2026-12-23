import time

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
    """Gỡ ra rồi `mount -a` như lúc khởi động; đòi gắn lại đúng chỗ, và fstab không có lỗi."""
    before = _mounted(room, folder)
    rows = _fstab(room, folder)
    if not rows:
        raise Miss(f"{folder} đang được gắn, nhưng khởi động lại máy thì mất: /etc/fstab chưa có dòng nào cho nó.")
    if len(rows) > 1:
        raise Miss(f"/etc/fstab có {len(rows)} dòng cho {folder}.")
    if rows[0][0].startswith("/dev/vd") or rows[0][0].startswith("/dev/sd"):
        raise Miss(f"/etc/fstab gọi đĩa bằng tên {rows[0][0]}. Tên này có thể đổi khi thêm bớt đĩa.")
    out = room.run('systemctl daemon-reload; umount "$1" 2>&1; mount -a 2>&1; echo "ma=$?"', folder)
    after = _mounted(room, folder)
    if not out.endswith("ma=0\n") or not after or after[0] != before[0]:
        raise Miss(f"Thử gỡ ra rồi gắn lại theo /etc/fstab thì {folder} không về đúng như cũ: {out.strip()[:200]}")


ONE = 'printf "label: gpt\\n,,L\\n" | sfdisk -q "$1"; udevadm settle'


def setup_phan_vung(room, rng):
    return {}


def check_phan_vung(room, facts, shell):
    room.run("udevadm settle")
    if _sh(room, "lsblk -dno PTTYPE /dev/vdb") != "gpt":
        raise Miss("/dev/vdb chưa có bảng phân vùng GPT.")
    parts = _sh(room, "lsblk -lbno NAME,TYPE,SIZE /dev/vdb | awk '$2 == \"part\" {print $1, $3}'").splitlines()
    if len(parts) != 1:
        raise Miss(f"/dev/vdb đang có {len(parts)} phân vùng.")
    size = int(parts[0].split()[1])
    if size < 0.95 * 2**30:
        raise Miss(f"Phân vùng {parts[0].split()[0]} chỉ dùng {size // 2**20} MB trên 1024 MB của đĩa.")


def setup_dinh_dang(room, rng):
    room.run(ONE, "/dev/vdb")
    return {"nhan": rng.choice(["KHO", "ANH", "LUU", "PHIM"])}


def check_dinh_dang(room, facts, shell):
    room.run("udevadm settle")
    kind = _sh(room, "blkid -s TYPE -o value /dev/vdb1")
    if kind != "ext4":
        raise Miss(f"/dev/vdb1 đang có filesystem loại {kind}." if kind else "/dev/vdb1 chưa được định dạng.")
    label = _sh(room, "blkid -s LABEL -o value /dev/vdb1")
    if label != facts["nhan"]:
        raise Miss(f"Nhãn của /dev/vdb1 đang là {label!r}.")


def _formatted(room, disk, text="dữ liệu cũ"):
    room.run(ONE, disk)
    room.run('mkfs.ext4 -q "${1}1"; udevadm settle; mount "${1}1" /mnt; echo "$2" > /mnt/doc-toi.txt; umount /mnt', disk, text)


def setup_gan(room, rng):
    _formatted(room, "/dev/vdb")
    return {}


def check_gan(room, facts, shell):
    found = _mounted(room, "/srv/kho")
    if not found:
        raise Miss("Chưa có gì được gắn ở /srv/kho.")
    if found[0] != "/dev/vdb1":
        raise Miss(f"Đang gắn ở /srv/kho là {found[0]}.")
    if not room.exists("/srv/kho/doc-toi.txt"):
        raise Miss("Dữ liệu trên đĩa đã mất. Gõ redo để làm lại.")


def setup_gan_mai(room, rng):
    _formatted(room, "/dev/vdb")
    room.run("mkdir /srv/anh; mount /dev/vdb1 /srv/anh")
    return {}


def check_gan_mai(room, facts, shell):
    if (_mounted(room, "/srv/anh") or ("",))[0] != "/dev/vdb1":
        raise Miss("/dev/vdb1 không còn được gắn ở /srv/anh.")
    _survives(room, "/srv/anh")
    if not room.exists("/srv/anh/doc-toi.txt"):
        raise Miss("Dữ liệu trên đĩa đã mất. Gõ redo để làm lại.")


def setup_go_ra(room, rng):
    _formatted(room, "/dev/vdb")
    room.put({"/usr/local/bin/ghi-hinh": "#!/usr/bin/python3\nimport time\nf = open('/srv/cu/hinh.dat', 'a')\nwhile True: f.write('x'); f.flush(); time.sleep(1)\n"}, owner="root", mode=0o755)
    room.run("mkdir /srv/cu; echo \"UUID=$(blkid -s UUID -o value /dev/vdb1) /srv/cu ext4 defaults 0 2\" >> /etc/fstab; systemctl daemon-reload; mount /srv/cu; setsid /usr/local/bin/ghi-hinh > /dev/null 2>&1 < /dev/null &")
    time.sleep(0.5)
    return {}


def check_go_ra(room, facts, shell):
    if _mounted(room, "/srv/cu") or _sh(room, "findmnt -rno TARGET -S /dev/vdb1"):
        raise Miss("/dev/vdb1 vẫn đang được gắn.")
    if _sh(room, "pgrep -x ghi-hinh"):
        raise Miss("Chương trình dùng đĩa đó vẫn đang chạy.")
    if _fstab(room, "/srv/cu"):
        raise Miss("Khởi động lại máy thì đĩa lại được gắn: /etc/fstab vẫn còn dòng của nó.")
    if _sh(room, "mount -o ro /dev/vdb1 /mnt && ls /mnt/doc-toi.txt; umount /mnt") != "/mnt/doc-toi.txt":
        raise Miss("Dữ liệu trên đĩa đã mất. Gõ redo để làm lại.")


def setup_tron_bo(room, rng):
    return {}


def check_tron_bo(room, facts, shell):
    found = _mounted(room, "/srv/phim")
    if not found:
        raise Miss("Chưa có gì được gắn ở /srv/phim.")
    if not found[0].startswith("/dev/vdc"):
        raise Miss(f"Đang gắn ở /srv/phim là {found[0]}.")
    if found[1] != "ext4":
        raise Miss(f"Filesystem ở /srv/phim là {found[1]}.")
    _survives(room, "/srv/phim")
    if room.run("touch /srv/phim/.thu 2> /dev/null && rm /srv/phim/.thu && echo duoc || true", user="hoc") != "duoc\n":
        raise Miss("User hoc chưa ghi được vào /srv/phim khi đĩa đã gắn.")
