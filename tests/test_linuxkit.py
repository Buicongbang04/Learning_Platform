"""Test linuxkit: phòng tập container, vòng chơi, kết quả. Cần Docker; thiếu thì các test mở phòng tự skip."""

import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pytest

import linuxkit
from tests.linux_console import Terminal

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def image():
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        pytest.skip("Cần Docker đang chạy: https://docs.docker.com/engine/install/")
    linuxkit.ensure_image()


@pytest.fixture
def room(image):
    with linuxkit.Room() as opened:
        yield opened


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
    assert room.run("sudo -n id -un 2>/dev/null || echo bi-chan", user="hoc") == "bi-chan\n"
    with linuxkit.Room(sudo=True) as admin:
        assert admin.run("sudo -n id -un 2>&1", user="hoc") == "root\n"


def test_lab_commands_are_free(room):
    for name in linuxkit.LAB_COMMANDS:
        assert room.run(f"bash --norc -c 'type -a {name}' 2>/dev/null || echo khong-co") == "khong-co\n", name


def test_request_carries_shell_state(room):
    term = Terminal(room.shell_argv())
    try:
        term.until()
        for line in ["export X='hai dòng'$'\\n''ok'; Y=2; alias gg='ls -l'; chao() { echo hi; }; IFS=_", "ln -s /tmp lien-ket; cd lien-ket", "PATH=/khong-co"]:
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
    assert "cd lien-ket" in shell.history and "check" not in shell.history
    assert not [name for name in {*shell.vars, *shell.functions} if name.startswith("__lab")]


def test_cancelled_request_is_dropped(room):
    term = Terminal(room.shell_argv())
    try:
        term.until()
        for value in ("sai", "sai2"):
            os.write(term.fd, f"V={value}; check\n".encode())
            time.sleep(0.5)
            os.write(term.fd, b"\x03")
            term.until()
        term.type("V=dung; check")
        command, shell = room.request()
        assert (command, shell.vars["V"]) == ("check", "dung")
        room.reply("ket-qua-moi")
        assert "ket-qua-moi" in term.until()
    finally:
        term.close()


def test_control_p_reaches_the_shell(room):
    term = Terminal(room.shell_argv())
    try:
        term.until()
        term.type("echo lenh-cu")
        term.until()
        os.write(term.fd, b"\x10")
        term.until(b"echo lenh-cu", timeout=3)
        os.write(term.fd, b"\x11\x15echo con-day\n")
        term.until(b"\rcon-day")
    finally:
        term.close()


def test_exists_raises_when_room_is_gone(image):
    with linuxkit.Room() as opened:
        pass
    with pytest.raises(linuxkit.LabError):
        opened.exists("/etc/passwd")


def test_read_refuses_huge_file(room):
    room.run("head -c 6M /dev/zero | tr '\\0' a > to", user="hoc")
    with pytest.raises(linuxkit.Miss, match="quá lớn"):
        room.read("to")


def test_put_follows_directory_symlink(room):
    room.run("mkdir that; ln -s that link", user="hoc")
    room.put({"link/x": "1"})
    assert room.read("that/x") == "1"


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


MISSIONS = """
title: Bộ thử
missions:
  - id: tao
    task: "Tạo thư mục <<ten>>."
    hints: ["Có lệnh tạo thư mục."]
  - id: ghi
    task: "Ghi <<so>> vào so.txt."
    hints: ["Dùng echo.", "Dùng dấu lớn hơn."]
"""
SCENE = """
from linuxkit import Miss, expect_text


def setup_tao(room, rng):
    room.put({"san-co/x": ""})
    return {"ten": f"kho-{rng.randrange(10**6)}"}


def check_tao(room, facts, shell):
    if not room.exists(facts["ten"]):
        raise Miss(f"Chưa có {facts['ten']}.")


def setup_ghi(room, rng):
    return {"so": rng.randrange(10**6)}


def check_ghi(room, facts, shell):
    expect_text(room, "so.txt", f"{facts['so']}\\n")
"""
SOLUTION = """
tao: {type: ["mkdir <<ten>>"], note: "Tạo thư mục."}
ghi: {type: ["echo <<so>> > so.txt"], note: "Ghi đè tệp."}
"""


