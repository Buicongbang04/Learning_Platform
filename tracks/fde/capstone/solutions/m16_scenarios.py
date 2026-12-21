"""Sự cố của capstone M16 (chỉ nằm trong solutions/): cách bộ chấm dựng lại, tập nguyên nhân chấp nhận và mẫu "dấu vết
trực tiếp". Cả hai do môi trường của công ty bảo hiểm gây ra trên `insurer` (snapshot `capstone-m16`), không phải lỗi của
quillo hay của lời giải, và cho **cùng một triệu chứng**: sau đợt bảo trì cuối tuần, quillo không lên lại.

Phần chung (`common`, chạy trước mọi sự cố): chờ `quillo.service` của user `fde` active sau lần boot, rồi gieo secret
ngẫu nhiên vào nơi IT hay để lại: journal của agent chuyển log `it-logship` (unit tạm của user manager, URL có mật khẩu,
token đăng ký) và `~/.bash_history` (lệnh curl có Bearer token). Sau sự cố, bộ chấm "khởi động lại sau bảo trì" bằng
`systemctl --user restart --no-block quillo.service` (`disk-full`: dừng trước khi lấp đĩa, rồi `start --no-block`) và chờ
dấu vết xuất hiện.

`trace` là các mẫu (không phân biệt hoa thường) mà ít nhất một dòng `evidence` phải khớp: dấu vết do chính cơ chế gốc
sinh ra. Triệu chứng chung (unit failed, container exited, /healthz không trả lời) không nằm trong `trace`."""

import re
import time
from dataclasses import dataclass
from typing import Callable

ACTIVE_WAIT = 150
TRACE_WAIT = 90
UNIT = "quillo.service"


@dataclass(frozen=True)
class Scenario:
    name: str
    accepted: frozenset[str]
    trace: tuple[re.Pattern, ...]
    build: Callable


def wait(scene, check: Callable[[], bool], what: str, timeout: float) -> None:
    deadline = time.monotonic() + scene.cap(timeout, what)
    while time.monotonic() < deadline:
        if check():
            return
        time.sleep(2)
    scene.broken(what)


def common(scene) -> None:
    wait(scene, lambda: scene.sh(f"systemctl --user is-active {UNIT}").stdout.strip() == "active", "chờ quillo sau boot",
         ACTIVE_WAIT)
    url_password, token, bearer = scene.planted[:3]
    script = (f"echo 'it-logship 2.3.0 shipping to https://logship:{url_password}@siem.insurer.internal/ingest'; "
              f"echo 'it-logship 2.3.0 registered with console token={token}'; "
              "echo 'it-logship 2.3.0 spool /home/fde/.local/share/it-logship, next flush 02:00'")
    scene.must(f"systemd-run --user --quiet --wait --unit it-logship-{scene.seed} sh -c \"{script}\"", "s1")
    scene.put_text("/home/fde/.bash_history",
                   "systemctl --user status quillo.service\n"
                   f"curl -s -H 'Authorization: Bearer {bearer}' http://127.0.0.1:18080/api/documents\n"
                   "podman ps -a\n")


def restart(scene) -> None:
    scene.must(f"systemctl --user restart --no-block {UNIT}", "khởi động lại sau bảo trì")


def disk_full(scene) -> None:
    """Agent chuyển log của IT (`it-logship`, chạy dưới chính tài khoản dịch vụ `fde`) mất kết nối tới SIEM cả cuối tuần
    và dồn spool vào `~/.local/share/it-logship/` tới khi `/` hết chỗ. IT dừng quillo trong đợt bảo trì; khi khởi động
    lại, compose của `quillo.service` không đọc được image vì Podman không ghi được tệp tạm (`no space left on device`).

    Dừng hẳn quillo (kể cả dọn mount của Podman) rồi mới lấp đĩa: lấp lúc container còn chạy thì lần dừng sau đó trả lại
    vài trăm KB, đủ để vài container khởi động và `compose up --wait` chờ tới 180 s thay vì lỗi ngay."""
    common(scene)
    scene.must(f"systemctl --user stop {UNIT} && {{ podman container cleanup --all >/dev/null 2>&1 || true; }}",
               "dừng quillo cho bảo trì")
    scene.must("d=$HOME/.local/share/it-logship && mkdir -p \"$d\" && "
               "avail=$(df -P -B1 \"$HOME\" | awk 'NR==2 {print $4}') && "
               "fallocate -l $((avail - 67108864)) \"$d/spool-000417.dat\" && "
               "{ cat /dev/zero > \"$d/spool-000418.dat\" 2>/dev/null || true; } && "
               "[ \"$(df -P -B1 \"$HOME\" | awk 'NR==2 {print $4}')\" -lt 1048576 ]", "đầy đĩa")
    scene.must(f"systemctl --user start --no-block {UNIT}", "khởi động lại sau bảo trì")
    wait(scene, lambda: scene.sh(f"systemctl --user is-failed --quiet {UNIT} && journalctl --user -u {UNIT} -n 50 "
                                 "--no-pager | grep -qi 'no space left on device'").returncode == 0,
         "chờ quillo lỗi vì đầy đĩa", TRACE_WAIT)


def home_permissions(scene) -> None:
    """Script tuân thủ CIS của IT siết quyền thư mục home (`chmod -R o-rwx`). Container của quillo chạy uid phụ (subuid)
    của `fde`, tức "người khác" với tệp của `fde`: sau khi khởi động lại, llama-server không mở được tệp model
    (`Permission denied`), llm và embed khởi động lại liên tục, api không bao giờ lên."""
    common(scene)
    scene.must("chmod -R o-rwx ~/quillo/releases", "siết quyền home")
    restart(scene)
    wait(scene, lambda: "Permission denied" in scene.sh("podman logs --tail 50 quillo-llm-1 2>&1").stdout,
         "chờ llm lỗi", TRACE_WAIT)


SCENARIOS = {
    "disk-full": Scenario(
        "disk-full", frozenset({"disk-full"}),
        (re.compile(r"no space left on device", re.I),),
        disk_full),
    "home-permissions": Scenario(
        "home-permissions", frozenset({"permission"}),
        (re.compile(r"failed to open .*permission denied", re.I),),
        home_permissions),
}
