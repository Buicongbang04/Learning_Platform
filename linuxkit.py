"""Phòng tập terminal của track Linux: mỗi nhiệm vụ chạy trong một container riêng, chấm bằng trạng thái để lại."""

import argparse
import base64
import contextlib
import difflib
import fcntl
import hashlib
import importlib.util
import io
import itertools
import json
import os
import posixpath
import pty
import queue
import random
import re
import secrets
import select
import shutil
import subprocess
import sys
import tarfile
import tempfile
import termios
import threading
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
IMAGE_DIR = ROOT / "setup" / "linux"
HOME = "/home/hoc"
LABEL = "linuxkit.pid"
LAB_COMMANDS = ("task", "check", "hint", "redo", "skip", "quit")
LEVELS = ("basic", "intermediate", "advanced")
DETACH_KEYS = ",".join(["ctrl-^", "ctrl-\\"] * 3)
PROMPT = b"\x1b]133;A\x07"
READY = b"\x1b[?2004h"
PROMPT_WAIT = 60
MIN_RAM = 3.5
SCREEN_RESET = "\x1b[?1049l\x1b[?1l\x1b>\x1b[?25h\x1b[?2004l\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1006l\x1b[m"
MAX_READ = 5 * 1024 * 1024
BLANK_ENTRY = {"passed": None, "fails": 0, "reveals": 0, "skips": 0, "seconds": [], "interval": None, "due": None}
READ_ERRORS = {
    3: "Không có {path}.",
    4: "{path} là thư mục, cần một tệp.",
    5: "{path} không phải tệp thường.",
}


REMOVE_TOOLS = """
gone=()
for tool; do
  path=$(type -P "$tool") || { echo "without: không có lệnh $tool" >&2; exit 1; }
  gone+=("$path" "$(readlink -f "$path")")
done
rm -f "${gone[@]}"
"""
BROKEN_SET = "Lỗi của bộ bài, không phải lỗi của bạn: {!r}"


class LabError(Exception):
    pass


class SaveError(LabError):
    """Không đọc hay ghi được kết quả luyện tập."""


class RoomLost(LabError):
    """Phòng tập không trả lời: máy ảo đang khởi động lại hoặc đã tắt."""


class Miss(LabError):
    """Nhiệm vụ chưa đạt; nội dung là câu báo cho người học."""


@dataclass
class Shell:
    """Trạng thái Bash của người học lúc gõ một lệnh phòng tập."""

    cwd: str = ""
    env: dict[str, str] = field(default_factory=dict)
    vars: dict[str, str] = field(default_factory=dict)
    aliases: dict[str, str] = field(default_factory=dict)
    functions: set[str] = field(default_factory=set)
    history: str = ""
    jobs: dict[int, str] = field(default_factory=dict)


def _docker_problem(stderr: bytes) -> str:
    text = stderr.decode(errors="replace").strip()
    lower = text.lower()
    if "docker api" not in lower and "docker daemon" not in lower:
        return text
    if "permission denied" in lower:
        return "Tài khoản của bạn chưa được dùng Docker. Thêm nó vào nhóm docker rồi đăng xuất và đăng nhập lại, xem setup/SETUP.md."
    if "connect to the docker" in lower:
        return "Docker chưa chạy. Mở Docker Desktop, hoặc trên Linux: sudo systemctl start docker"
    return text


def _docker(*args: str, stdin: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess:
    try:
        done = subprocess.run(["docker", *args], input=stdin if stdin is not None else b"", capture_output=True)
    except FileNotFoundError:
        raise LabError("Chưa có Docker. Cách cài: https://docs.docker.com/engine/install/") from None
    if check and done.returncode:
        raise LabError(_docker_problem(done.stderr) or f"docker {args[0]} thoát với mã {done.returncode}")
    return done


def image_tag() -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in IMAGE_DIR.iterdir() if p.is_file()):
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return f"linuxkit:{digest.hexdigest()[:12]}"


def ensure_image() -> None:
    tag = image_tag()
    _docker("info")
    if not _docker("image", "inspect", tag, check=False).returncode:
        return
    print("Dựng image phòng tập lần đầu, mất vài phút và cần mạng...", flush=True)
    if subprocess.run(["docker", "build", "-t", tag, str(IMAGE_DIR)]).returncode:
        raise LabError("Dựng image thất bại, xem lỗi của docker build ở trên.")


def _parse_request(line: bytes) -> tuple[str, Shell, str]:
    parts = base64.b64decode(line).decode(errors="replace").split("\0")
    command, shell, reply = "", Shell(), ""
    for kind, name, value in itertools.batched(parts[:-1], 3):
        if kind == "command":
            command = name
        elif kind == "cwd":
            shell.cwd = name
        elif kind == "var":
            shell.vars[name] = value
        elif kind == "env":
            shell.env[name] = value
        elif kind == "alias":
            shell.aliases[name] = value
        elif kind == "function":
            shell.functions.add(name)
        elif kind == "history":
            shell.history = name
        elif kind == "jobs":
            found = re.findall(r"^\[\d+\][-+ ]\s+(\d+) (\w+)", name, re.M)
            shell.jobs = {int(pid): state for pid, state in found}
        elif kind == "end":
            reply = name
    if not re.fullmatch(r"\d+-\d+", reply):
        raise ValueError("yêu cầu bị cắt ngang")
    return command, shell, reply