@pytest.fixture
def lab(tmp_path, monkeypatch):
    base = tmp_path / "track" / "modules" / "90-thu"
    exercise, solution = base / "exercises/basic/01-bo-thu", base / "solutions/basic/01-bo-thu"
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
        self.screen = self.until()

    def do(self, line: str) -> str:
        self.type(line)
        self.screen = self.until()
        return self.screen

    def value(self, pattern: str) -> str:
        return re.search(pattern, self.screen).group(1)

    def finish(self, line: str, text: str) -> str:
        os.write(self.fd, line.encode())
        return self.until(text.encode())


@pytest.fixture
def game(image, lab):
    games = []

    def start(*args):
        games.append(Game(*(args or ("90/basic/01",))))
        return games[-1]

    yield start
    for one in games:
        one.close()


def test_load_set_and_wrong_key(lab):
    loaded = linuxkit.load_set("90/basic/01")
    assert (loaded.key, loaded.title, [m.id for m in loaded.missions]) == ("90/basic/01", "Bộ thử", ["tao", "ghi"])
    for wrong in ["90/basic/02", "90/basic/1", "linh tinh", "../x"]:
        with pytest.raises(linuxkit.LabError, match="90/basic/01"):
            linuxkit.load_set(wrong)


def test_same_seed_same_scene(room, lab):
    mission = linuxkit.load_set("90/basic/01").missions[0]
    facts = [linuxkit.build_scene(room, "90/basic/01", mission, seed) for seed in ("5", "5", "6")]
    assert facts[0] == facts[1] != facts[2]


def test_play_all_commands(game):
    g = game()
    assert "[1/2]" in g.screen and "Bộ thử" in g.screen
    first = g.value(r"(kho-\d+)")
    assert first in g.do("task")
    assert f"Chưa có {first}" in g.do("check")
    assert "Có lệnh tạo thư mục" in g.do("hint")
    g.do("redo")
    second = g.value(r"(kho-\d+)")
    assert second != first and "[1/2]" in g.screen
    g.do(f"mkdir {second}")
    assert "[2/2]" in g.do("check")
    results = linuxkit.Results()
    assert results.passed("90/basic/01") == {"tao"}
    assert "chưa đạt" in g.finish("skip\n", "Còn lại")
    entry = results.load()["missions"]
    assert entry["90/basic/01#tao"]["fails"] == 1 and entry["90/basic/01#ghi"]["skips"] == 1


def test_finish_set_then_replay_from_start(game):
    g = game()
    g.do(f"mkdir {g.value(r'(kho-[0-9]+)')}")
    g.do("check")
    g.do(f"echo {g.value(r'Ghi ([0-9]+)')} > so.txt")
    assert "Chạy test" in g.finish("check\n", "Chạy test")
    assert linuxkit.Results().passed("90/basic/01") == {"tao", "ghi"}
    assert "[1/2]" in game().screen


@pytest.mark.parametrize("leave", ["quit\n", "exit\n", "\x04"])
def test_leave_saves_and_resumes(game, leave):
    g = game()
    g.do(f"mkdir {g.value(r'(kho-[0-9]+)')}")
    g.do("check")
    g.finish(leave, "Đã lưu")
    os.waitpid(g.pid, 0)
    assert not [n for n in rooms() if n.startswith(f"linuxkit-{g.pid}-")]
    g.pid = None
    assert "[2/2]" in game().screen


def rooms() -> list[str]:
    out = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"], capture_output=True, text=True, check=True)
    return out.stdout.split()


def test_kill_mid_mission_keeps_earlier_passes(game):
    g = game()
    g.do(f"mkdir {g.value(r'(kho-[0-9]+)')}")
    g.do("check")
    os.kill(g.pid, signal.SIGKILL)
    end = time.monotonic() + 5
    while [n for n in rooms() if n.startswith(f"linuxkit-{g.pid}-")]:
        assert time.monotonic() < end
        time.sleep(0.2)
    assert linuxkit.Results().passed("90/basic/01") == {"tao"}


def test_check_survives_deleted_home_and_custom_prompt(game):
    g = game()
    g.do("rm -rf ~/* ~/.[a-z]*; mkdir /tmp/xoa; cd /tmp/xoa; rmdir /tmp/xoa")
    assert "Chưa có" in g.do("check")
    g.do("set -u; set -o noclobber; IFS=a; PATH=")
    assert "Chưa có" in g.do("check")
    os.write(g.fd, b"PS1='>'; unset PROMPT_COMMAND\ncheck\n")
    g.until("Chưa có".encode())
    os.write(g.fd, b"redo\n")
    assert "[1/2]" in g.until("Tạo thư mục".encode())


