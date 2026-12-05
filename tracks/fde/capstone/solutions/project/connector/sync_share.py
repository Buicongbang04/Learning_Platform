"""Connector file share → quillo cho công ty luật: chép tệp mới/đổi từ share SMB vào inbox của worker (giữ cây thư mục
để ACL theo thư mục áp được), gỡ khỏi quillo tài liệu đã bị xoá hoặc thay ở nguồn.

Chạy trong image quillo-api (Python 3.12, psycopg, `quillo.ingest`) như CronJob; `smbprotocol`/`pyspnego` là wheel
thuần Python nằm trên PYTHONPATH (ConfigMap). Dòng cuối stdout là báo cáo JSON; có lỗi từng tệp thì thoát 1, lỗi cả
phiên (sai mật khẩu, không tới share) thì thoát 2; đang có lần chạy khác giữ khoá trạng thái thì thoát 3 mà không làm gì.
"""

import argparse
import fcntl
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path, PurePosixPath

import psycopg
import smbclient
from smbprotocol.exceptions import SMBException

from quillo.ingest import MAX_FOLDER_DEPTH, document_path

IGNORED = {"thumbs.db", "desktop.ini", ".ds_store"}
RESERVED = {"done", "failed"}
CHUNK = 1 << 20


def ignored(name: str) -> bool:
    return name.startswith("~$") or name.startswith(".") or name.lower() in IGNORED


def listing(root: str, port: int) -> dict[str, dict]:
    found: dict[str, dict] = {}
    pending = [""]
    while pending:
        rel = pending.pop()
        folder = root + ("\\" + rel.replace("/", "\\") if rel else "")
        for entry in smbclient.scandir(folder, port=port):
            if ignored(entry.name):
                continue
            path = f"{rel}/{entry.name}" if rel else entry.name
            if entry.is_dir():
                pending.append(path)
            elif entry.is_file():
                info = entry.smb_info
                found[path] = {"mtime": info.last_write_time.isoformat(), "size": int(info.end_of_file)}
    return found


def inbox_path(inbox: Path, rel: str) -> Path:
    """Đích trong inbox của một tệp trên share. Từ chối đường dẫn tuyệt đối, `.`/`..`, thành phần chứa `\\`, thư mục
    riêng của worker (`done/`, `failed/` ở gốc) và tệp sâu hơn MAX_FOLDER_DEPTH thư mục (worker không quét tới)."""
    path = PurePosixPath(rel)
    parts = path.parts
    if not parts or path.is_absolute() or any(p in {"", ".", ".."} or "\\" in p for p in parts) \
            or parts[0] in RESERVED or len(parts) - 1 > MAX_FOLDER_DEPTH:
        raise ValueError(f"đường dẫn không giao được vào inbox: {rel!r}")
    return inbox.joinpath(*parts)


def stored_name(rel: str) -> str:
    path = PurePosixPath(rel)
    return document_path(str(path.parent) if str(path.parent) != "." else "", path.name)


def fetch(root: str, port: int, rel: str, staging: Path) -> tuple[Path, str]:
    digest = hashlib.sha256()
    fd, name = tempfile.mkstemp(dir=staging, prefix=".connector-", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as out, smbclient.open_file(root + "\\" + rel.replace("/", "\\"), mode="rb",
                                                              port=port) as source:
            while chunk := source.read(CHUNK):
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise
    return Path(name), digest.hexdigest()


def sha256_of(path: Path) -> str | None:
    try:
        with path.open("rb") as handle:
            return hashlib.file_digest(handle, "sha256").hexdigest()
    except OSError:
        return None


def remove_delivered(inbox: Path, rel: str, sha: str) -> None:
    """Gỡ bản connector đã giao khỏi inbox: còn chờ ở đúng đường dẫn, hoặc đã nạp nằm ở `done/<đường dẫn>`; chỉ khi đúng
    nội dung đã giao (tệp người khác thả trùng tên, hay bản `-1` do worker đổi tên, được để yên)."""
    target = inbox_path(inbox, rel)
    for path in (target, inbox / "done" / target.relative_to(inbox)):
        if path.is_file() and sha256_of(path) == sha:
            path.unlink()


def save_state(path: Path, state: dict) -> None:
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".state-")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(state, handle, ensure_ascii=False, indent=1, sort_keys=True)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(name, path)