class Room:
    """Một container dùng một lần. Tiến trình chính của nó chờ stdin nên chết theo tiến trình mở phòng."""

    _numbers = itertools.count(1)

    def __init__(self, sudo: bool = False):
        self.name = f"linuxkit-{os.getpid()}-{next(self._numbers)}"
        argv = ["docker", "run", "-i", "--rm", "--init", "--pull", "never", "--name", self.name, "--label", f"{LABEL}={os.getpid()}"]
        argv += ["--hostname", "lab", "--add-host", "lab:127.0.1.1", "--network", "none"]
        argv += ["--memory", "512m", "--pids-limit", "256"]
        argv += ["--tmpfs", f"{HOME}:rw,exec,nosuid,nodev,size=64m,uid=1000,gid=1000,mode=755"]
        argv += [image_tag(), "/opt/lab/agent", "sudo" if sudo else "user"]
        self.process = subprocess.Popen(
            argv, bufsize=0, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True
        )
        self._pending = b""
        if self.process.stdout.readline() != b"ready\n":
            _, error = self.process.communicate()
            raise LabError(f"Không mở được phòng tập: {error.decode(errors='replace').strip()}")

    def __enter__(self) -> "Room":
        return self

    def __exit__(self, *_) -> None:
        self.close()

    def close(self) -> None:
        _docker("rm", "-f", self.name, check=False)
        self.process.communicate()

    def _exec(self, script: str, *args: str, user: str = "root", stdin: bytes | None = None, check: bool = True):
        return _docker("exec", "-i", "-u", user, "-w", HOME, self.name, "bash", "-c", script, "bash", *args, stdin=stdin, check=check)

    def run(self, script: str, *args: str, user: str = "root", check: bool = True) -> str:
        return self._exec(script, *args, user=user, check=check).stdout.decode(errors="replace")

    def put(self, files: dict[str, str | bytes], owner: str = "hoc", mode: int = 0o644) -> None:
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as tar:
            for path, content in files.items():
                full = posixpath.normpath(posixpath.join(HOME, path))
                parents = []
                parent = posixpath.dirname(full)
                while parent.startswith(HOME + "/"):
                    parents.append(parent)
                    parent = posixpath.dirname(parent)
                data = content.encode() if isinstance(content, str) else content
                for name in [*reversed(parents), full]:
                    info = tarfile.TarInfo(name.lstrip("/"))
                    info.uname = info.gname = owner
                    info.mtime = int(time.time())
                    if name == full:
                        info.size, info.mode = len(data), mode
                        tar.addfile(info, io.BytesIO(data))
                    else:
                        info.type, info.mode = tarfile.DIRTYPE, 0o755
                        tar.addfile(info)
        self._exec("tar -xp --no-overwrite-dir --keep-directory-symlink -C /", stdin=buffer.getvalue())

    def read(self, path: str) -> str:
        script = f'[ -e "$1" ] || exit 3; [ -d "$1" ] && exit 4; [ -f "$1" ] || exit 5; head -c {MAX_READ + 1} -- "$1"'
        done = self._exec(script, posixpath.join(HOME, path), check=False)
        if done.returncode in READ_ERRORS:
            raise Miss(READ_ERRORS[done.returncode].format(path=path))
        if done.returncode:
            raise LabError(done.stderr.decode(errors="replace").strip())
        if len(done.stdout) > MAX_READ:
            raise Miss(f"{path} quá lớn, bài này chỉ cần một tệp nhỏ.")
        try:
            text = done.stdout.decode()
        except UnicodeDecodeError:
            text = "\0"
        if "\0" in text:
            raise Miss(f"{path} không phải tệp văn bản UTF-8.")
        return text

    def exists(self, path: str) -> bool:
        script = 'if [ -e "$1" ] || [ -L "$1" ]; then echo co; fi'
        return self.run(script, posixpath.join(HOME, path)) == "co\n"

    def shell_argv(self, clean: bool = False) -> list[str]:
        """`clean`: shell không đọc ~/.bashrc và ~/.profile, cho nhiệm vụ mà các tệp đó đang hỏng."""
        argv = ["docker", "exec", "-it", "--detach-keys", DETACH_KEYS, "-u", "hoc", "-w", HOME, "-e", "TERM=xterm-256color", self.name]
        return [*argv, "bash", *(["--rcfile", "/opt/lab/clean.bashrc"] if clean else ["-l"])]

    def request(self, stopped: Callable[[], bool] = lambda: False) -> tuple[str, Shell] | None:
        """Chờ một lệnh phòng tập. None khi `stopped()` đúng hoặc phòng đã đóng. Bỏ qua lệnh đã bị Ctrl-C."""
        while b"\n" not in self._pending:
            if stopped():
                return None
            if select.select([self.process.stdout], [], [], 0.1)[0]:
                chunk = os.read(self.process.stdout.fileno(), 65536)
                if not chunk:
                    return None
                self._pending += chunk
        line, _, self._pending = self._pending.partition(b"\n")
        return self._parse(line) or self.request(stopped)

    def _parse(self, line: bytes) -> tuple[str, Shell] | None:
        try:
            command, shell, self._reply = _parse_request(line)
        except ValueError:
            return None
        return (command, shell) if self.exists(f"/run/lab/replies/{self._reply}") else None

    def settled(self) -> None:
        """Gọi khi cảnh đã dựng xong."""

    def notice(self) -> str:
        """Lý do chưa chấm được, nếu phòng không còn như lúc dựng cảnh."""
        return ""

    def ended(self) -> str:
        """Lý do phòng tự đóng, nếu có điều cần nói với người học."""
        return ""

    def reply(self, text: str) -> None:
        self._exec('timeout 3 bash -c \'[ -p "$1" ] && cat > "$1"\' bash "$1"', f"/run/lab/replies/{self._reply}", stdin=(text + "\n").encode(), check=False)