def test_interrupted_command_does_not_block_next(game):
    g = game()
    os.write(g.fd, b"check\n\x03")
    g.until()
    time.sleep(4)
    assert "Tạo thư mục" in g.do("task")


def test_revealed_is_not_passed(game):
    g = game()
    g.do("hint")
    assert "chưa tính là đạt" in g.screen
    g.do("hint")
    g.do(f"mkdir {g.value(r'mkdir (kho-[0-9]+)')}")
    g.do("check")
    assert "[2/2]" in g.screen
    assert linuxkit.Results().passed("90/basic/01") == set()


def test_broken_scene_is_not_learners_fault(game, lab):
    (lab / "scene.py").write_text(SCENE.replace('raise Miss(f"Chưa có {facts[\'ten\']}.")', "raise KeyError('hong')"))
    g = game()
    assert "Lỗi của bộ bài" in g.do("check")
    assert linuxkit.Results().load()["missions"] == {}


def test_free_room(image, lab):
    g = Game()
    try:
        assert "Phòng tự do" in g.screen
        assert "không chấm" in g.do("check")
        assert "webshop" in g.do("ls")
    finally:
        g.close()


def test_play_needs_terminal(lab):
    done = subprocess.run([sys.executable, "-m", "linuxkit", "play", "90/basic/01"], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    assert done.returncode == 1 and "terminal" in done.stderr and "Traceback" not in done.stderr


def test_tree(room):
    room.put({"kho/a b/-x\ny": "1", "kho/z": "1", "tep": "1"})
    room.run("ln -s z kho/lk; ln -s /khong-co kho/gay; mkdir kho/rong", user="hoc")
    found = linuxkit.tree(room, "kho")
    digest = found["z"]
    assert len(digest) == 32
    assert found == {"": "d", "a b": "d", "a b/-x\ny": digest, "z": digest, "lk": "-> z", "gay": "-> /khong-co", "rong": "d"}
    assert linuxkit.tree(room, "tep") == {"": digest}
    assert linuxkit.tree(room, "khong-co") == {}


def test_expect_kept(room):
    room.put({"a": "1\nmoi\n2\n3\n", "b": "2\n1\n3\n"})
    linuxkit.expect_kept(room, "a", "1\n\n2\n3\n")
    room.put({"a": "1\nPS1=y\n2\n3\n"})
    linuxkit.expect_kept(room, "a", "1\nPS1=x\n2\n", editable="PS1=")
    with pytest.raises(linuxkit.Miss, match="PS1=z"):
        linuxkit.expect_kept(room, "a", "1\nPS1=x\nPS1=z\n2\n", editable="PS1=")
    with pytest.raises(linuxkit.Miss, match="'2'"):
        linuxkit.expect_kept(room, "b", "1\n2\n3\n")


def test_fresh_shell_reads_startup_files(room):
    room.run("echo 'echo ồn ào; alias xin=\"echo chao\"; export A=1' >> .bashrc; echo 'export B=2' >> .profile", user="hoc")
    assert linuxkit.fresh_shell(room, "alias xin; echo $A-$B-$HOME") == "alias xin='echo chao'\n1--/home/hoc\n"
    assert linuxkit.fresh_shell(room, "echo $A-$B", login=True) == "1-2\n"


def test_expect_text_messages(room):
    room.put({"dung": "a\nb", "rong": "", "dao": "b\na\n", "khac": "a\nc\n", "thieu": "a\n", "crlf": "a\r\nb\r\n", "nhi": b"\xff\x00", "d/x": ""})
    linuxkit.expect_text(room, "dung", "a\nb\n")
    cases = {"khong-co": "Không có", "rong": "trống", "dao": "thứ tự", "khac": "Dòng 2", "thieu": "1 dòng", "crlf": "CRLF", "nhi": "văn bản", "d": "thư mục"}
    for path, words in cases.items():
        with pytest.raises(linuxkit.Miss, match=words):
            linuxkit.expect_text(room, path, "a\nb\n")


@pytest.mark.parametrize("content", ["{hỏng", "[]", '{"missions": 3}', '{"missions": {"90/basic/01#tao": {"seconds": 3}}}', '{"missions": {"90/basic/01#tao": {"fails": "3"}}}', '{"missions": {"90/basic/01#tao": {"due": 5}}}', '{"missions": {"90/basic/01#tao": {"interval": 5}}}'])
def test_broken_results_file_is_set_aside(lab, content, capsys):
    results = linuxkit.Results()
    results.path.parent.mkdir(parents=True)
    results.path.write_text(content)
    results.record("90/basic/01", "tao", "clean", 3)
    assert results.passed("90/basic/01") == {"tao"}
    assert [p.read_text() for p in results.path.parent.glob("results.json.hong-*")] == [content]
    assert "hỏng" in capsys.readouterr().out


def test_old_results_gain_new_fields(lab):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 3)
    data = json.loads(results.path.read_text())
    del data["missions"]["90/basic/01#tao"]["reveals"]
    results.path.write_text(json.dumps(data))
    assert results.passed("90/basic/01") == {"tao"}
    assert results.load()["missions"]["90/basic/01#tao"]["reveals"] == 0


