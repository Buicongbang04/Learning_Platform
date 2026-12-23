import time

from linuxkit import Miss

SLOW = "#!/usr/bin/python3\nimport time\nn = 0\nwhile True:\n    n += 1; print('đã chép', n, 'tệp', flush=True); time.sleep(3)\n"


def _tmux(room, *args):
    """Kết quả một lệnh tmux của hoc, chuỗi trống khi không có phiên nào."""
    return room.run('tmux "$@" 2> /dev/null || true', *args, user="hoc").strip()


def _panes(room, name):
    """Các khung của một phiên: (số cửa sổ, tên cửa sổ, trái, trên, lệnh, pid)."""
    rows = _tmux(room, "list-panes", "-s", "-t", f"={name}:", "-F", "#{window_index}\t#{window_name}\t#{pane_left}\t#{pane_top}\t#{pane_current_command}\t#{pane_pid}").splitlines()
    return [(int(a), b, int(c), int(d), e, f) for a, b, c, d, e, f in (row.split("\t") for row in rows)]


def _need(room, name):
    found = _tmux(room, "list-sessions", "-F", "#{session_name}").splitlines()
    if name not in found:
        raise Miss(f"Chưa có phiên tmux nào tên {name}." + (f" Đang có: {', '.join(found)}." if found else ""))
    return _panes(room, name)


def _under(room, pid, text):
    """Trong tiến trình này hoặc con cháu của nó có lệnh chứa `text`."""
    script = 'todo=$1; while [ -n "$todo" ]; do next=; for p in $todo; do tr "\\0" " " < /proc/$p/cmdline 2> /dev/null; echo; next="$next $(pgrep -d" " -P "$p")"; done; todo=$(echo $next); done; true'
    return any(text in line for line in room.run(script, pid).splitlines())


def _reads(room, pid, path):
    """Tiến trình này hoặc con cháu của nó đang mở tệp `path`."""
    script = 'todo=$1; while [ -n "$todo" ]; do next=; for p in $todo; do for f in /proc/$p/fd/*; do readlink "$f"; done 2> /dev/null; next="$next $(pgrep -d" " -P "$p")"; done; todo=$(echo $next); done; true'
    return path in room.run(script, pid).splitlines()


def setup_roi_di(room, rng):
    room.put({"/usr/local/bin/sao-luu": SLOW}, owner="root", mode=0o755)
    return {"ten": rng.choice(["dem", "saoluu", "viec-dai", "nha"])}


def check_roi_di(room, facts, shell):
    panes = _need(room, facts["ten"])
    if not any(_under(room, pane[5], "sao-luu") for pane in panes):
        raise Miss(f"Phiên {facts['ten']} có rồi, nhưng sao-luu không chạy trong đó.")
    if _tmux(room, "list-clients", "-t", f"={facts['ten']}"):
        raise Miss(f"Bạn vẫn đang ở trong phiên {facts['ten']}, chưa tách ra.")


ASK = """#!/usr/bin/python3
import sys, time
ma = sys.argv[1]
print('Bước 1/3: tải xong')
print('Bước 2/3: kiểm tra xong')
while True:
    if input(f'Bước 3/3: gõ {ma} rồi Enter để ghi đè cấu hình cũ: ').strip() == ma: break
    print('Sai mã.')
open('/home/hoc/.cai-xong', 'w').write(ma)
print('Cài xong.')
time.sleep(100000)
"""


def setup_vao_lai(room, rng):
    room.put({"/usr/local/bin/cai-dat": ASK, "/usr/local/bin/sao-luu": SLOW}, owner="root", mode=0o755)
    names = rng.sample(["cai-dat", "may-chu", "dem", "nang-cap"], 2)
    code = f"{rng.choice(['DONG-Y', 'GHI-DE', 'TIEP-TUC'])}-{rng.randint(100, 999)}"
    room.run('tmux new -d -s "$1" "cai-dat $3"; tmux new -d -s "$2" sao-luu; sleep 0.3', names[0], names[1], code, user="hoc")
    return {"ten": names[0], "_ma": code, "_kia": names[1]}


def check_vao_lai(room, facts, shell):
    if not _panes(room, facts["_kia"]):
        raise Miss(f"Phiên {facts['_kia']} đã bị đóng, mà việc trong đó chưa xong.")
    if not room.exists(".cai-xong"):
        raise Miss(f"Chương trình trong phiên {facts['ten']} vẫn chưa làm xong bước cuối.")


