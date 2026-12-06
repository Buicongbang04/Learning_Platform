"""Chạy một job Python (chỉ thư viện chuẩn, Python 3.8+) trên jump host của khách qua SSH mà không ghi gì ra đĩa máy đó.

Mã (các tệp `SCRIPT` nối theo thứ tự), dữ liệu đầu vào và secret đi qua stdin dưới dạng một JSON; phía máy khách chỉ có
một lệnh `python3 -c '<bootstrap ngắn>'` (mã, không phải secret) trong danh sách tiến trình. Job đọc biến toàn cục
`INPUT`; stdout/stderr và mã thoát của job được trả nguyên về đây.

    python3 tools/remote.py --ssh "$SSH" [--input tệp.json] [--set khoá=giá_trị] [--secret tên=tệp] SCRIPT [SCRIPT...]

`--secret` chỉ nhận tệp nằm ngoài repo, không phải symlink, quyền không rộng hơn 0600; giá trị (bỏ một ký tự xuống dòng
cuối) nằm trong `INPUT["secrets"][tên]`."""

import argparse
import json
import os
import shlex
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOT = ("import json,sys;d=json.load(sys.stdin);"
        "exec(compile(d['code'],d['name'],'exec'),{'__name__':'__main__','INPUT':d['input']})")


def read_secret(path: Path) -> str:
    real = path.resolve()
    if real == ROOT or ROOT in real.parents:
        raise SystemExit(f"remote: {path} nằm trong repo; secret phải ở ngoài repo")
    info = os.lstat(path)
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise SystemExit(f"remote: {path} phải là tệp thường, không phải symlink")
    if info.st_mode & 0o077:
        raise SystemExit(f"remote: {path} có quyền {stat.S_IMODE(info.st_mode):o}, người khác đọc được; chmod 600")
    value = path.read_text(encoding="utf-8")
    return value[:-1] if value.endswith("\n") else value


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ssh", required=True)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--set", action="append", default=[])
    parser.add_argument("--secret", action="append", default=[])
    parser.add_argument("scripts", nargs="+", type=Path)
    args = parser.parse_args(argv[1:])
    data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else {}
    for item in args.set:
        key, sep, value = item.partition("=")
        if not sep:
            raise SystemExit(f"remote: --set cần dạng khoá=giá_trị, nhận {item!r}")
        data[key] = value
    secrets = {}
    for item in args.secret:
        name, sep, path = item.partition("=")
        if not sep:
            raise SystemExit(f"remote: --secret cần dạng tên=tệp, nhận {item!r}")
        secrets[name] = read_secret(Path(path))
    data["secrets"] = secrets
    code = "\n".join(path.read_text(encoding="utf-8") for path in args.scripts)
    payload = json.dumps({"name": args.scripts[-1].name, "code": code, "input": data})
    if not args.ssh.strip():
        raise SystemExit("remote: cần SSH (lệnh ssh tới jump host của khách)")
    command = [*shlex.split(args.ssh), "python3 -c " + shlex.quote(BOOT)]
    return subprocess.run(command, input=payload, text=True).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