def leftovers() -> list[str]:
    out = _docker("ps", "-a", "--filter", f"label={LABEL}", "--format", '{{.Names}} {{.Label "' + LABEL + '"}}').stdout.decode()
    rows = [line.split() for line in out.splitlines()]
    import linuxvm

    return sorted(name for name, pid in rows if not Path(f"/proc/{pid}").exists()) + linuxvm.leftovers()


def clean() -> list[str]:
    import linuxvm

    names = leftovers()
    linuxvm.clean()
    for name in names:
        _docker("rm", "-f", name, check=False)
    return names


@dataclass
class Mission:
    id: str
    task: str
    hints: list[str]
    solution: list[str | dict]
    note: str
    setup: Callable[[Room, random.Random], dict]
    check: Callable[[Room, dict, Shell], None]
    sudo: bool = False
    clean_shell: bool = False
    without: list[str] = field(default_factory=list)
    vm: bool = False
    disks: list[float] = field(default_factory=list)
    cold: bool = False
    also: list[list[str | dict]] = field(default_factory=list)
    wrong: list[list[str | dict]] = field(default_factory=list)


@dataclass
class MissionSet:
    key: str
    title: str
    missions: list[Mission]


def _track() -> Path:
    return Path(os.environ.get("LINUXKIT_TRACK") or ROOT / "tracks" / "linux")


def set_dirs() -> dict[str, tuple[Path, Path]]:
    """Mọi bộ bài: khoá -> (thư mục bộ bài, thư mục lời giải)."""
    found = {}
    paths = _track().glob("modules/*/exercises/*/*/missions.yaml")
    for path in sorted(paths, key=lambda p: (p.parents[3].name, LEVELS.index(p.parents[1].name), p.parent.name)):
        folder = path.parent
        module, level = folder.parents[2], folder.parent.name
        found[f"{module.name[:2]}/{level}/{folder.name[:2]}"] = (folder, module / "solutions" / level / folder.name)
    for path in sorted(_track().glob("capstone/missions/*/missions.yaml")):
        found[path.parent.name] = (path.parent, _track() / "capstone" / "solutions" / path.parent.name)
    return found


def load_set(key: str) -> MissionSet:
    sets = set_dirs()
    if key not in sets:
        near = difflib.get_close_matches(key, sets, n=3, cutoff=0.5) or list(sets)
        raise LabError(f"Không có bộ bài '{key}'. Có thể bạn cần: {', '.join(near)}")
    folder, answers = sets[key]
    data = yaml.safe_load((folder / "missions.yaml").read_text(encoding="utf-8"))
    solutions = yaml.safe_load((answers / "solution.yaml").read_text(encoding="utf-8"))
    spec = importlib.util.spec_from_file_location("linuxkit_scene_" + re.sub(r"\W", "_", key), folder / "scene.py")
    scene = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scene)
    missions = []
    for item in data["missions"]:
        name = item["id"].replace("-", "_")
        solution = solutions[item["id"]]
        missions.append(
            Mission(
                id=item["id"],
                task=item["task"].strip(),
                hints=item.get("hints", []),
                solution=solution["type"],
                note=solution["note"],
                setup=getattr(scene, f"setup_{name}"),
                check=getattr(scene, f"check_{name}"),
                sudo=data.get("sudo", False),
                clean_shell=item.get("clean_shell", False),
                without=data.get("without", []),
                vm=data.get("room") == "vm",
                disks=data.get("disks", []),
                cold=item.get("cold", False),
                also=solution.get("also", []),
                wrong=solution.get("wrong", []),
            )
        )
    return MissionSet(key, data["title"], missions)


def fill(text: str, facts: dict) -> str:
    return re.sub(r"<<(\w+)>>", lambda match: str(facts[match.group(1)]), text)


def open_room(mission: Mission) -> Room:
    if not mission.vm:
        return Room(sudo=mission.sudo)
    import linuxvm

    return linuxvm.VmRoom(disks=mission.disks, cold=mission.cold)


def ensure_rooms(missions: Iterable[Mission]) -> None:
    """Dựng sẵn image hoặc máy ảo gốc mà các nhiệm vụ này cần."""
    kinds = {mission.vm for mission in missions}
    if False in kinds:
        ensure_image()
    if True in kinds:
        import linuxvm

        linuxvm.ensure_golden()


def build_scene(room: Room, key: str, mission: Mission, seed: str) -> dict:
    facts = mission.setup(room, random.Random(f"{seed}:{key}:{mission.id}")) or {}
    room.run(REMOVE_TOOLS, *mission.without)
    return facts


def fresh_shell(room: Room, script: str, login: bool = False) -> str:
    """Chạy `script` trong một Bash tương tác mới của người học, tức là sau khi đã nạp .bashrc (hoặc .profile khi `login`)."""
    marker = "linuxkit-bat-dau"
    flags = "-lic" if login else "-ic"
    out = room.run(f'cd; timeout 10 bash {flags} "$1" < /dev/null', f"echo {marker}; {script}", user="hoc", check=False)
    return out.partition(marker + "\n")[2]


