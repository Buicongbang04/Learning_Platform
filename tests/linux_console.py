"""Terminal giả cho test, và bộ kiểm khối ```console trong lý thuyết track Linux.

Cả tài liệu chạy trong một phòng tự do, đầu mỗi phần `## ` gõ `cd` về thư mục nhà. Dòng `$ lệnh` được gõ thật, các dòng sau là kết quả mong đợi.
Dấu … khớp một đoạn bất kỳ; một dòng chỉ có … khớp nhiều dòng. Điền kết quả thật vào tài liệu:

    uv run python -m tests.linux_console tracks/linux/modules/<id>/README.md
"""

import fcntl
import os
import pty
import re
import select
import signal
import struct
import sys
import termios
import time
from dataclasses import replace
from pathlib import Path

import linuxkit

ROOT = Path(__file__).resolve().parents[1]
PROMPT = linuxkit.PROMPT
ESCAPES = re.compile(r"\x1b\][^\x07]*\x07|\x1b\[[?0-9;]*[a-zA-Z]|\x1b[()][A-Z0-9]|\x1b[=>]")
LS_TIME = re.compile(r"\b[A-Z][a-z]{2} [ \d]\d \d\d:\d\d\b")
ASYNC = re.compile(r"&\s*$|\bp?kill\b")
BLOCK = re.compile(r"^```console\n(.*?)^```$", re.M | re.S)


class Terminal:
    """Terminal giả nối vào một lệnh, đọc tới khi gặp dấu nhắc hoặc chuỗi cần tìm."""

    def __init__(self, argv, env=None):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(ROOT)
            os.execvpe(argv[0], argv, {**os.environ, **(env or {})})

    def until(self, marker=None, timeout=30.0) -> str:
        data, end = b"", time.monotonic() + timeout
        while not (linuxkit.at_prompt(data) if marker is None else marker in data):
            if not select.select([self.fd], [], [], max(0, end - time.monotonic()))[0]:
                raise AssertionError(f"không thấy {marker or 'dấu nhắc'!r} sau {timeout}s: {data.decode(errors='replace')}")
            try:
                chunk = os.read(self.fd, 4096)
            except OSError:
                chunk = b""
            if not chunk:
                raise AssertionError(f"terminal đóng trước khi thấy {marker or 'dấu nhắc'!r}: {data.decode(errors='replace')}")
            data += chunk
        return data.decode(errors="replace")

    def type(self, line: str) -> None:
        os.write(self.fd, line.encode() + b"\n")

    def close(self) -> None:
        if self.pid:
            os.kill(self.pid, signal.SIGKILL)
            os.waitpid(self.pid, 0)
        os.close(self.fd)


def split_steps(block: str) -> list[tuple[str, str]]:
    """[(lệnh, kết quả)]; dòng bắt đầu bằng "> " nối tiếp lệnh phía trên."""
    steps: list[list[str]] = []
    for line in block.splitlines():
        if line.startswith("$ "):
            steps.append([line[2:], ""])
        elif line.startswith("> ") and steps and not steps[-1][1]:
            steps[-1][0] += "\n" + line[2:]
        else:
            steps[-1][1] += line + "\n"
    return [(command, output) for command, output in steps]


def run_steps(commands: list[str], vm: bool = False) -> list[str]:
    """Gõ lần lượt các lệnh trong một phòng tự do, trả về kết quả hiện trên màn hình."""
    outputs = []
    with linuxkit.open_room(replace(linuxkit.FREE_ROOM, vm=vm, disks=[1, 1])) as room:
        linuxkit.build_scene(room, "", linuxkit.FREE_ROOM, "")
        term = Terminal(room.shell_argv())
        fcntl.ioctl(term.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 100, 0, 0))
        try:
            while vm and not room.follow_console():
                time.sleep(0.05)
            term.until()
            for command in commands:
                term.type(command)
                screen = term.until(timeout=90)
                shown = screen.rpartition(PROMPT.decode())[0].rpartition("\x1b[?2004l\r")[2].replace("\r\n", "\n").replace("\r", "")
                outputs.append(ESCAPES.sub("", shown))
                if ASYNC.search(command):
                    time.sleep(0.3)
        finally:
            term.close()
    return outputs


def matches(expected: str, actual: str) -> bool:
    expected, actual = LS_TIME.sub("<giờ>", expected), LS_TIME.sub("<giờ>", actual)
    pattern = "".join(
        r"(?:.*\n)*?" if line == "…" else r"[^\n]*".join(re.escape(part.rstrip()) for part in line.split("…")) + r"[ ]*\n"
        for line in expected.splitlines()
    )
    return re.fullmatch(pattern, actual) is not None


def uses_vm(path: Path) -> bool:
    """Lý thuyết của module có bộ bài máy ảo thì cũng chạy trong máy ảo."""
    return any("\nroom: vm\n" in p.read_text(encoding="utf-8") for p in path.parent.glob("exercises/*/*/missions.yaml"))


def check_document(path: Path, write: bool = False) -> list[str]:
    """Lỗi của các khối console; `write` thì thay kết quả bằng kết quả thật."""
    errors = []
    sections = re.split(r"(?m)^(?=## )", path.read_text(encoding="utf-8"))
    parsed = [[split_steps(match.group(1)) for match in BLOCK.finditer(section)] for section in sections]
    commands = [line for blocks in parsed for line in ["cd", *(command for block in blocks for command, _ in block)]]
    actual = iter(run_steps(commands, vm=uses_vm(path)))
    for index, (section, blocks) in enumerate(zip(sections, parsed)):
        next(actual)
        filled = []
        for block in blocks:
            lines = ""
            for command, expected in block:
                shown = next(actual)
                keep = matches(expected, shown)
                if not keep:
                    errors.append(f"{path}: `$ {command}` in ra:\n{shown}--- trong bài là:\n{expected}")
                lines += "$ " + command.replace("\n", "\n> ") + "\n" + (expected if keep else shown)
            filled.append(f"```console\n{lines}```")
        replacements = iter(filled)
        sections[index] = BLOCK.sub(lambda _: next(replacements), section)
    if write:
        path.write_text("".join(sections), encoding="utf-8")
    return errors


if __name__ == "__main__":
    linuxkit.ensure_image()
    for name in sys.argv[1:]:
        print(f"{name}: điền {len(check_document(Path(name), write=True))} kết quả")
