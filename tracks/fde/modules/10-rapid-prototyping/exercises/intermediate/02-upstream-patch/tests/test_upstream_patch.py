"""Patch gửi đội sản phẩm quillo: `git am` mọi `patches/*.patch` của bài lên bản sao cây quillo (tag `base`, dựng bằng
`workspace.py`), rồi kiểm phạm vi, commit message, hành vi `ExtensionContext.allowed_prefixes` và test sản phẩm."""

import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from testkit import ROOT, Exercise, docker_ready

PRODUCT = ROOT / "tracks" / "fde" / "product"
for _path in (Path(__file__).resolve().parent, PRODUCT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import release  # noqa: E402
import workspace  # noqa: E402

ex = Exercise(__file__)
MAX_PATCHES = 3
ALLOWED = re.compile(r"^(src/quillo/[\w/.-]+\.(py|html|css|js)|tests/[\w/.-]+\.py|README\.md)$")
CUSTOMER_WORDS = ("lawfirm", "lawext", "riskreview", "công ty luật", "cong ty luat", "hop-dong", "hợp đồng của khách",
                  "phòng pháp chế", "staging của khách")
PRODUCT_TESTS = ["tests", "--ignore=tests/test_release.py", "--ignore=tests/test_packaging.py",
                 "--ignore=tests/test_chart.py", "--deselect=tests/test_oidc.py::test_keycloak_end_to_end"]
PYTEST_TIMEOUT = 150
COMMITTER = {"GIT_COMMITTER_NAME": "Quillo Product", "GIT_COMMITTER_EMAIL": "product@quillo.invalid"}

HIDDEN = '''
import textwrap

from fastapi.testclient import TestClient

from quillo.app import create_app
from quillo_support import AUTH, bearer, sso_settings, upload

PROBE = """
from fastapi import Depends


def register(app, ctx):
    @app.get("/ext/probe/prefixes")
    def prefixes(user=Depends(ctx.require_user)):
        first = ctx.allowed_prefixes(user)
        if isinstance(first, list):
            first.append("mutated/")
        return {"prefixes": ctx.allowed_prefixes(user)}
"""


def test_hidden_allowed_prefixes(database_url, fake_llm, idp, tmp_path):
    package = tmp_path / "ext" / "probe"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("")
    (package / "mod.py").write_text(textwrap.dedent(PROBE))
    acl = "legal:legal/contracts,finance:finance/,legal:shared/,ops:ops/"
    settings = sso_settings(database_url, fake_llm.url, idp, acl=acl, extensions=("probe.mod",),
                            extensions_path=str(tmp_path / "ext"))
    with TestClient(create_app(settings)) as client:
        for folder in ("legal/contracts", "legal/drafts", "finance", "shared", "ops", ""):
            fields = {"folder": folder} if folder else {}
            name = f"doc-{folder.replace('/', '-') or 'root'}.txt"
            assert upload(client, name, f"Text of {name}. Governed by the law of New York.", **fields).status_code == 201
        cases = {
            "admin": (AUTH, None),
            "an": (bearer(idp.token("u-an", ["/legal"])), ["legal/contracts/", "shared/"]),
            "binh": (bearer(idp.token("u-binh", ["/ops", "/finance"])), ["finance/", "ops/"]),
            "chi": (bearer(idp.token("u-chi", ["/finance", "/legal", "/ops"])),
                    ["finance/", "legal/contracts/", "ops/", "shared/"]),
            "dung": (bearer(idp.token("u-dung", ["/it"])), []),
            "em": (bearer(idp.token("u-em", [])), []),
        }
        for who, (headers, want) in cases.items():
            response = client.get("/ext/probe/prefixes", headers=headers)
            assert response.status_code == 200, f"{who}: HTTP {response.status_code} {response.text[:300]}"
            got = response.json()["prefixes"]
            assert got == want, f"{who}: allowed_prefixes cần {want}, có {got}"
            listed = sorted(d["filename"] for d in client.get("/api/documents", headers=headers).json())
            shown = sorted(d for d in listed if want is None or any(d.startswith(p) for p in want))
            assert listed == shown, f"{who}: /api/documents và allowed_prefixes không cùng quy tắc"
        assert client.get("/ext/probe/prefixes").status_code == 401
'''


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return workspace.git(cwd, *args, env=COMMITTER, check=check)


def patches() -> list[Path]:
    folder = ex.path("patches")
    found = sorted(folder.glob("*.patch")) if folder.is_dir() else []
    if not found:
        pytest.fail(f"Chưa có patch nào trong {folder} (tạo bằng git format-patch base -o {folder})")
    assert len(found) <= MAX_PATCHES, f"Tối đa {MAX_PATCHES} patch, có {len(found)}: gộp các commit sửa vặt lại"
    return found


def applied(tmp_path: Path) -> Path:
    dest = tmp_path / "ws" / "quillo"
    workspace.make_base(dest)
    for patch in patches():
        done = git(dest, "am", "--whitespace=nowarn", str(patch), check=False)
        if done.returncode != 0:
            git(dest, "am", "--abort", check=False)
            pytest.fail(f"{patch.name} không áp được lên quillo hiện tại bằng git am:\n{done.stdout[-1500:]}"
                        f"{done.stderr[-1500:]}")
    return dest


def run_pytest(cwd: Path, args: list[str]) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in {"SOLUTION", "PYTEST_ADDOPTS"}}
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT), env.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    try:
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE", *args],
                              cwd=cwd, env=env, capture_output=True, text=True, timeout=PYTEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        pytest.fail(f"pytest trong bản sao quillo chạy quá {PYTEST_TIMEOUT} s: {' '.join(args)[:200]}")