def test_unwritable_results_are_reported(lab):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 3)
    results.path.parent.chmod(0o500)
    try:
        for action in (results.check_writable, lambda: results.record("90/basic/01", "vao", "clean", 3)):
            with pytest.raises(linuxkit.LabError, match="Không ghi được kết quả"):
                action()
    finally:
        results.path.parent.chmod(0o700)
    assert results.passed("90/basic/01") == {"tao"}


def test_unreadable_results_are_reported(lab, capsys):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 3)
    results.path.chmod(0)
    for command in ("stats", "review"):
        assert linuxkit.main([command]) == 1
        assert "results.json" in capsys.readouterr().err
    results.path.chmod(0o600)
    results.path.write_text("{hỏng")
    results.path.parent.chmod(0o500)
    try:
        assert linuxkit.main(["stats"]) == 1
    finally:
        results.path.parent.chmod(0o700)
    assert "results.json" in capsys.readouterr().err


def test_room_errors_are_not_docker_problems(room):
    with pytest.raises(linuxkit.LabError, match="Permission denied"):
        room.run("cat /etc/shadow", user="hoc")


def test_full_disk_keeps_old_results(lab, monkeypatch):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 3)

    def full(*_, **__):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(Path, "write_text", full)
    with pytest.raises(linuxkit.LabError, match="No space left"):
        results.record("90/basic/01", "vao", "clean", 3)
    assert results.passed("90/basic/01") == {"tao"}


def test_sets_are_listed_in_learning_order():
    keys = list(linuxkit.set_dirs())
    assert keys[0] == "00/basic/01" and keys[-1].startswith("m")
    assert keys.index("01/basic/03") < keys.index("01/intermediate/01") < keys.index("01/advanced/01") < keys.index("02/basic/01")


def test_playground_order_is_fixed(monkeypatch):
    class Recorder:
        def put(self, files):
            self.names = list(files)

    real, room = Path.rglob, Recorder()
    monkeypatch.setattr(Path, "rglob", lambda self, pattern: reversed(sorted(real(self, pattern))))
    linuxkit._playground(room, None)
    assert room.names == sorted(room.names, key=lambda name: name.split("/"))


@pytest.mark.parametrize(
    "error,message",
    [
        ("permission denied while trying to connect to the docker API at unix:///var/run/docker.sock", "nhóm docker"),
        ("failed to connect to the docker API at unix:///var/run/docker.sock: check if the path is correct: no such file or directory", "chưa chạy"),
        ("Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?", "chưa chạy"),
    ],
)
def test_docker_problems_are_explained(tmp_path, monkeypatch, capsys, error, message):
    fake = tmp_path / "docker"
    fake.write_text(f"#!/bin/sh\necho '{error}' >&2\nexit 1\n")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    assert linuxkit.main(["prepare"]) == 1
    assert message in capsys.readouterr().err
    assert linuxkit.main(["doctor"]) == 1
    assert message in capsys.readouterr().out


def test_doctor_accepts_four_gb_machine(image, monkeypatch, capsys):
    monkeypatch.setattr(linuxkit.os, "sysconf", lambda name: 4096 if name == "SC_PAGE_SIZE" else int(3.8 * 2**30 / 4096))
    linuxkit.main(["doctor"])
    assert "✔ RAM" in capsys.readouterr().out