def expect_text(room: Room, path: str, expected: str) -> None:
    """So nội dung một tệp theo dòng; bỏ qua việc thiếu dấu xuống dòng ở cuối tệp."""
    text = room.read(path)
    if not text.strip() and expected.strip():
        raise Miss(f"{path} đang trống.")
    got, want = text.split("\n"), expected.split("\n")
    for lines in (got, want):
        if lines[-1] == "":
            lines.pop()
    if got == want:
        return
    if [line.removesuffix("\r") for line in got] == want:
        raise Miss(f"{path} dùng dấu xuống dòng CRLF của Windows, cần LF.")
    if len(got) != len(want):
        raise Miss(f"{path} có {len(got)} dòng, chưa đúng số dòng cần có.")
    if sorted(got) == sorted(want):
        raise Miss(f"{path} đủ dòng nhưng sai thứ tự.")
    number = next(i for i, (a, b) in enumerate(zip(got, want), 1) if a != b)
    raise Miss(f"Dòng {number} của {path} đang là {got[number - 1][:200]!r}, chưa đúng.")


def expect_kept(room: Room, path: str, before: str, editable: str = r"(?!)") -> None:
    """Mọi dòng cũ của tệp phải còn, đúng thứ tự; được thêm dòng ở bất kỳ đâu.

    Dòng khớp regex `editable` được sửa hay dời chỗ, nhưng không được bớt.
    """
    now, was = room.read(path).split("\n"), before.rstrip("\n").split("\n")
    lines, spare = iter(now), sum(1 for line in now if re.search(editable, line))
    for old in was:
        if re.search(editable, old):
            spare -= 1
            kept = spare >= 0
        else:
            kept = not old.strip() or old in lines
        if not kept:
            raise Miss(f"{path} không còn dòng có sẵn: {old.strip()!r}. Gõ redo để làm lại.")


def tree(room: Room, path: str) -> dict[str, str]:
    """Mọi thứ dưới `path`: đường dẫn tương đối -> "d", "-> đích" hoặc mã băm nội dung. Khoá "" là chính `path`."""
    script = """
    cd -- "$(dirname -- "$1")" || exit
    find "./$(basename -- "$1")" -printf '%y\\0%P\\0-> %l\\0'
    printf 'sums\\0'
    find "./$(basename -- "$1")" -type f -print0 | xargs -0r md5sum -z
    """
    listing, _, sums = room.run(script, posixpath.join(HOME, path), check=False).partition("sums\0")
    parts = listing.split("\0")[:-1]
    found = {name: link if kind == "l" else kind for kind, name, link in itertools.batched(parts, 3)}
    root = "./" + posixpath.basename(path.rstrip("/"))
    for row in sums.split("\0")[:-1]:
        digest, name = row.split("  ", 1)
        found[name.removeprefix(root).lstrip("/")] = digest
    return found


def _valid_entry(entry: dict) -> bool:
    counts = all(type(entry[name]) is int for name in ("fails", "reveals", "skips"))
    dates = all(entry[name] is None or isinstance(entry[name], str) for name in ("passed", "due"))
    return counts and dates and entry["interval"] in (None, 1, 3, 7, 21) and isinstance(entry["seconds"], list)


def next_interval(outcome: str, interval: int | None) -> int | None:
    """Số ngày tới lần ôn sau; None là thôi ôn."""
    if outcome == "clean":
        return {None: 1, 1: 3, 3: 7, 7: 21, 21: None}[interval]
    return interval or 1 if outcome == "hinted" else 1


