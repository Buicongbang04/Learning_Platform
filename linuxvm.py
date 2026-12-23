"""Phòng tập máy ảo của track Linux. Cùng giao diện với `linuxkit.Room`, nhưng là một máy Debian 12 có systemd, đĩa và boot thật.

Người học ngồi ở console nối tiếp, bộ chấm nói chuyện với `setup/linux/vm/agent.py` trong máy qua cổng virtio-serial. Cả hai không cần mạng và vẫn
chạy khi máy ở chế độ cấp cứu.
"""

import base64
import contextlib
import ctypes
import fcntl
import hashlib
import itertools
import json
import os
import select
import shutil
import signal
import socket
import subprocess
import sys
import termios
import time
import tty
from collections.abc import Callable, Sequence
from pathlib import Path

import fdekit
import linuxkit
from linuxkit import IMAGE_DIR, LabError, Room, RoomLost, Shell

VM_DIR = IMAGE_DIR / "vm"
GOLDENS = fdekit.RAW / "linux-vm"
QEMU = "qemu-system-x86_64"
MEMORY_MB = 1024
BOOT_WAIT = 120
CALL_WAIT = 120
LOST_WAIT = 10
BUILD_WAIT = 1800
KEEP_DAYS = 7
ESCAPE = b"\x1d" * 3
ESCAPE_HELP = "Máy không còn phản ứng? Bấm Ctrl-] ba lần để thoát phòng tập."
NEED_KVM = "Bài này cần máy ảo: /dev/kvm và QEMU. Trên Debian, Ubuntu: sudo apt install qemu-system-x86 qemu-utils, rồi thêm bạn vào nhóm kvm và đăng nhập lại."


def available() -> bool:
    return os.access("/dev/kvm", os.R_OK | os.W_OK) and bool(shutil.which(QEMU) and shutil.which("qemu-img"))


def _sources() -> list[Path]:
    return [*sorted(p for p in VM_DIR.glob("*") if p.is_file()), IMAGE_DIR / "lab.bashrc"]


def golden_path() -> Path:
    digest = hashlib.sha256(fdekit.IMAGES["debian-12"].sha256.encode())
    for path in _sources():
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return GOLDENS / f"debian-12-{digest.hexdigest()[:12]}.qcow2"


def _die_with_parent() -> None:
    ctypes.CDLL(None).prctl(1, signal.SIGKILL)


def _start(args: Sequence[str], cwd: Path) -> subprocess.Popen:
    argv = [QEMU, "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", "2", "-nodefaults", "-no-user-config", "-display", "none"]
    return subprocess.Popen(
        [*argv, "-device", "virtio-rng-pci", *args], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        start_new_session=True, preexec_fn=_die_with_parent, cwd=cwd,
    )


def _overlay(path: Path, base: Path) -> str:
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2", "-b", str(base), str(path)], check=True)
    return _drive(path)


def _drive(path: Path, form: str = "qcow2,discard=unmap,werror=report") -> str:
    return f"file={fdekit._opt(path)},if=virtio,format={form}"


