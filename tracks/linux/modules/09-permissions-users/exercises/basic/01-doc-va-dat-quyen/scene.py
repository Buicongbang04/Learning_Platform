from linuxkit import Miss, expect_text, fresh_shell

WORDS = {0: "không có quyền gì", 4: "chỉ đọc", 5: "đọc và chạy", 6: "đọc và ghi", 7: "đọc, ghi và chạy"}


def _mode(room, path):
    return room.run('stat -c %a -- "$1"', path).strip()


def _modes(room, folder):
    rows = room.run('find "$1" -printf "%m %P\\n"', folder).splitlines()
    return {name: mode for mode, _, name in (row.partition(" ") for row in rows)}


def setup_doc_quyen(room, rng):
    mode = "".join(str(rng.choice(digits)) for digits in ([4, 5, 6, 7], [0, 1, 2, 4, 5, 6], [0, 1, 4, 5]))
    room.put({"bi-an.txt": "?\n"})
    room.run('chmod "$1" bi-an.txt', mode)
    return {"_dung": mode}


def check_doc_quyen(room, facts, shell):
    if _mode(room, "bi-an.txt") != facts["_dung"]:
        raise Miss("Quyền của bi-an.txt đã bị thay đổi. Gõ redo để làm lại.")
    if room.exists("tra-loi.txt") and room.read("tra-loi.txt").strip() == f"0{facts['_dung']}":
        return
    expect_text(room, "tra-loi.txt", facts["_dung"] + "\n")


def setup_dat_quyen(room, rng):
    owner, group, other = rng.choice([(6, 4, 0), (7, 5, 0), (6, 0, 0), (6, 6, 4), (7, 5, 5), (4, 4, 0), (7, 0, 0)])
    room.put({"hop-dong.txt": "Hợp đồng\n"}, mode=0o666 if (owner, group, other) != (6, 6, 4) else 0o777)
    return {"chu": WORDS[owner], "nhom": WORDS[group], "khac": WORDS[other], "_so": f"{owner}{group}{other}"}


def check_dat_quyen(room, facts, shell):
    mode = _mode(room, "hop-dong.txt")
    if mode != facts["_so"]:
        raise Miss(f"Quyền của hop-dong.txt đang là {mode}, chưa đúng mô tả.")


def setup_chay_duoc(room, rng):
    before = rng.choice(["640", "644", "600", "664"])
    room.put({"don.sh": "#!/bin/bash\necho 'Đã dọn'\n"})
    room.run('chmod "$1" don.sh', before)
    return {"_dung": f"7{before[1:]}"}


def check_chay_duoc(room, facts, shell):
    mode = _mode(room, "don.sh")
    if mode[-3] not in "57":
        raise Miss("Chủ của don.sh vẫn chưa có quyền chạy.")
    if mode != facts["_dung"]:
        raise Miss(f"Quyền của don.sh đang là {mode}: có quyền khác bị thay đổi theo.")


def setup_vao_duoc(room, rng):
    room.put({"kin/thu.txt": f"mật khẩu két: {rng.randint(1000, 9999)}\n"})
    room.run('chmod "$1" kin', rng.choice(["600", "400"]))
    return {}


def check_vao_duoc(room, facts, shell):
    mode = _mode(room, "kin")
    if room.run("cat kin/thu.txt > /dev/null 2>&1; echo $?", user="hoc") != "0\n":
        raise Miss(f"Vẫn chưa đọc được kin/thu.txt. Quyền của kin đang là {mode}.")
    if mode[-2:] != "00":
        raise Miss(f"Quyền của kin đang là {mode}: nhóm hoặc người khác cũng có quyền.")


def setup_bo_ghi(room, rng):
    names = ["doc.txt", "web/index.html", "web/chay.sh", "web/anh/bia 1.png", "kho/a/b.csv", ".cau-hinh"]
    room.put({f"du-an/{name}": "x\n" for name in names})
    for name in names:
        room.run('chmod "$1" -- "$2"', rng.choice(["666", "664", "646", "777", "662", "644"]), f"du-an/{name}")
    for name in ["du-an", "du-an/web", "du-an/web/anh", "du-an/kho", "du-an/kho/a"]:
        room.run('chmod "$1" "$2"', rng.choice(["777", "775", "757"]), name)
    before = _modes(room, "du-an")
    return {"_dung": {name: f"{int(mode, 8) & ~0o022:o}" for name, mode in before.items()}}


def check_bo_ghi(room, facts, shell):
    have = _modes(room, "du-an")
    if set(have) != set(facts["_dung"]):
        raise Miss("Trong du-an có thứ bị thêm hoặc mất. Gõ redo để làm lại.")
    loose = [name for name, mode in have.items() if int(mode, 8) & 0o022]
    if loose:
        raise Miss(f"Còn {len(loose)} mục cho nhóm hoặc người khác ghi, ví dụ du-an/{min(loose)}.")
    odd = [name for name, mode in have.items() if mode != facts["_dung"][name]]
    if odd:
        raise Miss(f"du-an/{min(odd)} đang có quyền {have[min(odd)]}: có quyền khác bị thay đổi theo. Gõ redo để làm lại.")


def setup_mac_dinh(room, rng):
    return {}


def check_mac_dinh(room, facts, shell):
    room.run("rm -rf /tmp/thu-umask; mkdir -m 777 /tmp/thu-umask")
    fresh_shell(room, "touch /tmp/thu-umask/a; mkdir /tmp/thu-umask/b")
    out = room.run("stat -c %a /tmp/thu-umask/a /tmp/thu-umask/b 2> /dev/null || true").split()
    if len(out) != 2:
        raise Miss("Shell mới không tạo được tệp và thư mục. Có thể ~/.bashrc có lỗi.")
    if out != ["600", "700"]:
        raise Miss(f"Shell mới tạo tệp với quyền {out[-2]}, thư mục với quyền {out[-1]}.")