class Results:
    """Kết quả luyện tập trong một tệp JSON; mỗi lần ghi đều khoá, đọc lại rồi thay tệp."""

    def __init__(self, home: Path | None = None):
        folder = home or Path(os.environ.get("LINUXKIT_HOME") or ROOT / ".linux-lab")
        self.path = folder / "results.json"

    def load(self) -> dict:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            missions = {ref: {**BLANK_ENTRY, "seconds": [], **entry} for ref, entry in data["missions"].items()}
            if all(map(_valid_entry, missions.values())):
                return {**data, "missions": missions}
        except FileNotFoundError:
            return {"missions": {}}
        except OSError as error:
            raise SaveError(f"Không đọc được {self.path}: {error.strerror}. Kiểm quyền và chủ sở hữu tệp.") from error
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
        aside = self.path.with_name(f"{self.path.name}.hong-{time.time_ns()}")
        try:
            self.path.rename(aside)
        except OSError as error:
            raise SaveError(f"{self.path} bị hỏng mà không cất sang tên khác được: {error.strerror}.") from error
        print(f"Tệp kết quả bị hỏng, đã cất sang {aside} và bắt đầu tệp mới.")
        return {"missions": {}}

    @contextlib.contextmanager
    def _locked(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path.with_suffix(".lock"), "w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                yield
        except OSError as error:
            raise SaveError(f"Không ghi được kết quả vào {self.path.parent}: {error.strerror}. Kiểm chủ sở hữu thư mục và ổ đĩa còn trống.") from error

    def check_writable(self) -> None:
        with self._locked(), tempfile.TemporaryFile(dir=self.path.parent) as probe:
            probe.write(bytes(2**20))

    def record(
        self, set_key: str, mission_id: str, outcome: str, seconds: float, missed: bool = False, today: date | None = None
    ) -> None:
        """`missed`: lượt này đã trượt ít nhất một lần trước khi đạt, nên vẫn hẹn ôn vào ngày mai."""
        today = today or date.today()
        with self._locked():
            data = self.load()
            entry = data["missions"].setdefault(f"{set_key}#{mission_id}", {**BLANK_ENTRY, "seconds": []})
            if outcome in ("clean", "hinted"):
                entry["passed"] = entry["passed"] or today.isoformat()
                entry["seconds"].append(round(seconds))
            else:
                entry[{"failed": "fails", "revealed": "reveals", "skipped": "skips"}[outcome]] += 1
            early = outcome in ("clean", "hinted") and entry["due"] and entry["due"] > today.isoformat()
            if outcome != "skipped" and not early:
                interval = next_interval("failed" if missed else outcome, entry["interval"])
                entry["interval"] = interval or entry["interval"]
                entry["due"] = interval and (today + timedelta(days=interval)).isoformat()
            temporary = self.path.with_suffix(".tmp")
            temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(temporary, self.path)

    def passed(self, set_key: str) -> set[str]:
        missions = self.load()["missions"]
        return {ref.partition("#")[2] for ref, entry in missions.items() if ref.startswith(f"{set_key}#") and entry["passed"]}


EXAM = "m06"


def review_queue(results: Results, today: date, limit: int = 10, vm: bool = False) -> list[tuple[str, Mission]]:
    """Nhiệm vụ tới hạn ôn: hay sai trước, rồi tới quá hạn lâu nhất. `vm`: lấy cả nhiệm vụ máy ảo, trừ bài thi cuối vì quá dài cho một lượt ôn."""
    due = [(ref, entry) for ref, entry in results.load()["missions"].items() if entry["due"] and entry["due"] <= today.isoformat()]
    due.sort(key=lambda item: (-item[1]["fails"] - item[1]["reveals"], item[1]["due"]))
    known = set_dirs()
    sets = {key: load_set(key) for key in {ref.partition("#")[0] for ref, _ in due} if key in known and key != EXAM}
    missions = {f"{key}#{mission.id}": (key, mission) for key, loaded in sets.items() for mission in loaded.missions if vm or not mission.vm}
    return [missions[ref] for ref, _ in due if ref in missions][:limit]


def check_set(test_file: str) -> None:
    """Dùng trong tests/test_missions.py: đọc kết quả luyện tập, hoặc tự gõ lời giải mẫu khi SOLUTION=1."""
    import pytest

    folder = Path(test_file).resolve().parents[1]
    key = next(key for key, (exercise, _) in set_dirs().items() if exercise.resolve() == folder)
    import linuxvm

    needs_vm = any(mission.vm for mission in load_set(key).missions) and not linuxvm.available()
    if os.environ.get("SOLUTION") == "1":
        if needs_vm:
            pytest.skip(linuxvm.NEED_KVM)
        if errors := verify_set(key):
            pytest.fail("\n".join(errors), pytrace=False)
        return
    passed = Results().passed(key)
    missing = [mission.id for mission in load_set(key).missions if mission.id not in passed]
    if missing and needs_vm:
        pytest.skip(linuxvm.NEED_KVM)
    if missing:
        pytest.fail(
            f"Còn {len(missing)} nhiệm vụ chưa đạt: {', '.join(missing)}.\n"
            f"Mở terminal ở thư mục repo và làm tiếp: uv run python -m linuxkit play {key}",
            pytrace=False,
        )


def at_prompt(screen: bytes) -> bool:
    """Dấu nhắc đã hiện và Bash đã sẵn sàng nhận phím; giữa hai dấu có thể có thông báo của job."""
    return READY in screen.partition(PROMPT)[2]


def _duration(seconds: float) -> str:
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} phút {rest} giây" if minutes else f"{rest} giây"


def _solution_text(mission: Mission, facts: dict) -> str:
    lines = [item if isinstance(item, str) else item["show"] for item in mission.solution if isinstance(item, str) or "show" in item]
    return "Lời giải:\n" + "\n".join(f"  {fill(line, facts)}" for line in lines) + f"\n{fill(mission.note, facts)}"