def test_two_writers_keep_both_results(lab):
    code = "import linuxkit,sys\nfor i in range(40): linuxkit.Results().record(sys.argv[1], f'm{i}', 'clean', 1)"
    writers = [subprocess.Popen([sys.executable, "-c", code, key], cwd=ROOT) for key in ("x", "y")]
    assert [w.wait() for w in writers] == [0, 0]
    assert len(linuxkit.Results().passed("x")) == len(linuxkit.Results().passed("y")) == 40


def test_verify_set_accepts_good_set(image, lab):
    assert linuxkit.verify_set("90/basic/01", seeds=[1]) == []


def test_verify_set_catches_bad_set(image, lab):
    scene, solution = lab / "scene.py", Path(str(lab).replace("exercises", "solutions")) / "solution.yaml"
    scene.write_text(SCENE.replace("if not room.exists", "if False and not room.exists"))
    solution.write_text(SOLUTION.replace("> so.txt", "> sai.txt"))
    errors = linuxkit.verify_set("90/basic/01", seeds=[1])
    assert len(errors) == 2
    assert "tao" in errors[0] and "chưa làm gì" in errors[0]
    assert "ghi" in errors[1] and "Không có so.txt" in errors[1]


def test_verify_set_plays_other_ways(image, lab):
    solution = Path(str(lab).replace("exercises", "solutions")) / "solution.yaml"
    ways = SOLUTION.replace('note: "Tạo thư mục."', 'note: x, also: [["mkdir -p <<ten>>/a"], ["true"]], wrong: [["touch <<ten>>x"], ["mkdir <<ten>>"]]')
    solution.write_text(ways)
    errors = linuxkit.verify_set("90/basic/01", seeds=[1])
    assert len(errors) == 2
    assert "also 2" in errors[0] and "wrong 2" in errors[1]


@pytest.mark.parametrize("line", ['"vi x"', '"PS1=; unset PROMPT_COMMAND"', '{raw: "", show: x}', "[5]"])
def test_verify_set_never_hangs(image, lab, line, monkeypatch):
    monkeypatch.setattr(linuxkit, "PROMPT_WAIT", 2)
    solution = Path(str(lab).replace("exercises", "solutions")) / "solution.yaml"
    solution.write_text(SOLUTION.replace('"mkdir <<ten>>"', line))
    errors = linuxkit.verify_set("90/basic/01", seeds=[1])
    assert len(errors) == 1 and "tao" in errors[0]


def test_verify_set_reports_setup_and_hint_errors(image, lab):
    (lab / "scene.py").write_text(SCENE.replace('room.put({"san-co/x": ""})', "raise ValueError('hong-canh')"))
    (lab / "missions.yaml").write_text(MISSIONS.replace("Dùng echo.", "Dùng <<soo>>."))
    errors = linuxkit.verify_set("90/basic/01", seeds=[1])
    assert "hong-canh" in errors[0] and "soo" in errors[1]


def test_bad_hint_keeps_the_room_open(game, lab):
    (lab / "missions.yaml").write_text(MISSIONS.replace("Có lệnh tạo thư mục.", "Dùng <<tenn>>."))
    g = game()
    assert "Lỗi của bộ bài" in g.do("hint")
    assert "Tạo thư mục" in g.do("task")


def test_screen_is_restored_after_passing_inside_tmux(game):
    g = game()
    name = g.value(r"(kho-[0-9]+)")
    g.type("tmux")
    time.sleep(1.5)
    g.type(f"mkdir {name}; check")
    screen = g.until(b"[2/2]")
    assert screen.index("\x1b[?1049h") < screen.rindex("\x1b[?1049l") < screen.index("✔")


@pytest.mark.parametrize("milestone", ["m01", "m02"])
def test_capstone(image, milestone):
    assert linuxkit.verify_set(milestone) == []


def test_sample_set(image):
    assert linuxkit.verify_set("01/basic/01") == []


@pytest.mark.parametrize(
    "outcome,interval,expected",
    [
        ("clean", None, 1), ("clean", 1, 3), ("clean", 3, 7), ("clean", 7, 21), ("clean", 21, None),
        ("hinted", 7, 7), ("hinted", None, 1), ("failed", 21, 1), ("revealed", 7, 1),
    ],
)
def test_next_interval(outcome, interval, expected):
    assert linuxkit.next_interval(outcome, interval) == expected


DAY = date(2026, 12, 23)


def entry(results, ref="90/basic/01#tao"):
    return results.load()["missions"][ref]


