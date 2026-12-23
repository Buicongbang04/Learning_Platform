from linuxkit import Miss, expect_kept, fresh_shell

TOOL = "#!/bin/bash\necho {name} chạy tốt\n"
REPORT = """#!/bin/bash
if [ -z "$KIEU_TIEN" ]; then
  echo "bao-cao: thiếu biến môi trường KIEU_TIEN" >&2; exit 1
fi
case $KIEU_TIEN in
  VND|USD) echo "Tổng: 1,234 $KIEU_TIEN" ;;
  *) echo "bao-cao: KIEU_TIEN='$KIEU_TIEN' không hợp lệ, chỉ nhận VND hoặc USD" >&2; exit 1 ;;
esac
"""


def _append(room, text):
    """Thêm vào cuối ~/.bashrc, trả về nội dung trước khi thêm."""
    before = room.read(".bashrc")
    room.run('printf %s "$1" >> .bashrc', text, user="hoc")
    return before


def _tool(room, rng, folder):
    name = rng.choice(["dong-bo", "in-tem", "gui-thu"])
    room.put({f"{folder}/{name}": TOOL.format(name=name)}, mode=0o755)
    return name


def _ask(room, script):
    out = fresh_shell(room, f"{script}; echo het")
    if not out.endswith("het\n"):
        raise Miss("Shell mới mở chưa dùng được: nó tự đóng hoặc bị treo.")
    return out.removesuffix("het\n").strip()


def setup_lenh_bi_thay(room, rng):
    command, line = rng.choice(
        [
            ("cp", "alias cp='echo Đã chép'\n"),
            ("cat", "cat() { echo 'tệp trống'; }\n"),
            ("ls", "ls() { command ls /tmp; }\n"),
            ("mv", "alias mv='cp'\n"),
        ]
    )
    room.put(
        {
            ".cau-hinh.d/10-mau.sh": "export LESS=-R\n",
            ".cau-hinh.d/20-tam.sh": f"alias tien-ich='ls -lA'\n{line}",
            ".cau-hinh.d/30-khac.sh": "HISTSIZE=5000\n",
        }
    )
    before = _append(room, '\nunalias ls 2>/dev/null\nfor f in ~/.cau-hinh.d/*.sh; do . "$f"; done\n')
    return {"lenh": command, "_bashrc": before}


def check_lenh_bi_thay(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_bashrc"])
    kind = _ask(room, f"type -t {facts['lenh']}")
    value = _ask(room, f"alias {facts['lenh']} 2>/dev/null")
    if kind == "function" or (kind == "alias" and "color" not in value):
        raise Miss(f"Trong shell mới, {facts['lenh']} vẫn là {kind}, không phải chương trình thật.")
    if not kind:
        raise Miss(f"Shell mới không còn lệnh {facts['lenh']}.")
    if "ls -lA" not in _ask(room, "alias tien-ich 2>/dev/null"):
        raise Miss("Shell mới không còn alias tien-ich.")


def setup_path_cut(room, rng):
    name = _tool(room, rng, "cong-cu")
    before = _append(room, rng.choice(["\nexport PATH=~/cong-cu:/bin-cu\n", "\nPATH=~/cong-cu\nexport PATH\n", "\nexport PATH=/home/hoc/cong-cu:$PAHT\n"]))
    return {"lenh": name, "_bashrc": before}


def check_path_cut(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_bashrc"])
    for name in ("tree", "vim", "ls", facts["lenh"]):
        if not _ask(room, f"cd /; type -P {name}"):
            raise Miss(f"Shell mới chưa tìm ra {name} khi đứng ở thư mục khác.")


def setup_thoat_ngay(room, rng):
    line = rng.choice(["exit 0", "[ -f ~/.da-cai-dat ] || exit", "exec true"])
    text = room.read(".bashrc")
    room.put({".bashrc": f"{text}\n# Kiểm tra cài đặt\n{line}\nalias xem='less -N'\n"})
    return {"_bashrc": text}


def check_thoat_ngay(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_bashrc"])
    if "less -N" not in _ask(room, "alias xem 2>/dev/null"):
        raise Miss("Shell mới mở được, nhưng không còn alias xem.")


def setup_bien_la(room, rng):
    room.put({"/usr/local/bin/bao-cao": REPORT}, owner="root", mode=0o755)
    before = _append(room, rng.choice(["\nKIEU_TIEN=VND\n", "\nexport KIEU_TIEN=vnd\n", "\nexport KIEU_TIEN='VND '\n", "\nexport KIEU_TIEN=VND\nunset KIEU_TIEN\n"]))
    return {"_truoc": REPORT, "_bashrc": before}


def check_bien_la(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_bashrc"])
    if room.read("/usr/local/bin/bao-cao") != facts["_truoc"]:
        raise Miss("Chương trình bao-cao đã bị sửa.")
    out = _ask(room, "/usr/local/bin/bao-cao 2>&1")
    if not out.startswith("Tổng:"):
        raise Miss(f"Trong shell mới, bao-cao vẫn báo: {out}")


def setup_don_dep_path(room, rng):
    name = _tool(room, rng, "cong-cu")
    lines = [
        "export PATH=$PATH:/opt/khong-con/bin",
        "export PATH=$HOME/cong-cu:$PATH",
        "export PATH=$PATH:/usr/bin",
        f"export PATH=/usr/local/may-cu-{rng.randint(1, 9)}/bin:$PATH",
        "export PATH=$HOME/cong-cu:$PATH",
    ]
    rng.shuffle(lines)
    before = _append(room, "\n" + "\n".join(lines) + "\n")
    return {"lenh": name, "_bashrc": before}


def check_don_dep_path(room, facts, shell):
    expect_kept(room, ".bashrc", facts["_bashrc"])
    script = "export PATH=/usr/local/bin:/usr/bin:/bin; timeout 5 bash -ic 'echo; echo \"$PATH\"' < /dev/null 2> /dev/null | tail -1"
    parts = room.run(script, user="hoc").strip().split(":")
    for part in parts:
        if not part.startswith("/"):
            raise Miss(f"PATH của shell mới có mục {part!r}, không phải đường dẫn tuyệt đối.")
        if not room.exists(part):
            raise Miss(f"PATH của shell mới còn thư mục không tồn tại: {part!r}.")
        if parts.count(part) > 1:
            raise Miss(f"PATH của shell mới còn lặp {part}.")
    for name in ("ls", "tree", facts["lenh"]):
        if not _ask(room, f"cd /; type -P {name}"):
            raise Miss(f"Shell mới không tìm ra {name}.")