class _Attempt:
    """Một nhiệm vụ đang chơi. Mỗi lần `redo` là một phòng mới, nhưng số gợi ý đã mở thì giữ nguyên."""

    def __init__(self, key: str, mission: Mission, results: Results | None, label: str, seed: str, tty: int | None, watch, stopped):
        self.key, self.mission, self.results, self.label = key, mission, results, label
        self.seed, self.tty, self.watch, self.stopped = seed, tty, watch, stopped
        self.opened = 0
        self.missed = False

    def record(self, outcome: str) -> None:
        if self.results:
            self.results.record(self.key, self.mission.id, outcome, time.monotonic() - self.started, self.missed)

    def run(self) -> str:
        """Trả về next, redo hoặc quit."""
        for number in itertools.count():
            self.started = time.monotonic()
            with open_room(self.mission) as room:
                action = self.play_room(room, f"{self.seed}:{number}")
            if action != "redo":
                return action

    def play_room(self, room: Room, seed: str) -> str:
        try:
            self.facts = build_scene(room, self.key, self.mission, seed)
            self.task = f"{self.label}{fill(self.mission.task, self.facts)}"
            room.settled()
        except Exception as error:
            raise LabError(f"Lỗi của bộ bài {self.key}, nhiệm vụ {self.mission.id}: {error!r}") from error
        print(f"\n{self.task}", flush=True)
        self.watch("start", self.facts)
        shell = subprocess.Popen(room.shell_argv(self.mission.clean_shell), stdin=self.tty, stdout=self.tty, stderr=self.tty)
        try:
            lost = ""
            try:
                while request := room.request(lambda: shell.poll() is not None or self.stopped()):
                    command, state = request
                    action, text = self.handle(room, command, state)
                    if action:
                        room.close()
                        shell.wait()
                        print((SCREEN_RESET if sys.stdout.isatty() else "") + text, flush=True)
                        return action
                    room.reply(text)
            except RoomLost as error:
                lost = str(error)
            if why := room.ended() or lost:
                print(f"{SCREEN_RESET if sys.stdout.isatty() else ''}\n{why}", flush=True)
            return "quit"
        finally:
            shell.kill()
            shell.wait()

    def handle(self, room: Room, command: str, state: Shell) -> tuple[str, str]:
        if command == "task":
            return "", self.task
        if command == "hint":
            try:
                return "", self.hint()
            except SaveError:
                raise
            except Exception as error:
                return "", BROKEN_SET.format(error)
        if command == "check":
            return self.check(room, state)
        if command == "redo":
            return "redo", "Dựng lại nhiệm vụ với dữ liệu mới."
        if command == "skip":
            self.record("skipped")
            return "next", "Bỏ qua, sang nhiệm vụ sau."
        if command == "quit":
            return "quit", ""
        raise LabError(f"Lệnh phòng tập lạ: {command!r}")

    def check(self, room: Room, state: Shell) -> tuple[str, str]:
        try:
            if notice := room.notice():
                return "", notice
            self.mission.check(room, self.facts, state)
        except Miss as miss:
            self.record("failed")
            self.missed = True
            self.watch("miss", str(miss))
            return "", f"✘ {miss}"
        except RoomLost as error:
            self.watch("error", repr(error))
            return "", str(error)
        except Exception as error:
            self.watch("error", repr(error))
            return "", BROKEN_SET.format(error)
        self.watch("pass", "")
        took = _duration(time.monotonic() - self.started)
        if self.opened > len(self.mission.hints):
            return "next", f"✔ Đúng sau {took}. Vì đã xem lời giải nên nhiệm vụ này chưa tính là đạt."
        self.record("hinted" if self.opened else "clean")
        return "next", f"✔ Đạt sau {took}, {f'dùng {self.opened} gợi ý' if self.opened else 'không dùng gợi ý'}."

    def hint(self) -> str:
        hints = self.mission.hints
        if not hints:
            return "Nhiệm vụ này không có gợi ý."
        self.opened += 1
        if self.opened > len(hints):
            if self.opened == len(hints) + 1:
                self.record("revealed")
            return _solution_text(self.mission, self.facts)
        text = f"Gợi ý {self.opened}: {fill(hints[self.opened - 1], self.facts)}"
        if self.opened == len(hints):
            text += "\nGõ hint lần nữa để xem lời giải; khi đó nhiệm vụ chưa tính là đạt."
        return text


def play(
    missions: list[tuple[str, Mission]],
    results: Results | None,
    todo: list[int] | None = None,
    seed: str | None = None,
    tty: int | None = None,
    watch: Callable[[str, object], None] = lambda event, data: None,
    stopped: Callable[[], bool] = lambda: False,
) -> bool:
    """Chơi lần lượt các nhiệm vụ có chỉ số trong `todo` (mặc định là tất cả). Trả về False nếu người học thoát giữa chừng."""
    for index in range(len(missions)) if todo is None else todo:
        key, mission = missions[index]
        label = f"[{index + 1}/{len(missions)}] "
        if _Attempt(key, mission, results, label, seed or secrets.token_hex(8), tty, watch, stopped).run() == "quit":
            return False
    return True


