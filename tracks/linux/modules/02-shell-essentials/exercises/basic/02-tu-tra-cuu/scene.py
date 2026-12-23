from linuxkit import Miss, expect_text

OPTIONS = [
    ("cp", "không ghi đè tệp đã có", "overwrite", ["-n"]),
    ("ls", "in cả số inode của từng tệp", "index number", ["-i"]),
    ("mkdir", "in một dòng thông báo cho mỗi thư mục được tạo", "message", ["-v"]),
    ("sort", "xếp theo giá trị số", "numerical", ["-n", "-g"]),
    ("touch", "không tạo tệp mới nếu tệp chưa có", "do not create", ["-c"]),
    ("tree", "chỉ liệt kê thư mục", "directories only", ["-d"]),
]
COMMANDS = [
    ("in các dòng của tệp theo thứ tự ngược, dòng cuối lên đầu", "reverse", ["tac"]),
    ("trộn ngẫu nhiên thứ tự các dòng", "random permutations", ["shuf"]),
    ("đánh số các dòng của tệp", "number lines", ["nl"]),
    ("cắt một tệp thành nhiều tệp nhỏ", "split", ["split", "csplit"]),
    ("phân tích một số ra thừa số nguyên tố", "factor", ["factor"]),
]
BUILTINS = [
    ("read", "không coi dấu \\ là ký tự thoát", ["-r"]),
    ("read", "không hiện chữ đang gõ (dùng khi hỏi mật khẩu)", ["-s"]),
    ("cd", "đi theo cấu trúc thư mục thật, không đi theo soft link", ["-P"]),
    ("history", "xoá sạch danh sách lịch sử", ["-c"]),
    ("type", "chỉ in một chữ cho biết loại của tên", ["-t"]),
]


def _option(room, accepted, where):
    answer = room.read("tra-loi.txt").strip()
    if answer in accepted:
        return
    if "\n" in answer or not answer.startswith("-"):
        raise Miss("tra-loi.txt cần đúng một tuỳ chọn, bắt đầu bằng dấu -.")
    raise Miss(f"{answer} không phải tuỳ chọn cần tìm của {where}.")


def setup_tra_tuy_chon(room, rng):
    command, work, word, accepted = rng.choice(OPTIONS)
    return {"lenh": command, "viec": work, "tu_khoa": word, "_dung": accepted, "_mau": accepted[0]}


def check_tra_tuy_chon(room, facts, shell):
    _option(room, facts["_dung"], facts["lenh"])


def setup_tim_lenh(room, rng):
    work, word, names = rng.choice(COMMANDS)
    return {"viec": work, "tu_khoa": word, "_dung": names, "_mau": names[0]}


def check_tim_lenh(room, facts, shell):
    answer = room.read("tra-loi.txt").strip()
    if answer.split("(")[0].strip() not in facts["_dung"]:
        raise Miss(f"'{answer[:60]}' không phải lệnh làm việc này.")


def setup_chuong_nao(room, rng):
    what, number = rng.choice([("định dạng của tệp /etc/passwd", "5"), ("lệnh đổi mật khẩu", "1")])
    return {"ten": "passwd", "gi": what, "_dung": number}


def check_chuong_nao(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_builtin_khong_co_man(room, rng):
    command, work, accepted = rng.choice(BUILTINS)
    return {"lenh": command, "viec": work, "_dung": accepted, "_mau": accepted[0]}


def check_builtin_khong_co_man(room, facts, shell):
    _option(room, facts["_dung"], facts["lenh"])


def setup_la_gi(room, rng):
    names = [rng.choice(["cd", "export", "umask"]), rng.choice(["vim", "tar", "sort"]), rng.choice(["ls", "grep"]), rng.choice(["echo", "pwd", "test"])]
    rng.shuffle(names)
    lines = [f"{name} {_kind(name)}\n" for name in names]
    return {"bon": ", ".join(names), "_ten": " ".join(names), "_dung": "".join(lines)}


def _kind(name):
    if name in ("ls", "grep"):
        return "alias"
    return "file" if name in ("vim", "tar", "sort") else "builtin"


def check_la_gi(room, facts, shell):
    expect_text(room, "tra-loi.txt", facts["_dung"])
