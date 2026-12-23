"""Test phòng tập máy ảo của linuxkit. Cần KVM và máy gốc (`linuxkit prepare --vm`); thiếu thì skip."""

import fcntl
import os
import signal
import struct
import subprocess
import sys
import termios
import time

import pytest

import linuxkit
import linuxvm
from tests.linux_console import Terminal

SCENE = """
from linuxkit import Miss, expect_text


def setup_tao(room, rng):
    return {"ten": f"kho-{rng.randrange(10**6)}"}


def check_tao(room, facts, shell):
    if not room.exists(facts["ten"]):
        raise Miss(f"Chưa có {facts['ten']}.")


def setup_dia(room, rng):
    return {}


def check_dia(room, facts, shell):
    expect_text(room, "dia.txt", "vdb\\n")
"""
MISSIONS = """
title: Bộ thử máy ảo
room: vm
disks: [0.5]
missions:
  - {id: tao, task: "Tạo thư mục <<ten>>.", hints: ["Có lệnh tạo thư mục."]}
  - {id: dia, task: "Ghi tên đĩa 512 MB vào dia.txt.", hints: ["lsblk"]}
"""
SOLUTION = """
tao: {type: ["mkdir <<ten>>"], note: "x", also: [["sudo -u hoc mkdir ~/<<ten>>"]], wrong: [["mkdir khac"]]}
dia: {type: ["lsblk -dno NAME,SIZE | awk '$2 == \\"512M\\" {print $1}' > dia.txt"], note: "x"}
"""


@pytest.fixture(scope="session", autouse=True)
def golden():
    if not linuxvm.available():
        pytest.skip(linuxvm.NEED_KVM)
    linuxvm.ensure_golden()


@pytest.fixture
def lab(tmp_path, monkeypatch):
    base = tmp_path / "track" / "modules" / "91-thu"
    exercise, solution = base / "exercises/basic/01-may-ao", base / "solutions/basic/01-may-ao"
    exercise.mkdir(parents=True)
    solution.mkdir(parents=True)
    (exercise / "missions.yaml").write_text(MISSIONS)
    (exercise / "scene.py").write_text(SCENE)
    (solution / "solution.yaml").write_text(SOLUTION)
    monkeypatch.setenv("LINUXKIT_TRACK", str(tmp_path / "track"))
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path / "home"))
    return exercise


class Game(Terminal):
    def __init__(self, *args):
        super().__init__([sys.executable, "-m", "linuxkit", "play", *args])
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 100, 0, 0))
        self.screen = self.until(timeout=90)

    def do(self, line, timeout=30.0):
        self.type(line)
        self.screen = self.until(timeout=timeout)
        return self.screen


@pytest.fixture
def game(lab):
    games = []

    def start(*args):
        games.append(Game(*(args or ("91/basic/01",))))
        return games[-1]

    yield start
    for one in games:
        one.close()


def machines() -> list[str]:
    out = subprocess.run(["pgrep", "-af", "qemu-system.*linuxkit-vm-"], capture_output=True, text=True).stdout
    return out.splitlines()


def gone(pid: int) -> None:
    end = time.monotonic() + 5
    while any(f"linuxkit-vm-{pid}-" in line for line in machines()):
        assert time.monotonic() < end, "QEMU còn sống sau 5 giây"
        time.sleep(0.1)