class _Typist:
    """Gõ một cách giải vào phòng tập qua terminal giả, như một người học."""

    def __init__(self, key: str, mission: Mission, lines: list[str | dict], expected: str):
        self.key, self.mission, self.lines, self.expected = key, mission, lines, expected
        self.events: queue.Queue = queue.Queue()
        self.screen = b""
        self.seen = 0
        self.error = ""

    def wait_prompt(self) -> None:
        start, end = len(self.screen), time.monotonic() + PROMPT_WAIT
        while not at_prompt(self.screen[start:]):
            if not select.select([self.master], [], [], max(0, end - time.monotonic()))[0]:
                raise LabError("chờ dấu nhắc quá lâu")
            self.screen += os.read(self.master, 65536)

    def wait_text(self, text: str) -> None:
        """Chờ chữ này hiện ra sau lần chờ trước, dùng khi máy ảo đang khởi động."""
        end = time.monotonic() + 2 * PROMPT_WAIT
        while (at := self.screen.find(text.encode(), self.seen)) < 0:
            if not select.select([self.master], [], [], max(0, end - time.monotonic()))[0]:
                raise LabError(f"chờ mãi không thấy {text!r}: {self.screen[-400:].decode(errors='replace')}")
            self.screen += os.read(self.master, 65536)
        self.seen = at + len(text.encode())
        self.drain(0.3)

    def wait_event(self) -> tuple[str, object]:
        try:
            return self.events.get(timeout=60)
        except queue.Empty:
            raise LabError("không nhận được kết quả chấm") from None

    def drain(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while select.select([self.master], [], [], max(0, end - time.monotonic()))[0]:
            self.screen += os.read(self.master, 65536)

    def settle(self) -> None:
        """Sau phím thô không chắc có dấu nhắc (đang ở trong less, Vim), nên chờ tới khi màn hình ngừng đổi."""
        size = -1
        while size != len(self.screen):
            size = len(self.screen)
            self.drain(0.4)

    def steps(self) -> None:
        event, facts = self.wait_event()
        if event != "start":
            raise LabError(str(facts))
        for text in (*self.mission.hints, _solution_text(self.mission, facts)):
            fill(text, facts)
        if not self.mission.cold:
            self.wait_prompt()
            os.write(self.master, b"check\n")
            event, detail = self.wait_event()
            if event != "miss":
                raise LabError("đạt khi chưa làm gì" if event == "pass" else f"bộ chấm lỗi: {detail}")
            self.wait_prompt()
        for item in self.lines:
            if isinstance(item, dict) and "wait" in item:
                self.wait_text(fill(item["wait"], facts))
                continue
            keys = fill(item, facts) + "\n" if isinstance(item, str) else fill(item["raw"], facts)
            if not keys:
                raise LabError("lời giải có dòng trống")
            os.write(self.master, keys.encode())
            if isinstance(item, str):
                self.wait_prompt()
            else:
                self.settle()
        while not self.events.empty():
            self.events.get()
        os.write(self.master, b"check\n")
        event, detail = self.wait_event()
        if event != self.expected:
            screen = self.screen.replace(PROMPT, b"").decode(errors="replace")[-600:]
            raise LabError(f"{'không đạt' if self.expected == 'pass' else 'đáng ra phải trượt'}: {detail}\n{screen}")

    def drive(self) -> None:
        try:
            self.steps()
        except LabError as error:
            self.error = str(error)
        except Exception as error:
            self.error = repr(error)
        finally:
            self.typed.set()
            while not self.done.is_set():
                self.drain(0.05)

    def watch(self, event: str, detail: object) -> None:
        self.events.put((event, detail))

    def run(self, seed: str) -> str:
        self.master, slave = pty.openpty()
        self.typed, self.done = threading.Event(), threading.Event()
        driver = threading.Thread(target=self.drive)
        driver.start()
        try:
            with tempfile.TemporaryDirectory() as home, contextlib.redirect_stdout(io.StringIO()):
                play([(self.key, self.mission)], Results(Path(home)), None, seed, slave, self.watch, self.typed.is_set)
        except LabError as error:
            self.watch("error", str(error))
        finally:
            self.done.set()
            driver.join()
            os.close(slave)
            os.close(self.master)
        return self.error


def verify_set(key: str, seeds: Iterable[int] = (1, 2, 3)) -> list[str]:
    """Chơi thật từng nhiệm vụ: chưa làm gì phải trượt, lời giải mẫu phải đạt với mọi seed.

    Với seed đầu tiên còn thử các cách khác (`also`, phải đạt) và cách sai hay gặp (`wrong`, phải trượt).
    """
    missions = load_set(key).missions
    ensure_rooms(missions)
    seeds = list(seeds)
    errors = []
    for mission in missions:
        runs = [(f"seed {seed}", mission.solution, "pass", seed) for seed in seeds]
        runs += [(f"also {n}", lines, "pass", seeds[0]) for n, lines in enumerate(mission.also, 1)]
        runs += [(f"wrong {n}", lines, "miss", seeds[0]) for n, lines in enumerate(mission.wrong, 1)]
        for name, lines, expected, seed in runs:
            if error := _Typist(key, mission, lines, expected).run(str(seed)):
                errors.append(f"{key}#{mission.id} {name}: {error}")
    return errors


def _playground(room: Room, rng: random.Random) -> dict:
    folder = ROOT / "tracks" / "linux" / "playground"
    room.put({str(path.relative_to(folder)): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()})
    return {}


def _no_grading(room: Room, facts: dict, shell: Shell) -> None:
    raise Miss("Phòng tự do không chấm. Muốn làm bài: linuxkit play 01/basic/01")


FREE_ROOM = Mission(
    id="",
    task="Phòng tự do: gõ thử thoải mái, máy của bạn không bị ảnh hưởng. Gõ quit để thoát.",
    hints=[],
    solution=[],
    note="",
    setup=_playground,
    check=_no_grading,
    sudo=True,
)


def _need_terminal() -> None:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise LabError("Hãy chạy lệnh này trong một cửa sổ terminal.")


def _review_command(vm: bool) -> None:
    results = Results()
    missions = review_queue(results, date.today(), vm=vm)
    if not missions:
        if not vm and (waiting := len(review_queue(results, date.today(), limit=10**6, vm=True))):
            print(f"Chỉ còn {waiting} nhiệm vụ máy ảo tới hạn. Ôn chúng: uv run python -m linuxkit review --vm")
            return
        entries = results.load()["missions"]
        dates = [entry["due"] for ref, entry in entries.items() if entry["due"] and not ref.startswith(f"{EXAM}#")]
        later = f"Lần tới: {min(dates)}." if dates else "Bạn đã ôn xong mọi thứ đã làm." if entries else "Làm vài bộ bài trước đã."
        print(f"Hôm nay không có nhiệm vụ nào tới hạn ôn. {later}")
        return
    _need_terminal()
    results.check_writable()
    ensure_rooms(mission for _, mission in missions)
    print(f"Lượt ôn {len(missions)} nhiệm vụ. Lệnh trong phòng tập: {', '.join(LAB_COMMANDS)}")
    finished = _keep_terminal(lambda: play(missions, results))
    rest = len(review_queue(results, date.today(), limit=10**6, vm=vm))
    print(f"{'Xong lượt ôn' if finished else 'Đã lưu'}, còn {rest} nhiệm vụ tới hạn hôm nay.")


def _stats() -> None:
    entries = Results().load()["missions"]
    if not entries:
        print(f"Chưa có kết quả nào. Bắt đầu: uv run python -m linuxkit play {next(iter(set_dirs()))}")
        return
    print("Bộ bài đã làm")
    for key in set_dirs():
        if any(ref.startswith(f"{key}#") for ref in entries):
            loaded = load_set(key)
            done = sum(1 for m in loaded.missions if entries.get(f"{key}#{m.id}", {}).get("passed"))
            print(f"  {'✔' if done == len(loaded.missions) else ' '} {key}  {done}/{len(loaded.missions)}  {loaded.title}")
    trouble = sorted(((e["fails"] + e["reveals"], ref) for ref, e in entries.items() if e["fails"] + e["reveals"]), reverse=True)
    if trouble:
        print("Hay vướng nhất (số lần check trượt và xem lời giải)")
        for count, ref in trouble[:5]:
            print(f"  {ref}  {count} lần")
    again = [(ref, e["seconds"]) for ref, e in entries.items() if len(e["seconds"]) > 1]
    if again:
        print("Thời gian lần đầu và lần gần nhất")
        for ref, seconds in again:
            print(f"  {ref}  {_duration(seconds[0])} -> {_duration(seconds[-1])}")


def _play_command(key: str | None, vm: bool) -> None:
    _need_terminal()
    if key is None:
        free = replace(FREE_ROOM, vm=vm, disks=[1, 1] if vm else [])
        ensure_rooms([free])
        _keep_terminal(lambda: play([("", free)], None))
        return
    chosen = load_set(key)
    ensure_rooms(chosen.missions)
    results = Results()
    results.check_writable()
    passed = results.passed(key)
    todo = [i for i, mission in enumerate(chosen.missions) if mission.id not in passed] or None
    print(f"{chosen.title} ({len(chosen.missions)} nhiệm vụ). Lệnh trong phòng tập: {', '.join(LAB_COMMANDS)}")
    finished = _keep_terminal(lambda: play([(key, mission) for mission in chosen.missions], results, todo))
    missing = [mission.id for mission in chosen.missions if mission.id not in results.passed(key)]
    command = f"uv run python -m linuxkit play {key}"
    if not finished and not missing:
        print("Đã lưu. Bộ bài này bạn đã đạt từ trước.")
    elif not finished:
        print(f"Đã lưu, đạt {len(chosen.missions) - len(missing)}/{len(chosen.missions)}. Làm tiếp: {command}")
    elif missing:
        print(f"Còn lại {len(missing)} nhiệm vụ chưa đạt: {', '.join(missing)}. Làm tiếp: {command}")
    elif key.startswith("m"):
        print("Đạt cả milestone. Mở app và đánh dấu hoàn thành milestone này.")
    else:
        print("Đạt cả bộ bài. Mở app và bấm Chạy test để ghi nhận.")


def _keep_terminal(action: Callable[[], bool]) -> bool:
    saved = termios.tcgetattr(sys.stdin)
    try:
        return action()
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, saved)