class Quillo:
    """Gỡ tài liệu khỏi quillo. Bản 1.0.0 không có API xoá: xoá đúng một dòng `documents` (chunk xoá theo khoá ngoại)
    khớp cả doc_id (16 ký tự đầu sha256 nội dung đã giao) lẫn đường dẫn đã lưu, để không bao giờ gỡ nhầm tài liệu cùng
    nội dung đã chuyển sang thư mục khác."""

    def __init__(self, url: str) -> None:
        self.url = url
        self.conn: psycopg.Connection | None = None

    def remove(self, sha: str, rel: str) -> int:
        if self.conn is None:
            self.conn = psycopg.connect(self.url, connect_timeout=10, autocommit=True)
        cur = self.conn.execute("DELETE FROM documents WHERE id = %s AND filename = %s", (sha[:16], stored_name(rel)))
        return cur.rowcount

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()


def sync(args: argparse.Namespace, password: str, quillo: Quillo) -> dict:
    smbclient.register_session(args.server, username=args.user, password=password, port=args.port)
    root = f"\\\\{args.server}\\{args.share}"
    inbox = Path(args.inbox)
    state_path = Path(args.state)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {"files": {}}
    known: dict[str, dict] = state["files"]
    report = {"added": [], "updated": [], "deleted": [], "errors": []}
    current = listing(root, args.port)

    for rel, meta in sorted(current.items()):
        old = known.get(rel)
        if old and old["mtime"] == meta["mtime"] and old["size"] == meta["size"]:
            continue
        try:
            target = inbox_path(inbox, rel)
            temp, digest = fetch(root, args.port, rel, inbox)
        except (SMBException, OSError, ValueError) as error:
            report["errors"].append(rel)
            print(f"không giao được {rel}: {type(error).__name__}: {error}", file=sys.stderr)
            continue
        if old and old["sha256"] == digest:
            temp.unlink()
            known[rel] = meta | {"sha256": digest}
            save_state(state_path, state)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(temp, target)
        known[rel] = meta | {"sha256": digest}
        if old:
            known[rel]["stale"] = old.get("stale", []) + [old["sha256"]]
            report["updated"].append(rel)
        else:
            report["added"].append(rel)
        save_state(state_path, state)

    for rel, entry in sorted(known.items()):
        if not entry.get("stale"):
            continue
        try:
            for sha in list(entry["stale"]):
                quillo.remove(sha, rel)
                entry["stale"].remove(sha)
        except psycopg.Error as error:
            report["errors"].append(rel)
            print(f"chưa gỡ được bản cũ của {rel} khỏi quillo: {type(error).__name__}", file=sys.stderr)
        save_state(state_path, state)

    for rel in sorted(set(known) - set(current)):
        entry = known[rel]
        try:
            for sha in [*entry.get("stale", []), entry["sha256"]]:
                remove_delivered(inbox, rel, sha)
                quillo.remove(sha, rel)
        except (psycopg.Error, OSError, ValueError) as error:
            report["errors"].append(rel)
            print(f"chưa gỡ được {rel} khỏi quillo: {type(error).__name__}", file=sys.stderr)
            continue
        del known[rel]
        report["deleted"].append(rel)
        save_state(state_path, state)
    save_state(state_path, state)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("--server", "--share", "--user", "--password-file", "--inbox", "--state"):
        parser.add_argument(flag, required=True)
    parser.add_argument("--port", type=int, default=445)
    args = parser.parse_args()
    url = os.environ.get("QUILLO_DATABASE_URL", "")
    if not url:
        print("thiếu QUILLO_DATABASE_URL (cần để gỡ tài liệu đã xoá ở nguồn)", file=sys.stderr)
        return 2
    password = Path(args.password_file).read_text(encoding="utf-8").rstrip("\r\n")
    state_dir = Path(args.state).parent
    state_dir.mkdir(parents=True, exist_ok=True)
    lock = open(state_dir / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("đang có một lần chạy connector khác (khoá trạng thái đang bị giữ); bỏ qua lần này", file=sys.stderr)
        return 3
    quillo = Quillo(url)
    try:
        report = sync(args, password, quillo)
    except (SMBException, OSError, ValueError, KeyError) as error:
        print(f"đồng bộ thất bại: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    finally:
        quillo.close()
        smbclient.reset_connection_cache()
    print(json.dumps(report, ensure_ascii=False))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
