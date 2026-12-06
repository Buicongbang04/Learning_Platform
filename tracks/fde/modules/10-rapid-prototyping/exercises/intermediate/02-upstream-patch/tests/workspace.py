"""Dựng bản sao git của cây mã quillo để làm patch gửi đội sản phẩm.

`uv run python <tệp này> <thư mục>` chép `tracks/fde/product` (bỏ `dist/` và cache) vào `<thư mục>`, `git init`, commit
một lần với tác giả và thời điểm cố định rồi gắn tag `base`. Test dựng đúng commit này để `git am` patch của bạn."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[8]
PRODUCT = ROOT / "tracks" / "fde" / "product"
IGNORE = shutil.ignore_patterns("dist", "__pycache__", ".pytest_cache", "*.pyc", ".venv", "node_modules")
IDENTITY = {"GIT_AUTHOR_NAME": "Quillo Product", "GIT_AUTHOR_EMAIL": "product@quillo.invalid",
            "GIT_COMMITTER_NAME": "Quillo Product", "GIT_COMMITTER_EMAIL": "product@quillo.invalid",
            "GIT_AUTHOR_DATE": "2026-11-01T09:00:00+07:00", "GIT_COMMITTER_DATE": "2026-11-01T09:00:00+07:00"}


def git(dest: Path, *args: str, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    clean.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "LC_ALL": "C"})
    return subprocess.run(["git", "-C", str(dest), *args], env={**clean, **(env or {})}, capture_output=True,
                          text=True, check=check, timeout=120)


def make_base(dest: Path) -> str:
    dest = Path(dest).resolve()
    if len(dest.parents) < 3:
        raise SystemExit(f"{dest}: chọn thư mục sâu ít nhất 3 cấp (vd. ~/work/quillo), release.py của quillo cần vậy")
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} đã có nội dung; chọn thư mục trống")
    shutil.copytree(PRODUCT, dest, ignore=IGNORE, dirs_exist_ok=True)
    git(dest, "init", "-q", "-b", "main")
    (dest / ".git" / "info").mkdir(parents=True, exist_ok=True)
    (dest / ".git" / "info" / "exclude").write_text("__pycache__/\n*.pyc\n.pytest_cache/\n", encoding="utf-8")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "quillo: cây mã hiện tại", env=IDENTITY)
    git(dest, "tag", "base")
    return git(dest, "rev-parse", "HEAD").stdout.strip()


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Cách dùng: uv run python {Path(__file__).name} <thư mục trống>")
    commit = make_base(Path(sys.argv[1]))
    print(f"Đã dựng {sys.argv[1]} (tag base = {commit[:12]}).\n"
          f"Sửa, commit (git -c user.name=... -c user.email=... commit), rồi:\n"
          f"  git -C {sys.argv[1]} format-patch base -o <thư mục bài>/starter/patches")


if __name__ == "__main__":
    main()