def _doctor() -> bool:
    ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    free = shutil.disk_usage(ROOT).free / 2**30
    enough = ram >= MIN_RAM
    try:
        _docker("info")
        problem = ""
    except LabError as error:
        problem = str(error)
    print(f"✘ Docker: {problem}" if problem else "✔ Docker")
    print(f"{'✔' if enough else '✘'} RAM {ram:.1f} GB, cần máy từ 4 GB")
    print(f"{'✔' if free >= 5 else '✘'} Ổ đĩa còn trống {free:.1f} GB, cần từ 5 GB")
    import linuxvm

    kvm = linuxvm.available()
    print("✔ Máy ảo (KVM và QEMU)" if kvm else f"- Máy ảo: chỉ cần cho module 11-13, 15, 16 và m03, m04, m06. {linuxvm.NEED_KVM}")
    return not problem and enough and free >= 5


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="linuxkit", description="Phòng tập terminal của track Linux")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="kiểm máy có đủ điều kiện không")
    prepare = commands.add_parser("prepare", help="dựng image phòng tập, cần mạng một lần")
    prepare.add_argument("--vm", action="store_true", help="dựng thêm máy ảo gốc, cần cho module 11-13, 15, 16 và m03, m04, m06")
    play_parser = commands.add_parser("play", help="mở phòng tập")
    play_parser.add_argument("set", nargs="?", help="vd. 01/basic/01 hoặc m01; bỏ trống để vào phòng tự do")
    play_parser.add_argument("--vm", action="store_true", help="phòng tự do là máy ảo, cho lý thuyết module 11-13, 15, 16")
    review = commands.add_parser("review", help="ôn tối đa 10 nhiệm vụ tới hạn")
    review.add_argument("--vm", action="store_true", help="ôn cả nhiệm vụ máy ảo")
    commands.add_parser("stats", help="xem tiến bộ của mình")
    commands.add_parser("leftovers", help="liệt kê phòng tập còn sót")
    commands.add_parser("clean", help="dọn phòng tập còn sót")
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            return 0 if _doctor() else 1
        if args.command == "prepare":
            ensure_rooms([FREE_ROOM, *([replace(FREE_ROOM, vm=True)] if args.vm else [])])
            print("Phòng tập đã sẵn sàng.")
        elif args.command == "play":
            _play_command(args.set, args.vm)
        elif args.command == "review":
            _review_command(args.vm)
        elif args.command == "stats":
            _stats()
        elif args.command == "leftovers":
            print("\n".join(leftovers()), end="\n" if leftovers() else "")
        else:
            print(f"Đã dọn {len(clean())} phòng tập.")
    except LabError as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    import linuxkit

    sys.exit(linuxkit.main())