def authored_text(patch: Path) -> str:
    lines = patch.read_text(encoding="utf-8", errors="replace").splitlines()
    split = lines.index("---") if "---" in lines else len(lines)
    added = [line[1:] for line in lines[split:] if line.startswith("+") and not line.startswith("+++ ")]
    return "\n".join(lines[:split] + added)


def changed(dest: Path) -> list[str]:
    return git(dest, "diff", "--name-only", "base", "HEAD").stdout.split()


def require_docker() -> None:
    if not docker_ready():
        pytest.skip("Cần Docker đang chạy (test sản phẩm dựng Postgres/pgvector bằng testkit.DockerLab)")
    Exercise.require_image(release.IMAGES["db"])


def test_patch_applies_and_stays_generic(tmp_path):
    dest = applied(tmp_path)
    files = changed(dest)
    assert files, "Patch không đổi tệp nào"
    outside = [f for f in files if not ALLOWED.match(f) or "__pycache__" in f]
    assert not outside, f"Patch chỉ được sửa src/quillo/, tests/*.py và README.md; có thêm: {outside}"
    assert any(f.startswith("tests/") for f in files), "Patch phải có test trong tests/ chứng minh thay đổi"
    assert "README.md" in files, "Patch phải cập nhật README.md của quillo (mục Extension) cho API mới"
    text = "\n".join(authored_text(p) for p in patches()).lower()
    leaked = [w for w in CUSTOMER_WORDS if w in text]
    assert not leaked, f"Patch (kể cả commit message và tác giả) còn chi tiết của khách: {leaked}"
    log = git(dest, "log", "--format=%s%x1f%b%x1e", "base..HEAD").stdout
    for entry in filter(str.strip, log.split("\x1e")):
        subject, _, body = entry.strip().partition("\x1f")
        assert 0 < len(subject) <= 72, f"Dòng tiêu đề commit phải 1–72 ký tự: {subject!r}"
        assert not re.match(r"(?i)(wip\b|fixup!|squash!)", subject), f"Tiêu đề commit chưa nói gì: {subject!r}"
        assert len(body.split()) >= 30, f"Commit {subject!r}: phần thân phải giải thích vì sao (≥30 từ), có {len(body.split())}"


def test_allowed_prefixes_and_product_tests(tmp_path):
    require_docker()
    dest = applied(tmp_path)
    (dest / "tests" / "test_zz_hidden_allowed_prefixes.py").write_text(textwrap.dedent(HIDDEN), encoding="utf-8")
    hidden = run_pytest(dest, ["tests/test_zz_hidden_allowed_prefixes.py"])
    assert hidden.returncode == 0, f"Kiểm allowed_prefixes không đạt:\n{hidden.stdout[-3000:]}{hidden.stderr[-1000:]}"
    suite = run_pytest(dest, [*PRODUCT_TESTS, "--ignore=tests/test_zz_hidden_allowed_prefixes.py"])
    assert suite.returncode == 0, f"Test sản phẩm không còn xanh sau patch:\n{suite.stdout[-4000:]}{suite.stderr[-1000:]}"


def test_new_tests_fail_without_the_change(tmp_path):
    require_docker()
    dest = applied(tmp_path)
    files = [f for f in changed(dest) if f.startswith("tests/") and (dest / f).is_file()]
    tests = [f for f in files if f.startswith("tests/test_")]
    assert tests, "Patch phải thêm hoặc sửa ít nhất một tệp tests/test_*.py"
    base = tmp_path / "base" / "quillo"
    workspace.make_base(base)
    for name in files:
        (base / name).parent.mkdir(parents=True, exist_ok=True)
        (base / name).write_bytes((dest / name).read_bytes())
    before = run_pytest(base, tests)
    assert before.returncode == 1 and re.search(r"\d+ failed", before.stdout), \
        f"Test của patch phải hỏng trên quillo chưa sửa (không thì nó không chứng minh gì):\n{before.stdout[-2000:]}"
    after = run_pytest(dest, tests)
    assert after.returncode == 0, f"Test của patch phải đạt sau khi áp patch:\n{after.stdout[-2000:]}"
