"""Phòng tập terminal của track Linux: mỗi nhiệm vụ chạy trong một container riêng, chấm bằng trạng thái để lại."""

import base64
import hashlib
import io
import itertools
import os
import posixpath
import subprocess
import tarfile
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGE_DIR = ROOT / "setup" / "linux"
HOME = "/home/hoc"
LABEL = "linuxkit.pid"
LAB_COMMANDS = ("task", "check", "hint", "redo", "skip", "quit")
MAX_READ = 5 * 1024 * 1024
READ_ERRORS = {
    3: "Không có {path}.",
    4: "{path} là thư mục, cần một tệp.",
    5: "{path} không phải tệp thường.",
}


class LabError(Exception):
    pass


@dataclass
class Shell:
    """Trạng thái Bash của người học lúc gõ một lệnh phòng tập."""

    cwd: str = ""
    env: dict[str, str] = field(default_factory=dict)
    vars: dict[str, str] = field(default_factory=dict)
    aliases: dict[str, str] = field(default_factory=dict)
    functions: set[str] = field(default_factory=set)


def _docker(*args: str, stdin: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess:
    try:
        done = subprocess.run(["docker", *args], input=stdin if stdin is not None else b"", capture_output=True)
    except FileNotFoundError:
        raise LabError("Chưa có Docker. Cách cài: https://docs.docker.com/engine/install/") from None
    if check and done.returncode:
        raise LabError(done.stderr.decode(errors="replace").strip() or f"docker {args[0]} thoát với mã {done.returncode}")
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
    for old in _docker("images", "linuxkit", "--format", "{{.Repository}}:{{.Tag}}").stdout.decode().split():
        if old != tag:
            _docker("rmi", old, check=False)


def _parse_request(line: bytes) -> tuple[str, Shell]:
    parts = base64.b64decode(line).decode(errors="surrogateescape").split("\0")
    command, shell = "", Shell()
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
    return command, shell


class Room:
    """Một container dùng một lần. Tiến trình chính của nó chờ stdin nên chết theo tiến trình mở phòng."""

    _numbers = itertools.count(1)

    def __init__(self, sudo: bool = False):
        self.name = f"linuxkit-{os.getpid()}-{next(self._numbers)}"
        argv = ["docker", "run", "-i", "--rm", "--init", "--name", self.name, "--label", f"{LABEL}={os.getpid()}"]
        argv += ["--hostname", "lab", "--add-host", "lab:127.0.1.1", "--network", "none"]
        argv += ["--memory", "512m", "--pids-limit", "256"]
        argv += ["--tmpfs", f"{HOME}:rw,exec,nosuid,nodev,size=64m,uid=1000,gid=1000,mode=755"]
        argv += [image_tag(), "/opt/lab/agent", "sudo" if sudo else "user"]
        self.process = subprocess.Popen(
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True
        )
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
        self._exec("tar -xp --no-overwrite-dir -C /", stdin=buffer.getvalue())

    def read(self, path: str) -> str:
        script = f'[ -e "$1" ] || exit 3; [ -d "$1" ] && exit 4; [ -f "$1" ] || exit 5; head -c {MAX_READ} -- "$1"'
        done = self._exec(script, posixpath.join(HOME, path), check=False)
        if done.returncode in READ_ERRORS:
            raise LabError(READ_ERRORS[done.returncode].format(path=path))
        if done.returncode:
            raise LabError(done.stderr.decode(errors="replace").strip())
        try:
            text = done.stdout.decode()
        except UnicodeDecodeError:
            text = "\0"
        if "\0" in text:
            raise LabError(f"{path} không phải tệp văn bản UTF-8.")
        return text

    def exists(self, path: str) -> bool:
        return self._exec('[ -e "$1" ] || [ -L "$1" ]', posixpath.join(HOME, path), check=False).returncode == 0

    def shell_argv(self) -> list[str]:
        return ["docker", "exec", "-it", "-u", "hoc", "-w", HOME, "-e", "TERM=xterm-256color", self.name, "bash", "-l"]

    def request(self) -> tuple[str, Shell]:
        line = self.process.stdout.readline()
        if not line:
            raise LabError("Phòng tập đã đóng.")
        return _parse_request(line)

    def reply(self, text: str) -> None:
        self._exec("timeout 3 bash -c 'cat > /run/lab/reply'", stdin=(text + "\n").encode(), check=False)


def leftovers() -> list[str]:
    out = _docker("ps", "-a", "--filter", f"label={LABEL}", "--format", '{{.Names}} {{.Label "' + LABEL + '"}}').stdout.decode()
    rows = [line.split() for line in out.splitlines()]
    return sorted(name for name, pid in rows if not Path(f"/proc/{pid}").exists())


def clean() -> list[str]:
    names = leftovers()
    for name in names:
        _docker("rm", "-f", name, check=False)
    return names
