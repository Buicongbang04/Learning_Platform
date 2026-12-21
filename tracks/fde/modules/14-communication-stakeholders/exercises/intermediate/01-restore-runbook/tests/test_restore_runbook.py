"""Runbook khôi phục quillo ở bệnh viện, chấm bằng cách chạy nó. Chạy thẳng tệp này từ gốc repo
(`PYTHONPATH=. uv run python <tệp>`) để dựng máy bệnh viện ngay sau sự cố và tự thử: in lệnh SSH, cổng quillo,
chờ Enter."""

import secrets
import shlex
import subprocess
import sys
import time

import httpx
import pytest

import fdekit
import fdesoft
from testkit import Exercise

ex = Exercise(__file__)
SNAPSHOT = "09-production-trust-hospital"
MEMORY_MB = 3072
INSTALL = "/home/fde/quillo-1.0.0"
BACKUPS = "/home/fde/backups"
VOLUME = "quillo_db-data"
BUDGET = 280
RUNBOOK_LIMIT = 150
HEALTH_GRACE = 20
REMOVE = "DELETE FROM documents WHERE id IN (SELECT id FROM documents ORDER BY random() LIMIT {n})"


class Clock:
    def __init__(self, seconds: float) -> None:
        self.seconds = seconds
        self.deadline = time.monotonic() + seconds

    def cap(self, limit: float, step: str) -> float:
        left = self.deadline - time.monotonic()
        if left < 5:
            pytest.fail(f"Test đã dùng hết ngân sách {self.seconds:.0f} s trước bước: {step}")
        return min(limit, left)


def blocks(text: str) -> list[str]:
    """Khối ```sh runbook (không tên) theo `fdesoft.runbook_blocks`: rào theo CommonMark, cùng luật với capstone M14."""
    found = fdesoft.runbook_blocks(text, "runbook.md")
    named = sorted(name for name in found if name)
    assert not named, f"runbook.md: bài này chỉ chạy khối ```sh runbook không tên, đang có runbook:{named}"
    return found.get(None, [])


def sh(m: fdekit.VM, cmd: str, timeout: float = 60) -> subprocess.CompletedProcess:
    for attempt in range(3):
        try:
            done = m.ssh(cmd, timeout=timeout)
        except subprocess.TimeoutExpired:
            pytest.fail(f"Lệnh trong VM chạy quá {timeout:.0f} s: {cmd[:150]}")
        if done.returncode != 255 or attempt == 2:
            return done
        time.sleep(2)
    return done