def test_room_is_isolated_and_has_disks(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom(disks=[0.5, 1]) as room:
        assert room.run("ls /sys/class/net").split() == ["lo"]
        assert room.run("lsblk -dbno NAME,SIZE | sort").split() == ["vda", str(3 * 2**30), "vdb", str(2**29), "vdc", str(2**30)]
        assert room.run("systemctl is-system-running --wait").strip() == "running"
        room.put({"a b/-dấu.txt": "x\n"})
        assert room.read("a b/-dấu.txt") == "x\n" and room.run("id -un", user="hoc") == "hoc\n"
        with pytest.raises(linuxkit.LabError, match="hong-roi"):
            room.run("echo hong-roi >&2; exit 3")
        assert not list(room.dir.glob("*.qcow2"))
        folder = room.dir
    assert not folder.exists()


def test_play_through(game, lab):
    g = game()
    name = g.screen.split("Tạo thư mục ")[1].split(".")[0]
    assert "stty" not in g.screen
    assert "30 100" in g.do("stty size")
    assert f"Chưa có {name}" in g.do("check")
    assert "Có lệnh tạo thư mục" in g.do("hint")
    g.do(f"mkdir {name}")
    screen = g.do("check", timeout=90)
    assert "Đạt" in screen and "[2/2]" in screen
    os.write(g.fd, b"quit\n")
    g.until("Đã lưu".encode())
    assert linuxkit.Results().passed("91/basic/01") == {"tao"}


def test_nothing_types_on_console_before_the_learner(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom() as room:
        assert room.run("pgrep -t ttyS0 || echo trong") == "trong\n"


def test_resize_reaches_the_guest(game):
    g = game()
    fcntl.ioctl(g.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 41, 133, 0, 0))
    os.kill(g.pid, signal.SIGWINCH)
    time.sleep(1)
    assert "41 133" in g.do("stty size")


@pytest.mark.parametrize("leave", ["quit\n", "exit\n", "\x04"])
def test_leaving_saves_and_cleans(game, leave):
    g = game()
    os.write(g.fd, leave.encode())
    g.until("Đã lưu".encode())
    os.waitpid(g.pid, 0)
    pid, g.pid = g.pid, None
    gone(pid)
    assert linuxvm.leftovers() == []


@pytest.mark.parametrize("sig", [signal.SIGHUP, signal.SIGKILL])
def test_machine_dies_with_owner(game, sig):
    g = game()
    os.kill(g.pid, sig)
    os.waitpid(g.pid, 0)
    pid, g.pid = g.pid, None
    gone(pid)
    linuxvm.clean()
    assert linuxvm.leftovers() == []


def test_reboot_keeps_the_room(game):
    g = game()
    name = g.screen.split("Tạo thư mục ")[1].split(".")[0]
    g.do(f"mkdir {name}; sync")
    g.type("sudo reboot")
    g.until(b"GNU GRUB", timeout=60)
    g.until(timeout=60)
    assert "[2/2]" in g.do("check", timeout=90)


def test_poweroff_ends_the_play(game):
    g = game()
    g.type("sudo poweroff")
    g.until("Máy ảo đã tắt".encode(), timeout=60)


def test_lab_commands_work_in_tmux_and_root_shell(game):
    g = game()
    g.do("sudo -i")
    assert "Chưa có" in g.do("check")
    g.do("exit")
    g.type("tmux new -s a")
    time.sleep(1.5)
    g.type("check")
    g.until("Chưa có".encode())


def test_rescue_from_broken_fstab(game):
    g = game()
    g.do("echo '/dev/khong-co /data ext4 defaults,x-systemd.device-timeout=2s 0 2' | sudo tee -a /etc/fstab")
    g.type("sudo reboot")
    g.until(b"maintenance", timeout=60)
    time.sleep(0.5)
    g.type("lab")
    g.until()
    g.do("sed -i /khong-co/d /etc/fstab")
    g.type("reboot")
    g.until(b"GNU GRUB", timeout=60)
    g.until(timeout=60)
    assert "Chưa có" in g.do("check")


def test_verify_set_runs_vm_missions(lab):
    assert linuxkit.verify_set("91/basic/01", seeds=[1]) == []


def test_missing_kvm_skips_the_exercise(lab, monkeypatch):
    test = lab / "tests" / "test_missions.py"
    monkeypatch.setattr(linuxvm, "available", lambda: False)
    with pytest.raises(pytest.skip.Exception, match="/dev/kvm"):
        linuxkit.check_set(str(test))


def test_review_takes_vm_missions_only_when_asked(lab, monkeypatch):
    results = linuxkit.Results()
    results.record("91/basic/01", "tao", "failed", 3)
    due = linuxkit.date.fromisoformat("2100-01-01")
    assert linuxkit.review_queue(results, due) == []
    assert [mission.id for _, mission in linuxkit.review_queue(results, due, vm=True)] == ["tao"]


def test_low_memory_is_reported(monkeypatch):
    monkeypatch.setattr(linuxvm, "MEMORY_MB", 10**7)
    with pytest.raises(linuxkit.LabError, match="RAM"):
        linuxvm.VmRoom()


def test_scene_can_reboot(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom() as room:
        room.run("echo truoc > /root/a; sync")
        room.reboot()
        assert room.run("cat /root/a; systemctl is-system-running --wait") == "truoc\nrunning\n"


def test_silent_machine_is_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom() as room:
        monkeypatch.setattr(linuxvm, "CALL_WAIT", 1)
        with pytest.raises(linuxkit.LabError, match="không trả lời"):
            room.run("sleep 5")
        monkeypatch.setattr(linuxvm, "CALL_WAIT", 20)
        assert room.run("echo con") == "con\n"


def test_call_lost_by_a_restarted_agent_is_reported_soon(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom() as room:
        began = time.monotonic()
        with pytest.raises(linuxkit.RoomLost, match="không trả lời"):
            room.run("systemctl restart lab-agent; sleep 60")
        assert time.monotonic() - began < 20
        assert room.run("echo con") == "con\n"


def test_escape_key_leaves_a_dead_machine(game):
    g = game()
    g.type("sudo systemctl stop lab-agent; sudo rm -r /run/lab")
    g.until()
    assert "chưa sẵn sàng" in g.do("check")
    for _ in range(3):
        os.write(g.fd, b"\x1d")
        time.sleep(0.1)
    pid, g.pid = g.pid, None
    assert os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == 0
    gone(pid)


def test_grub_menu_opens_on_reboot(game):
    g = game()
    g.type("sudo reboot")
    g.until(b"GNU GRUB", timeout=60)
    g.until(timeout=60)


def test_interrupted_build_is_cleaned(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(linuxvm, "GOLDENS", tmp_path)
    (tmp_path / ".dung-99999999").mkdir()
    (tmp_path / f".dung-{os.getpid()}").mkdir()
    assert linuxvm.leftovers() == [".dung-99999999"]
    linuxvm.clean()
    assert linuxvm.leftovers() == [] and (tmp_path / f".dung-{os.getpid()}").is_dir()


def test_full_disk_is_reported(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    monkeypatch.setattr(linuxvm.shutil, "disk_usage", lambda _: linuxvm.shutil._ntuple_diskusage(10, 10, 0))
    with pytest.raises(linuxkit.LabError, match="Ổ đĩa"):
        linuxvm.VmRoom()


def test_reboot_that_loses_simulated_machines_is_explained(lab, game):
    scene = lab / "scene.py"
    scene.write_text(SCENE.replace("def setup_tao(room, rng):\n", "def setup_tao(room, rng):\n    room.run('ip netns add kho')\n"))
    g = game()
    g.type("sudo reboot")
    g.until(b"GNU GRUB", timeout=60)
    g.until(timeout=60)
    assert "Gõ redo" in g.do("check", timeout=60)


def test_poweroff_while_checking_ends_the_play(lab, game):
    (lab / "scene.py").write_text(SCENE.replace("def check_tao(room, facts, shell):\n", "def check_tao(room, facts, shell):\n    room.run('systemctl poweroff --force; sleep 30')\n"))
    g = game()
    g.type("check")
    g.until("Làm lại nhiệm vụ này".encode(), timeout=90)


def test_qemu_error_is_shown(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    monkeypatch.setattr(linuxvm, "_need_memory", lambda *_: None)
    monkeypatch.setattr(linuxvm, "MEMORY_MB", 10**9)
    with pytest.raises(linuxkit.LabError, match="Không mở được máy ảo: .*(memory|RAM)"):
        linuxvm.VmRoom()
    assert not list((tmp_path / "vm").iterdir())


def test_console_does_not_log_in_before_the_learner(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    with linuxvm.VmRoom() as room:
        for _ in range(2):
            assert room.run("journalctl -b --no-pager | grep -c 'Started serial-getty' || true").strip() == "0"
            assert room.run("systemctl --failed --no-legend") == ""
            room.reboot()