def test_schedule_moves_only_when_due(lab):
    results = linuxkit.Results()
    for today, due in [(0, 1), (0, 1), (1, 4), (2, 4), (4, 11), (11, 32), (32, None), (40, None)]:
        results.record("90/basic/01", "tao", "clean", 5, today=DAY + timedelta(days=today))
        assert entry(results)["due"] == (due and (DAY + timedelta(days=due)).isoformat())
    results.record("90/basic/01", "tao", "failed", 5, today=DAY)
    assert entry(results)["due"] == "2026-12-24" and entry(results)["passed"]


def test_pass_after_misses_comes_back_tomorrow(lab):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 5, today=DAY)
    later = DAY + timedelta(days=1)
    results.record("90/basic/01", "tao", "failed", 5, today=later)
    results.record("90/basic/01", "tao", "clean", 5, missed=True, today=later)
    assert entry(results)["due"] == "2026-12-25"


def test_review_queue_order_and_limit(lab):
    results = linuxkit.Results()
    assert linuxkit.review_queue(results, DAY) == []
    results.record("90/basic/01", "tao", "clean", 5, today=DAY - timedelta(days=9))
    results.record("90/basic/01", "ghi", "failed", 5, today=DAY - timedelta(days=1))
    results.record("90/basic/01", "da-bo-khoi-bai", "failed", 5, today=DAY - timedelta(days=1))
    assert [m.id for _, m in linuxkit.review_queue(results, DAY)] == ["ghi", "tao"]
    assert [m.id for _, m in linuxkit.review_queue(results, DAY, limit=1)] == ["ghi"]
    assert linuxkit.review_queue(results, DAY - timedelta(days=5))[0][1].id == "tao"


def test_exam_is_not_reviewed(tmp_path, monkeypatch):
    monkeypatch.setenv("LINUXKIT_HOME", str(tmp_path))
    results = linuxkit.Results()
    results.record("m06", "bai-thi", "failed", 5, today=DAY - timedelta(days=9))
    results.record("m03", "nguoi-cu", "failed", 5, today=DAY - timedelta(days=9))
    assert [m.id for _, m in linuxkit.review_queue(results, DAY, vm=True)] == ["nguoi-cu"]


def test_next_review_date_ignores_the_exam(lab, capsys):
    results = linuxkit.Results()
    results.record("m06", "bai-thi", "clean", 5, today=date.today() - timedelta(days=5))
    results.record("90/basic/01", "tao", "clean", 5)
    assert linuxkit.main(["review"]) == 0
    assert (date.today() + timedelta(days=1)).isoformat() in capsys.readouterr().out


def test_review_plays_due_missions(image, lab):
    results = linuxkit.Results()
    results.record("90/basic/01", "tao", "clean", 5, today=date.today() - timedelta(days=3))
    term = Terminal([sys.executable, "-m", "linuxkit", "review"])
    try:
        screen = term.until()
        assert "[1/1]" in screen
        term.type(f"mkdir {re.search(r'(kho-[0-9]+)', screen).group(1)}")
        term.until()
        term.type("check")
        term.until("Xong lượt ôn".encode())
    finally:
        term.close()
    assert entry(results)["due"] == (date.today() + timedelta(days=3)).isoformat()


def test_review_with_nothing_due(lab, capsys):
    linuxkit.Results().record("90/basic/01", "tao", "clean", 5)
    assert linuxkit.main(["review"]) == 0
    assert (date.today() + timedelta(days=1)).isoformat() in capsys.readouterr().out


def test_review_when_everything_is_done(lab, capsys):
    results = linuxkit.Results()
    for days in (0, 1, 4, 11, 32):
        results.record("90/basic/01", "tao", "clean", 5, today=DAY + timedelta(days=days))
    assert linuxkit.main(["review"]) == 0
    assert "đã ôn xong" in capsys.readouterr().out


def test_lab_commands_stay_out_of_history(game):
    g = game()
    g.do("echo mot-hai")
    g.do("check")
    assert g.do("!!").count("mot-hai") >= 2
    g.do("check ")
    assert g.do("!!").count("mot-hai") >= 2


def test_clean_shell_ignores_broken_startup_files(room):
    room.run("echo 'exit' >> .bashrc; echo 'exit' >> .profile", user="hoc")
    term = Terminal(room.shell_argv(clean=True))
    try:
        term.until()
        term.type("type ls")
        assert "aliased" in term.until()
    finally:
        term.close()