def ensure_golden() -> None:
    """Dựng máy gốc một lần: tải cloud image Debian 12 đã ghim, cài công cụ, gắn bộ chấm. Cần mạng."""
    if not available():
        raise LabError(NEED_KVM)
    golden = golden_path()
    if golden.is_file():
        return
    GOLDENS.mkdir(parents=True, exist_ok=True)
    with open(GOLDENS / ".khoa", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Một cửa sổ khác đang dựng máy ảo gốc, chờ nó xong...", flush=True)
            fcntl.flock(lock, fcntl.LOCK_EX)
        if not golden.is_file():
            _make_golden(golden)


def _make_golden(golden: Path) -> None:
    clean_builds()
    _need_memory(2048)
    _need_disk(GOLDENS, 4)
    print("Dựng máy ảo gốc lần đầu, mất vài phút và cần mạng...", flush=True)
    work = GOLDENS / f".dung-{os.getpid()}"
    work.mkdir()
    try:
        _build(golden, work, fdekit.fetch_image("debian-12").resolve())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        raise LabError(f"Dựng máy ảo gốc thất bại: {error}") from error
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for old in GOLDENS.glob("debian-12-*.qcow2"):
        if old != golden and time.time() - old.stat().st_mtime > KEEP_DAYS * 86400:
            old.unlink()


def _dead_builds() -> list[Path]:
    return [p for p in GOLDENS.glob(".dung-*") if not Path(f"/proc/{p.name.split('-')[1]}").exists()]


def clean_builds() -> list[str]:
    found = _dead_builds()
    for path in found:
        shutil.rmtree(path, ignore_errors=True)
    return [path.name for path in found]


def _build(golden: Path, work: Path, image: Path) -> None:
    targets = {path: f"/opt/lab/{path.name}" for path in _sources()[:-1]}
    targets |= {
        VM_DIR / "login.sh": "/opt/lab/login",
        VM_DIR / "lab-agent.service": "/etc/systemd/system/lab-agent.service",
        VM_DIR / "console.conf": "/etc/systemd/system/serial-getty@ttyS0.service.d/lab.conf",
        IMAGE_DIR / "lab.bashrc": "/opt/lab/lab.bashrc",
    }
    files = [{"path": where, "encoding": "b64", "content": base64.b64encode(path.read_bytes()).decode()} for path, where in targets.items()]
    config = {"write_files": files, "runcmd": ["bash /opt/lab/prepare.sh > /dev/ttyS1 2>&1; poweroff"]}
    seed = fdekit.write_seed_iso(work / "seed.iso", instance_id="linuxkit", public_key="ssh-ed25519 AAAA linuxkit", cloud_config=config)
    log = work / "cai-dat.log"
    process = _start(
        ["-m", "2048", "-serial", "null", "-serial", f"file:{log}", "-drive", _overlay(work / "disk.qcow2", image)]
        + ["-drive", _drive(seed, "raw,readonly=on"), "-netdev", "user,id=n0", "-device", "virtio-net-pci,netdev=n0"],
        work,
    )
    began = time.monotonic()
    while process.poll() is None:
        try:
            process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            minutes = (time.monotonic() - began) / 60
            if minutes > BUILD_WAIT / 60:
                process.kill()
                process.communicate()
                raise RuntimeError(f"quá {BUILD_WAIT // 60} phút chưa xong, thường do mạng chậm. Thử lại lúc khác.") from None
            last = (log.read_text(errors="replace").strip().splitlines() or [""])[-1] if log.exists() else ""
            print(f"  {minutes:.1f} phút: {last[:100]}", flush=True)
    said = process.communicate()[1].decode(errors="replace").strip()
    text = log.read_text(errors="replace") if log.exists() else said
    if "LINUXKIT-XONG" not in text:
        raise RuntimeError("máy không cài xong. Cuối nhật ký cài đặt:\n" + "\n".join([*text.splitlines()[-30:], said]))
    done = work / "xong.qcow2"
    subprocess.run(["qemu-img", "convert", "-O", "qcow2", "-c", str(work / "disk.qcow2"), str(done)], check=True)
    os.replace(done, golden)


def _dial(folder: Path, name: str) -> socket.socket:
    """Nối vào socket `name` trong `folder`. Đi qua /proc/self/fd vì đường dẫn socket chỉ được dài 108 byte."""
    link, handle = socket.socket(socket.AF_UNIX), os.open(folder, os.O_PATH)
    try:
        link.connect(f"/proc/self/fd/{handle}/{name}")
        return link
    except OSError:
        link.close()
        raise
    finally:
        os.close(handle)


def _need_disk(folder: Path, gigabytes: float) -> None:
    free = shutil.disk_usage(folder).free / 2**30
    if free < gigabytes:
        raise LabError(f"Ổ đĩa chứa {folder} còn trống {free:.1f} GB, cần khoảng {gigabytes} GB. Dọn bớt rồi thử lại.")


def _need_memory(size: int | None = None) -> None:
    size = size or MEMORY_MB
    fields = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    free = int(fields["MemAvailable"].split()[0]) // 1024
    if free < size + 512:
        raise LabError(f"Máy còn trống {free} MB RAM, máy ảo cần khoảng {size + 512} MB. Đóng bớt chương trình rồi thử lại.")


def rooms_dir() -> Path:
    return linuxkit.Results().path.parent / "vm"


def leftovers() -> list[str]:
    """Thư mục phòng máy ảo mà tiến trình mở nó đã chết. QEMU chết theo tiến trình đó nên chỉ còn vài tệp nhỏ."""
    folders = rooms_dir().glob("linuxkit-vm-*") if rooms_dir().is_dir() else []
    dead = [p.name for p in folders if not Path(f"/proc/{p.name.split('-')[2]}").exists()]
    return sorted(dead + [p.name for p in _dead_builds()])


def clean() -> list[str]:
    names = leftovers()
    clean_builds()
    for name in names:
        shutil.rmtree(rooms_dir() / name, ignore_errors=True)
    return names


class VmRoom(Room):
    """Một máy ảo dùng một lần. `disks`: cỡ (GB) của các đĩa trống gắn thêm, thành /dev/vdb, /dev/vdc…

    `cold`: người học vào đúng lúc máy khởi động lại sau khi dựng cảnh, để thấy cả menu GRUB và quá trình boot.
    """

    _numbers = itertools.count(1)

    def __init__(self, disks: Sequence[float] = (), cold: bool = False):
        if not available():
            raise LabError(NEED_KVM)
        _need_memory()
        self.name = f"linuxkit-vm-{os.getpid()}-{next(self._numbers)}"
        self.dir = rooms_dir() / self.name
        shutil.rmtree(self.dir, ignore_errors=True)
        self.dir.mkdir(parents=True)
        self._pending, self._answers, self._calls = b"", b"", itertools.count(1)
        self._console_ready, self._size, self._off = False, "", False
        self.cold, self._volatile = cold, ""
        self.process = None
        try:
            _need_disk(self.dir, 1.5)
            self._boot(disks)
        except RoomLost as error:
            self.process.kill()
            said = self.process.communicate()[1].decode(errors="replace").strip()
            self.close()
            raise LabError(f"Không mở được máy ảo: {said or error}") from error
        except BaseException:
            self.close()
            raise

    def _boot(self, disks: Sequence[float]) -> None:
        os.utime(golden_path())
        drives = ["-drive", _overlay(self.dir / "disk.qcow2", golden_path())]
        for number, size in enumerate(disks):
            path = self.dir / f"them-{number}.qcow2"
            subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", str(path), f"{int(size * 1024)}M"], check=True)
            drives += ["-drive", _drive(path)]
        ports = ["-device", "virtio-serial-pci"]
        for name in ("rpc", "request", "console"):
            ports += ["-chardev", f"socket,id={name},path={name},server=on,wait=off"]
        for name in ("rpc", "request"):
            ports += ["-device", f"virtserialport,chardev={name},name=lab.{name}"]
        self.process = _start(["-name", self.name, "-m", str(MEMORY_MB), "-serial", "chardev:console", "-nic", "none", *ports, *drives], self.dir)
        self._rpc, self._requests = (self._connect(name) for name in ("rpc", "request"))
        self._wait_agent(BOOT_WAIT)
        self.run("systemctl is-system-running --wait; systemctl stop serial-getty@ttyS0; systemctl reset-failed 'session-*.scope'; sed -i 's/set timeout=0$/set timeout=5/' /boot/grub/grub.cfg", check=False)
        for path in self.dir.glob("*.qcow2"):
            path.unlink()

    def _connect(self, name: str) -> socket.socket:
        end = time.monotonic() + 10
        while True:
            try:
                return _dial(self.dir, name)
            except OSError:
                if self.process.poll() is not None:
                    raise LabError(f"Không mở được máy ảo: {self.process.stderr.read().decode(errors='replace').strip()}") from None
                if time.monotonic() > end:
                    raise LabError("QEMU không mở cổng điều khiển.") from None
                time.sleep(0.02)

    def _call(self, script: str, args: Sequence[str], user: str, stdin: bytes, wait: float) -> dict | None:
        """Gửi một lệnh cho agent; None nếu quá `wait` giây chưa có trả lời."""
        number = next(self._calls)
        call = {"id": number, "script": script, "args": list(args), "user": user, "stdin": base64.b64encode(stdin).decode()}
        end = time.monotonic() + wait
        try:
            self._rpc.settimeout(wait)
            self._rpc.sendall(b"\n" + json.dumps(call).encode() + b"\n")
            while True:
                while b"\n" in self._answers:
                    answer = self._next_answer()
                    if answer.get("id") == number:
                        return answer
                    if "hello" in answer:
                        end = min(end, time.monotonic() + LOST_WAIT)
                self._rpc.settimeout(max(0.01, end - time.monotonic()))
                chunk = self._rpc.recv(65536)
                if not chunk:
                    raise RoomLost("Máy ảo đã tắt.")
                self._answers += chunk
        except TimeoutError:
            return None
        except OSError as error:
            raise RoomLost("Máy ảo đã tắt.") from error

    def _next_answer(self) -> dict:
        """Dòng kế tiếp của agent, {} nếu dòng bị đứt. Lời chào nghĩa là agent vừa chạy lại: lệnh gửi trước đó có thể đã mất."""
        line, _, self._answers = self._answers.partition(b"\n")
        try:
            answer = json.loads(line)
        except ValueError:
            return {}
        if "hello" in answer:
            self._size = ""
        return answer

    def _hear(self) -> None:
        """Đọc lời chào của agent khi không có lệnh nào đang chờ."""
        with contextlib.suppress(OSError):
            if select.select([self._rpc], [], [], 0)[0]:
                self._answers += self._rpc.recv(65536)
        while b"\n" in self._answers:
            self._next_answer()

    def booted(self, wait: float = 1) -> bool:
        return self._call("true", (), "root", b"", wait) is not None

    def _wait_agent(self, wait: float) -> None:
        end = time.monotonic() + wait
        while not self.booted():
            if time.monotonic() > end:
                raise LabError("Máy ảo không khởi động xong.")

    def reboot(self, wait: float = BOOT_WAIT) -> None:
        """Khởi động lại máy ảo và chờ nó lên xong, dùng khi dựng cảnh."""
        before = self.run("cat /proc/sys/kernel/random/boot_id")
        self._call("systemctl reboot", (), "root", b"", 2)
        end = time.monotonic() + wait
        while True:
            answer = self._call("cat /proc/sys/kernel/random/boot_id", (), "root", b"", 1)
            if answer and base64.b64decode(answer["out"]).decode() != before:
                self.run("systemctl is-system-running --wait; systemctl stop serial-getty@ttyS0; systemctl reset-failed 'session-*.scope'", check=False)
                return
            if time.monotonic() > end:
                raise LabError("Máy ảo không khởi động lại xong.")

    def _exec(self, script: str, *args: str, user: str = "root", stdin: bytes | None = None, check: bool = True):
        answer = self._call(script, args, user, stdin or b"", CALL_WAIT)
        if answer is None:
            raise RoomLost("Máy ảo không trả lời. Có thể nó đang khởi động lại; chờ một lát rồi thử lại, hoặc gõ redo.")
        done = subprocess.CompletedProcess(script, answer["code"], base64.b64decode(answer["out"]), base64.b64decode(answer["err"]))
        if check and done.returncode:
            raise LabError(done.stderr.decode(errors="replace").strip() or f"lệnh trong máy ảo thoát với mã {done.returncode}")
        return done

    def close(self) -> None:
        if self.process and not self.process.stderr.closed:
            self.process.kill()
            self.process.communicate()
        for link in ("_rpc", "_requests"):
            if hasattr(self, link):
                getattr(self, link).close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def shell_argv(self, clean: bool = False) -> list[str]:
        return [sys.executable, str(linuxkit.ROOT / "linuxvm.py"), str(self.dir)]

    def settled(self) -> None:
        """Nhớ xem cảnh có thứ gì chỉ sống tới lần khởi động lại: máy giả lập, dịch vụ tạm của systemd-run."""
        script = "[ -n \"$(ls /run/netns /run/systemd/transient/*.service 2> /dev/null)\" ] && cat /proc/sys/kernel/random/boot_id || true"
        self._volatile = "" if self.cold else self.run(script)

    def notice(self) -> str:
        if self._volatile and self.run("cat /proc/sys/kernel/random/boot_id") != self._volatile:
            return "Máy đã khởi động lại nên những máy và dịch vụ giả lập của nhiệm vụ này không còn. Gõ redo để làm lại; bộ chấm tự thử việc khởi động lại."
        return ""

    def _hung_up(self) -> bool:
        """QEMU đã đóng cổng điều khiển, tức là máy ảo đã tắt."""
        with contextlib.suppress(OSError):
            return bool(select.select([self._requests], [], [], 0.3)[0]) and not self._requests.recv(1, socket.MSG_PEEK)
        return True

    def ended(self) -> str:
        return "Máy ảo đã tắt nên phòng tập đóng lại. Làm lại nhiệm vụ này: gõ lệnh play lần nữa." if self._off or self._hung_up() else ""

    def follow_console(self) -> bool:
        """Mở shell của người học khi console đã nối, và giữ cỡ màn hình trong máy ảo khớp với terminal thật."""
        if not self._console_ready:
            if not (self.dir / "size").exists():
                return False
            self._console_ready = True
            self._resize()
            if self.cold:
                self._call("sync; systemctl reboot", (), "root", b"", 2)
            else:
                self._exec("systemctl start serial-getty@ttyS0")
        else:
            self._hear()
            if (self.dir / "size").read_text() != self._size:
                self._resize()
        return True

    def _resize(self) -> None:
        size = (self.dir / "size").read_text()
        rows, columns = size.split()
        script = 'echo "rows $1 cols $2" > /opt/lab/size; stty -F /dev/ttyS0 rows "$1" cols "$2"'
        if self._call(script, (rows, columns), "root", b"", 3):
            self._size = size

    def request(self, stopped: Callable[[], bool] = lambda: False) -> tuple[str, Shell] | None:
        while b"\n" not in self._pending:
            if stopped() or self.process.poll() is not None:
                self._off = self._hung_up()
                return None
            self.follow_console()
            if select.select([self._requests], [], [], 0.1)[0]:
                chunk = self._requests.recv(65536)
                if not chunk:
                    self._off = True
                    return None
                self._pending += chunk
        line, _, self._pending = self._pending.partition(b"\n")
        if line == b"exit":
            return None
        found = self._parse(line)
        return found or self.request(stopped)


def _console(folder: Path) -> None:
    """Nối terminal hiện tại vào console của máy ảo, chạy tới khi máy ảo tắt."""
    link = _dial(folder, "console")
    size = folder / "size"

    def measure(*_) -> None:
        columns, rows = os.get_terminal_size(0)
        temporary = size.with_suffix(".moi")
        temporary.write_text(f"{rows or 24} {columns or 80}")
        os.replace(temporary, size)

    print(ESCAPE_HELP, flush=True)
    typed = b""
    saved = termios.tcgetattr(0)
    tty.setraw(0)
    try:
        signal.signal(signal.SIGWINCH, measure)
        measure()
        while True:
            ready = select.select([0, link], [], [])[0]
            if link in ready:
                data = link.recv(65536)
                if not data:
                    return
                while data:
                    data = data[os.write(1, data) :]
            if 0 in ready:
                data = os.read(0, 4096)
                typed = (typed + data)[-len(ESCAPE) :]
                if not data or typed == ESCAPE:
                    return
                link.sendall(data)
    except (OSError, FileNotFoundError):
        return
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, saved)


if __name__ == "__main__":
    _console(Path(sys.argv[1]))