def setup_cua_so(room, rng):
    room.put({"/var/log/quan.log": "".join(f"đơn {n}\n" for n in rng.sample(range(100, 999), 9))}, owner="root")
    return {}


def check_cua_so(room, facts, shell):
    panes = _need(room, "quan")
    names = list(dict.fromkeys((pane[0], pane[1]) for pane in panes))
    if [name for _, name in names] != ["web", "log", "shell"]:
        raise Miss(f"Các cửa sổ của phiên quan đang là: {', '.join(name for _, name in names)}.")
    if not any(pane[1] == "log" and _under(room, pane[5], "tail") and _reads(room, pane[5], "/var/log/quan.log") for pane in panes):
        raise Miss("Cửa sổ log chưa chạy tail -f /var/log/quan.log.")


def setup_khung(room, rng):
    return {}


def check_khung(room, facts, shell):
    panes = _need(room, "canh")
    if len({pane[0] for pane in panes}) != 1 or len(panes) != 2:
        raise Miss(f"Phiên canh đang có {len({pane[0] for pane in panes})} cửa sổ, tổng cộng {len(panes)} khung.")
    left, right = sorted(panes, key=lambda pane: (pane[2], pane[3]))
    if left[2] == right[2]:
        raise Miss("Hai khung đang nằm trên dưới, không phải cạnh nhau.")
    if left[4] != "top":
        raise Miss(f"Khung bên trái đang chạy {left[4]}.")
    if right[4] not in ("bash", "sh"):
        raise Miss(f"Khung bên phải đang chạy {right[4]}.")


def setup_don_phien(room, rng):
    room.put({"/usr/local/bin/sao-luu": SLOW}, owner="root", mode=0o755)
    names = rng.sample(["a", "cu", "thu", "web", "dem", "kho", "may", "tam"], 5)
    room.run('tmux new -d -s "$1"; tmux new -d -s "$2"; tmux new-window -d -t "=$2:"; tmux new -d -s "$3"; tmux new -d -s "$4" sao-luu; tmux new -d -s "$5"; tmux new-window -d -t "=$5:" "tail -f /etc/hostname"; sleep 0.3', *names, user="hoc")
    return {"_xoa": names[:3], "_giu": names[3:], "_xoa_1": names[0], "_xoa_2": names[1], "_xoa_3": names[2]}


def check_don_phien(room, facts, shell):
    for name, text in zip(facts["_giu"], ("sao-luu", "tail")):
        if not any(_under(room, pane[5], text) for pane in _panes(room, name)):
            raise Miss(f"Phiên {name} còn chương trình đang chạy mà đã bị đóng. Gõ redo để làm lại.")
    left = [name for name in facts["_xoa"] if _panes(room, name)]
    if left:
        raise Miss(f"Còn {len(left)} phiên chỉ có shell rảnh.")


def setup_cau_hinh(room, rng):
    return {"dong": rng.choice([20000, 50000, 100000])}


def check_cau_hinh(room, facts, shell):
    if not room.exists(".tmux.conf") and not room.exists(".config/tmux/tmux.conf"):
        raise Miss("Chưa có ~/.tmux.conf.")
    script = 'export TERM=xterm; env -u TMUX tmux -L kiem-tra new -d 2>&1; sleep 0.5; tmux -L kiem-tra show -gv prefix; tmux -L kiem-tra show -gv mouse; tmux -L kiem-tra show -gv history-limit; tmux -L kiem-tra show -gv base-index; tmux -L kiem-tra list-windows -F "loi #{pane_in_mode}"; tmux -L kiem-tra kill-server'
    lines = room.run(script, user="hoc", check=False).splitlines()
    if len(lines) != 5:
        raise Miss(f"Mở tmux với cấu hình này thì gặp: {' '.join(lines)[:200]}")
    if lines[4] != "loi 0":
        raise Miss("tmux báo lỗi khi đọc ~/.tmux.conf. Mở một phiên mới để xem nó nói gì.")
    for name, want, got in (("prefix", "C-a", lines[0]), ("mouse", "on", lines[1]), ("history-limit", str(facts["dong"]), lines[2]), ("base-index", "1", lines[3])):
        if got != want:
            raise Miss(f"Trong phiên mới, {name} đang là {got}.")
