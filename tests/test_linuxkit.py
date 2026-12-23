"""Test linuxkit: phòng tập container, vòng chơi, kết quả. Cần Docker; thiếu thì các test mở phòng tự skip."""

import os
import pty
import select
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

import linuxkit

ROOT = Path(__file__).resolve().parents[1]
PROMPT = b"\x1b]133;A\x07"


@pytest.fixture(scope="session")
def image():
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        pytest.skip("Cần Docker đang chạy: https://docs.docker.com/engine/install/")
    linuxkit.ensure_image()


@pytest.fixture
def room(image):
    with linuxkit.Room() as opened:
        yield opened


class Terminal:
    """Terminal giả nối vào một lệnh, đọc tới khi gặp dấu nhắc hoặc chuỗi cần tìm."""

    def __init__(self, argv, env=None):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(ROOT)
            os.execvpe(argv[0], argv, {**os.environ, **(env or {})})

    def until(self, marker=PROMPT, timeout=30.0) -> str:
        data, end = b"", time.monotonic() + timeout
        while marker not in data:
            if not select.select([self.fd], [], [], max(0, end - time.monotonic()))[0]:
                raise AssertionError(f"không thấy {marker!r} sau {timeout}s: {data.decode(errors='replace')}")
            try:
                chunk = os.read(self.fd, 4096)
            except OSError:
                chunk = b""
            if not chunk:
                raise AssertionError(f"terminal đóng trước khi thấy {marker!r}: {data.decode(errors='replace')}")
            data += chunk
        return data.decode(errors="replace")

    def type(self, line: str) -> None:
        os.write(self.fd, line.encode() + b"\n")

    def close(self) -> None:
        try:
            os.kill(self.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        os.waitpid(self.pid, 0)
        os.close(self.fd)


def test_room_basics(room):
    assert room.run("id -un", user="hoc").strip() == "hoc"
    room.put({"a b/-dấu.txt": "x\n"})
    assert room.read("a b/-dấu.txt") == "x\n"
    assert room.run("stat -c '%U %a' 'a b' 'a b/-dấu.txt'") == "hoc 755\nhoc 644\n"
    assert room.exists("a b") and not room.exists("khong-co")
    assert room.run("man ls | head -3", user="hoc").startswith("LS(1)")


def test_run_reports_failure(room):
    with pytest.raises(linuxkit.LabError, match="hong-roi"):
        room.run("echo hong-roi >&2; exit 3")
    assert room.run("echo x; exit 3", check=False) == "x\n"


def test_room_isolated(room):
    info = subprocess.run(
        ["docker", "inspect", "--format", "{{.HostConfig.Privileged}} {{len .Mounts}} {{.HostConfig.NetworkMode}}", room.name],
        capture_output=True, text=True, check=True,
    )
    assert info.stdout.strip() == "false 0 none"
    assert room.run("ls /sys/class/net").split() == ["lo"]


def test_home_is_limited(room):
    out = room.run("head -c 80M /dev/zero 2>&1 > day.bin; stat -c %s day.bin", user="hoc")
    assert "No space left on device" in out
    assert int(out.split()[-1]) <= 64 * 1024 * 1024


def test_sudo_only_when_enabled(room):
    assert "root" not in room.run("sudo -n id -un 2>/dev/null", user="hoc", check=False)
    with linuxkit.Room(sudo=True) as admin:
        assert admin.run("sudo -n id -un 2>&1", user="hoc") == "root\n"


def test_lab_commands_are_free(room):
    for name in linuxkit.LAB_COMMANDS:
        assert room.run(f"bash --norc -c 'type -a {name}' 2>/dev/null", check=False) == "", name


def test_request_carries_shell_state(room):
    term = Terminal(room.shell_argv())
    try:
        term.until()
        for line in ["export X='hai dòng'$'\\n''ok'; Y=2; alias gg='ls -l'; chao() { echo hi; }; IFS=,", "cd /tmp", "PATH=/khong-co"]:
            term.type(line)
            term.until()
        term.type("check")
        command, shell = room.request()
        room.reply("Đạt rồi")
        assert "Đạt rồi" in term.until()
    finally:
        term.close()
    assert command == "check"
    assert shell.cwd == "/tmp"
    assert shell.env["X"] == "hai dòng\nok" and "Y" not in shell.env
    assert shell.vars["Y"] == "2" and shell.vars["X"] == "hai dòng\nok"
    assert shell.aliases["gg"] == "ls -l"
    assert "chao" in shell.functions
    assert not [name for name in {*shell.vars, *shell.functions} if name.startswith("__lab")]


def test_reply_returns_when_nobody_waits(room):
    start = time.monotonic()
    room.reply("không ai đọc")
    assert time.monotonic() - start < 8


def test_read_rejects_directory_and_binary(room):
    room.put({"thu-muc/x": "", "anh.bin": b"\xff\xfe\x00"})
    room.run("mkfifo ong", user="hoc")
    for path, reason in [("thu-muc", "thư mục"), ("anh.bin", "văn bản"), ("khong-co", "Không có"), ("ong", "tệp thường")]:
        with pytest.raises(linuxkit.LabError, match=reason) as info:
            room.read(path)
        assert path in str(info.value)


@pytest.mark.parametrize("sig", [signal.SIGHUP, signal.SIGKILL])
def test_room_dies_with_owner(image, sig):
    code = "import linuxkit, time\nwith linuxkit.Room() as r:\n    print(r.name, flush=True)\n    time.sleep(60)"
    owner = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, text=True)
    name = owner.stdout.readline().strip()
    alive = ["docker", "ps", "-aq", "--filter", f"name={name}"]
    assert name and subprocess.run(alive, capture_output=True, text=True).stdout.strip()
    owner.send_signal(sig)
    owner.communicate()
    end = time.monotonic() + 5
    while subprocess.run(alive, capture_output=True, text=True).stdout.strip():
        assert time.monotonic() < end, "container còn sống sau 5 giây"
        time.sleep(0.2)


def test_close_removes_container(image):
    with linuxkit.Room() as opened:
        pass
    assert not subprocess.run(["docker", "ps", "-aq", "--filter", f"name={opened.name}"], capture_output=True, text=True).stdout


def test_leftovers_and_clean_only_touch_dead_owners(room):
    dead = subprocess.Popen(["true"])
    dead.wait()
    name = "linuxkit-test-mo-coi"
    subprocess.run(
        ["docker", "run", "-d", "--rm", "--init", "--name", name, "--label", f"linuxkit.pid={dead.pid}", linuxkit.image_tag(), "sleep", "60"],
        check=True, capture_output=True,
    )
    try:
        assert name in linuxkit.leftovers() and room.name not in linuxkit.leftovers()
        assert name in linuxkit.clean()
        assert linuxkit.leftovers() == []
        assert room.run("echo con-song") == "con-song\n"
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