class Hospital:
    def __init__(self, site: fdekit.Site, clock: Clock) -> None:
        self.vm = site.vm
        self.clock = clock
        self.url = f"http://127.0.0.1:{site.vm.port(18080)}"

    def health(self) -> int:
        try:
            return httpx.get(f"{self.url}/healthz", timeout=5, trust_env=False).status_code
        except httpx.HTTPError:
            return 0

    def wait_health(self, limit: float, step: str) -> bool:
        deadline = time.monotonic() + self.clock.cap(limit, step)
        while time.monotonic() < deadline:
            if self.health() == 200:
                return True
            time.sleep(2)
        return False

    def sql(self, query: str) -> str:
        done = sh(self.vm, f"cd {INSTALL} && docker compose exec -T db psql -X -q -At -U quillo -d quillo "
                           f"-c {shlex.quote(query)}", timeout=self.clock.cap(60, "psql"))
        assert done.returncode == 0, f"psql trong container db lỗi: {done.stderr[-500:]}"
        return done.stdout.strip()

    def counts(self) -> tuple[int, int]:
        documents, chunks = self.sql("SELECT (SELECT count(*) FROM documents) || ' ' || "
                                     "(SELECT count(*) FROM chunks)").split()
        return int(documents), int(chunks)

    def backup(self) -> str:
        done = sh(self.vm, f"cd {INSTALL} && ops/backup.sh {BACKUPS}", timeout=self.clock.cap(90, "backup đêm"))
        assert done.returncode == 0, f"Test không tạo được bản backup đêm: {done.stderr[-800:]}"
        return done.stdout.strip().splitlines()[-1]

    def backup_state(self) -> str:
        return sh(self.vm, f"cd {BACKUPS} && find . -type f -exec sha256sum {{}} + | sort",
                  timeout=self.clock.cap(60, "kiểm thư mục backup")).stdout

    def documents_via_api(self) -> int:
        token = sh(self.vm, f"sed -n 's/^QUILLO_ADMIN_TOKEN=//p' {INSTALL}/.env",
                   timeout=self.clock.cap(30, "đọc token")).stdout.strip()
        try:
            reply = httpx.get(f"{self.url}/api/documents", headers={"Authorization": f"Bearer {token}"},
                              timeout=self.clock.cap(30, "gọi /api/documents"), trust_env=False)
        except httpx.HTTPError as error:
            pytest.fail(f"/api/documents không trả lời sau khi chạy runbook: {error}")
        assert reply.status_code == 200, f"/api/documents trả {reply.status_code} sau khi chạy runbook"
        return len(reply.json())

    def stage_incident(self) -> tuple[tuple[int, int], str]:
        """Hai bản backup đêm (bản sau ít hơn 1–3 tài liệu), rồi sự cố: volume dữ liệu Postgres bị xoá."""
        assert self.wait_health(180, "boot snapshot"), "quillo không trả /healthz 200 sau khi boot snapshot"
        made = sh(self.vm, f"mkdir -p {BACKUPS} && chmod 0700 {BACKUPS}",
                  timeout=self.clock.cap(30, "tạo thư mục backup"))
        assert made.returncode == 0, made.stderr
        self.backup()
        time.sleep(1.2)
        self.sql(REMOVE.format(n=1 + secrets.randbelow(3)))
        self.backup()
        before = self.counts()
        state = self.backup_state()
        broken = sh(self.vm, f"cd {INSTALL} && docker compose rm -sf db && docker volume rm {VOLUME}",
                    timeout=self.clock.cap(90, "dựng sự cố"))
        assert broken.returncode == 0, f"Test không dựng được sự cố: {broken.stderr[-800:]}"
        assert self.health() != 200, "quillo vẫn trả /healthz 200 sau khi mất volume dữ liệu"
        return before, state

    def run_block(self, n: int, block: str, deadline: float) -> None:
        limit = deadline - time.monotonic()
        if limit < 1:
            pytest.fail(f"Runbook hết thời gian trước khối {n}")
        try:
            done = subprocess.run([*self.vm.ssh_command(), "cd /home/fde && b=$(cat) && exec sh -eu -c \"$b\" </dev/null"], input=block,
                                  capture_output=True, text=True, timeout=limit)
        except subprocess.TimeoutExpired:
            pytest.fail(f"Runbook hết thời gian (còn {limit:.0f} s khi bắt đầu khối {n})")
        assert done.returncode == 0, (f"Khối runbook {n} thoát {done.returncode}\n--- stdout ---\n{done.stdout[-1500:]}"
                                      f"\n--- stderr ---\n{done.stderr[-1500:]}")


def test_runbook_restores_quillo():
    found = blocks(ex.path("runbook.md").read_text(encoding="utf-8"))
    assert found, "runbook.md chưa có khối ```sh runbook nào"
    clock = Clock(BUDGET)
    with fdekit.customer_site("hospital", base=fdekit.derived(SNAPSHOT), memory_mb=MEMORY_MB,
                              forwards=(18080,)) as site:
        h = Hospital(site, clock)
        before, state = h.stage_incident()
        deadline = time.monotonic() + clock.cap(RUNBOOK_LIMIT, "chạy runbook")
        for n, block in enumerate(found, 1):
            h.run_block(n, block, deadline)
        assert h.wait_health(HEALTH_GRACE, "kiểm /healthz"), \
            f"quillo chưa trả /healthz 200 trong {HEALTH_GRACE} s sau khối runbook cuối"
        after = h.counts()
        assert after == before, f"Database sau khi khôi phục có (tài liệu, chunk) = {after}, trước sự cố là {before}"
        assert h.documents_via_api() == before[0], "/api/documents không trả đủ tài liệu như trước sự cố"
        assert h.backup_state() == state, f"Runbook đã thêm, xoá hay sửa tệp trong {BACKUPS}"


def main() -> None:
    with fdekit.customer_site("hospital", base=fdekit.derived(SNAPSHOT), memory_mb=MEMORY_MB,
                              forwards=(18080,)) as site:
        h = Hospital(site, Clock(3600))
        h.stage_incident()
        print(f"""
Máy bệnh viện ngay sau sự cố (volume dữ liệu Postgres đã mất, có hai bản backup đêm ở {BACKUPS}).
SSH:                    {shlex.join(site.vm.ssh_command())}
quillo (từ laptop):     {h.url}   (cài ở {INSTALL})
Chạy thử một khối:      <lệnh SSH ở trên> 'cd /home/fde && sh -eu -s' < khoi.sh
Nhấn Enter để dọn máy.""")
        input()


if __name__ == "__main__":
    sys.exit(main())
