from linuxkit import Miss, expect_text

def _sh(room, script, *args):
    return room.run(script + " || true", *args).strip()


def setup_dia_trong(room, rng):
    used, empty = rng.sample(["vdb", "vdc"], 2)
    room.run('printf "label: gpt\\n,,L\\n" | sfdisk -q "/dev/$1"; udevadm settle; mkfs.ext4 -q "/dev/${1}1"', used)
    return {"_dung": empty}


def check_dia_trong(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == f"/dev/{facts['_dung']}":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_chiem_cho(room, rng):
    names = rng.sample(["anh", "video", "luu", "tam", "bao-cao", "goi"], 5)
    sizes = [90, 60, 45, 20, 5]
    for name, size in zip(names, sizes):
        room.run('mkdir -p "/srv/kho/$1/sau/xa"; for i in 1 2 3; do head -c "$2" /dev/zero > "/srv/kho/$1/sau/xa/.t$i"; done', name, str(size * 2**20 // 3))
    room.run('for i in $(seq 400); do echo x > "/srv/kho/$1/nho-$i"; done; chmod 700 "/srv/kho/$2"', names[4], names[0])
    return {"_dung": names[0]}


def check_chiem_cho(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip().rstrip("/") == f"/srv/kho/{facts['_dung']}":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_het_inode(room, rng):
    names = rng.sample(["anh", "thu", "phien", "don"], 3)
    script = """
    truncate -s 200M "/var/lib/$1.img"; mkfs.ext4 -q $2 "/var/lib/$1.img"; mkdir -p "/srv/$1"; mount -o loop "/var/lib/$1.img" "/srv/$1"
    """
    for index, name in enumerate(names):
        room.run(script, name, "-N 512" if index == 0 else "-N 20000")
    room.run('i=0; while : > "/srv/$1/t$i"; do i=$((i+1)); done 2> /dev/null; head -c 120M /dev/zero > "/srv/$2/lon"', names[0], names[1])
    return {"_dung": f"/srv/{names[0]}"}


def check_het_inode(room, facts, shell):
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip().rstrip("/") == facts["_dung"]:
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_uuid(room, rng):
    room.run('for d in vdb vdc; do printf "label: gpt\\n,,L\\n" | sfdisk -q /dev/$d; udevadm settle; mkfs.ext4 -q /dev/${d}1; done; udevadm settle')
    return {"_dung": room.run("blkid -s UUID -o value /dev/vdb1").strip()}


def check_uuid(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_cung_inode(room, rng):
    paths = [f"{folder}/{name}" for folder in ("a", "a/b", "luu", "luu/2026", "c") for name in ("so.txt", "bao-cao.txt", "ban sao.txt")]
    picks = rng.sample(paths, 9)
    room.put({"/srv/chung/bao-cao.txt": "Doanh thu quý\n"}, owner="root")
    for index, path in enumerate(picks):
        room.run('mkdir -p "$(dirname "/srv/chung/$1")"; $2 /srv/chung/bao-cao.txt "/srv/chung/$1"', path, "ln" if index < 4 else "cp -p" if index < 8 else "ln -s")
    return {"_dung": {"/srv/chung/bao-cao.txt", *[f"/srv/chung/{path}" for path in picks[:4]]}}


def check_cung_inode(room, facts, shell):
    got = [line for line in room.read("ds.txt").splitlines() if line]
    if odd := sorted(set(got) - facts["_dung"]):
        raise Miss(f"ds.txt có dòng không đúng: {odd[0]!r}.")
    if missing := facts["_dung"] - set(got):
        raise Miss(f"ds.txt còn thiếu {len(missing)} đường dẫn.")