def test_check_set_reads_results_without_docker(lab, monkeypatch):
    monkeypatch.delenv("SOLUTION", raising=False)
    monkeypatch.setenv("PATH", "")
    test_file = str(lab / "tests" / "test_missions.py")
    linuxkit.Results().record("90/basic/01", "tao", "clean", 5)
    with pytest.raises(pytest.fail.Exception) as info:
        linuxkit.check_set(test_file)
    assert "ghi" in str(info.value) and "tao" not in str(info.value) and "linuxkit play 90/basic/01" in str(info.value)
    linuxkit.Results().record("90/basic/01", "ghi", "hinted", 5)
    linuxkit.check_set(test_file)


def test_check_set_verifies_solution(image, lab, monkeypatch):
    monkeypatch.setenv("SOLUTION", "1")
    solution = Path(str(lab).replace("exercises", "solutions")) / "solution.yaml"
    solution.write_text(SOLUTION.replace("mkdir <<ten>>", "true"))
    with pytest.raises(pytest.fail.Exception, match="tao"):
        linuxkit.check_set(str(lab / "tests" / "test_missions.py"))


def test_stats_output(lab, capsys):
    results = linuxkit.Results()
    for seconds in (90, 20):
        results.record("90/basic/01", "tao", "clean", seconds)
    results.record("90/basic/01", "ghi", "failed", 5)
    assert linuxkit.main(["stats"]) == 0
    out = capsys.readouterr().out
    assert "90/basic/01" in out and "1/2" in out
    assert "1 phút 30 giây" in out and "20 giây" in out
    assert "ghi" in out and "1 lần" in out


def test_without_removes_tools(game, lab):
    path = lab / "missions.yaml"
    path.write_text(MISSIONS.replace("title: Bộ thử", "title: Bộ thử\nwithout: [vim, vi, sed]"))
    g = game()
    for tool in ("vim", "vi", "sed"):
        assert f"{tool}: command not found" in g.do(f"{tool} --version")
    assert "GNU nano" in g.do("nano --version")
    assert "Chưa có kho-" in g.do("check")


def test_without_unknown_tool_is_reported(lab, image, capsys):
    (lab / "missions.yaml").write_text(MISSIONS.replace("title: Bộ thử", "title: Bộ thử\nwithout: [khong-co-lenh]"))
    assert any("khong-co-lenh" in error for error in linuxkit.verify_set("90/basic/01", seeds=[1]))


def test_shell_reports_jobs(room):
    term = Terminal(room.shell_argv())
    try:
        term.until()
        term.type("sleep 301 & sleep 302")
        time.sleep(1)
        os.write(term.fd, b"\x1a")
        term.until()
        term.type("check")
        _, shell = room.request()
        room.reply("ok")
        term.until()
    finally:
        term.close()
    commands = {pid: room.run(f"tr '\\0' ' ' < /proc/{pid}/cmdline").strip() for pid in shell.jobs}
    assert {commands[pid]: state for pid, state in shell.jobs.items()} == {"sleep 301": "Running", "sleep 302": "Stopped"}


def test_prompt_found_after_job_notice():
    mark, ready = b"\x1b]133;A\x07", b"\x1b[?2004h"
    assert linuxkit.at_prompt(b"x" + mark + ready)
    assert linuxkit.at_prompt(mark + b"\r\n[1]+  Stopped                 sleep 303\r\n" + ready + b"$ ")
    assert not linuxkit.at_prompt(ready + b"dang go" + mark)
    assert not linuxkit.at_prompt(mark)


def test_quit_with_running_jobs_leaves_nothing(game):
    g = game()
    g.do("nohup sleep 500 & sleep 501 &")
    g.finish("quit\n", "Đã lưu")
    os.waitpid(g.pid, 0)
    assert not [n for n in rooms() if n.startswith(f"linuxkit-{g.pid}-")]
    g.pid = None


def test_silent_room_ends_the_play_with_a_reason(image, lab, monkeypatch, capsys):
    def silent(*_):
        raise linuxkit.RoomLost("Phòng không trả lời.")

    monkeypatch.setattr(linuxkit.Room, "request", silent)
    loaded = linuxkit.load_set("90/basic/01")
    assert not linuxkit.play([("90/basic/01", loaded.missions[0])], None)
    assert "Phòng không trả lời." in capsys.readouterr().out
