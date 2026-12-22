"""Hạ tầng chấm bài Cloud của track FDE: kiểm IaC offline, lint IAM, quét secret, bảng chi phí, cổng credential, leftovers.

Mọi kiểm tĩnh chạy offline: `tofu` chạy trong sandbox của `testkit` với proxy hố đen, provider lấy từ mirror trên đĩa.
Test live chỉ chạy khi `require_cloud` thấy đủ ba điều kiện (`FDE_CLOUD_LIVE=1`, profile/project của lab, ngân sách
`FDE_CLOUD_BUDGET_USD` ≤ trần của lab); thiếu thì skip. Luật IAM, luật secret và cách cài: `setup/fde/CLOUD.md`.

    uv run python -m fdecloud mirror
    uv run python -m fdecloud leftovers aws [--run-id ID] [--region R]
    uv run python -m fdecloud leftovers gcp [--run-id ID] [--project P]
    uv run python -m fdecloud budget aws --profile P [--cap USD]
    uv run python -m fdecloud sweep aws --run-id ID [--region R] [--yes]
"""

from __future__ import annotations

import argparse
import fnmatch
import functools
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import warnings
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import pytest

import testkit

ROOT = Path(__file__).resolve().parent
PROVIDERS = {"hashicorp/aws": testkit.TOFU_AWS_PROVIDER, "hashicorp/google": "8.12.0", "hashicorp/azurerm": "5.16.0"}
GUIDE = "setup/fde/CLOUD.md"
COST_GUIDE = f"{GUIDE}#chi-phí-và-dọn-dẹp"
TOFU_INSTALL = "tracks/devops/modules/08-iac-provisioning/README.md#0-cài-đặt"
MIRROR_COMMAND = "uv run python -m fdecloud mirror"
DEAD_ENDPOINT = "http://127.0.0.1:9"
STATIC_TIMEOUT = 120
FETCH_TIMEOUT = 600
OUTPUT_LINES = 12
RUN_TAG = "fde-run"
AWS_SCAN_WORKERS = 8
AWS_CLIENT_LOCK = threading.Lock()
EXPIRES_TAG = "fde-expires"
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{2,63}")
SKIP_DIRS = frozenset({".git", ".terraform", "node_modules", ".venv"})
TOFU_TEST_SUFFIXES = (".tftest.hcl", ".tofutest.hcl")
TOFU_SUFFIXES = (".tf", ".tofu", *TOFU_TEST_SUFFIXES)
COPY_IGNORE = (".terraform", "*.tfstate", "*.tfstate.*", ".terraform.tfstate.lock.info")

IAM_RULES = {
    "action-star": 'Allow có `"Action": "*"` hay `"*:*"` là mọi hành động (admin), dù Resource là gì',
    "no-not": "không dùng `NotAction` hay `NotPrincipal`: chúng cấp mọi thứ trừ phần liệt kê",
    "principal-specific": "`Principal.AWS` phải là ARN account/role/user cụ thể (hoặc số account 12 chữ số), không `*`",
    "external-id": 'trust cho `Principal.AWS` phải có `Condition.StringEquals."sts:ExternalId"` khác rỗng',
    "passrole-star": "`iam:PassRole` không được trên `Resource: \"*\"`, ARN kết thúc `/*` hay `NotResource`: liệt kê đúng ARN role được chuyển",
    "kms-star": "không dùng `kms:*`: liệt kê đúng hành động KMS cần (vd. `kms:Decrypt`)",
    "service-star": "không Allow `s3:*`, `sts:*`, `iam:*` trên `Resource: \"*\"` hay `NotResource`: liệt kê đúng hành động và ARN",
    "principal-wildcard": "`Principal.Service` hay `Principal.Federated` không được là `*`",
}
IAM_WARNINGS = {
    "root-principal": ("trust cho cả account (`:root` hay số account) mà điều kiện chỉ có ExternalId: mọi danh tính có "
                       "`sts:AssumeRole` trong account đó đều vào được; trỏ đúng ARN role, hoặc thêm điều kiện "
                       "`aws:PrincipalArn`"),
}
SERVICE_STAR = ("s3:*", "sts:*", "iam:*")
ROOT_PRINCIPAL = re.compile(r"\d{12}|arn:aws:iam::\d{12}:root")
PRINCIPAL_ARN = re.compile(r"\d{12}|arn:aws:iam::\d{12}:(root|(role|user)/[\w+=,.@/-]+)")

SCAN_SUFFIXES = (".tf", ".tofu", ".hcl", ".tfvars", ".tfvars.example", ".json", ".sh", ".md", ".yaml", ".yml")
SECRET_PATTERNS = {
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "aws-session-key": re.compile(r"\bASIA[0-9A-Z]{16}\b"),
    "aws-secret-key": re.compile(r"(?i)aws_secret_access_key[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9/+=]{40})(?![A-Za-z0-9/+=])"),
    "private-key-block": re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"),
    "gcp-private-key": re.compile(r"\"private_key\"\s*:\s*\"([^\"]{16,})\""),
    "client-secret": re.compile(r"(?i)(?<![A-Za-z0-9])client_secret[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9~._\-+/=]{16,})"),
    "secret-key": re.compile(r"(?i)(?<![A-Za-z0-9])secret_key[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9~._\-+/=]{16,})"),
}
SECRET_HINTS = {
    "aws-access-key": "access key AWS dài hạn (AKIA…): dùng profile SSO, không ghi key vào tệp",
    "aws-session-key": "access key AWS tạm (ASIA…): credential phiên không được nằm trong tệp",
    "aws-secret-key": "`aws_secret_access_key` có giá trị thật: dùng profile, không ghi key vào tệp",
    "private-key-block": "khối private key (`-----BEGIN … PRIVATE KEY-----`, kể cả PGP)",
    "gcp-private-key": '`"private_key"` của key JSON service account: dùng ADC hoặc impersonation, không commit key',
    "client-secret": "`client_secret` (kể cả `ARM_CLIENT_SECRET`) có giá trị thật: lấy từ biến môi trường hay secret manager",
    "secret-key": "`secret_key` có giá trị thật: lấy từ biến môi trường hay secret manager",
    "secret-argv": "secret truyền qua `-var` trên dòng lệnh lộ trong `ps` và lịch sử shell: dùng `TF_VAR_<tên>`",
    "secret-file": "tệp chứa credential (`.env`, `*.pem`, `*.key`, `credentials`) không được nằm trong cây bài",
    "unsensitive-output": "output mang secret (password/secret/token/private key) thiếu `sensitive = true`",
    "tfstate": "tệp state OpenTofu/Terraform chứa secret dạng rõ: không để trong cây bài, chặn bằng .gitignore",
    "gitignore": ".gitignore phải chặn `*.tfstate*` và `*.tfvars` (cho phép `*.tfvars.example`)",
}
REFERENCE = re.compile(r"(var|local|data|module|each|self)\.")
RESOURCE_REFERENCE = re.compile(r"[a-z][a-z0-9]*_[a-z0-9_]+\.[A-Za-z_][A-Za-z0-9_-]*(?:\[[^\]]+\])?\.[a-z_][a-z0-9_]*")
SECRET_ARGV = re.compile(
    r"(?i)-var(?:\s+|=)[\"']?[A-Za-z0-9_]*(?:(?:secret|private|access)_key|api_?key|password|passwd|token|secret)[A-Za-z0-9_]*\s*="
)
SECRET_FILE_SUFFIXES = (".pem", ".key")
SECRET_FILE_NAMES = frozenset({".env", "credentials"})
PLAIN_ATTRIBUTES = frozenset({"arn", "id", "name"})
PLAIN_SUFFIXES = ("_arn", "_id", "_name")
OUTPUT_BLOCK = re.compile(r'^output\s+"([^"]+)"\s*\{(.*?)^\}', re.M | re.S)
OUTPUT_VALUE = re.compile(r"^\s*value\s*=\s*([^\n]+)", re.M)
SECRET_WORD = re.compile(r"(?i)password|secret|private_key|token|access_key")
SENSITIVE = re.compile(r"^\s*sensitive\s*=\s*true\b", re.M)
GITIGNORE_SAMPLES = ("terraform.tfstate", "terraform.tfstate.backup", "prod.tfvars")

COST_COLUMNS = ("Tài nguyên", "Đơn giá", "Thời gian", "Thành tiền")
MIN_COST_ROWS = 3
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
PRICE_DATE = re.compile(r"(?i)ngày lấy giá\W*(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})")
PRICE_SOURCE = re.compile(r"(?im)^.*nguồn.*https?://\S+")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)

PROFILE_VARS = {
    "aws": ("FDE_AWS_VENDOR_PROFILE", "FDE_AWS_REGION"),
    "gcp": ("FDE_GCP_PROJECT",),
    "azure": ("FDE_AZURE_SUBSCRIPTION",),
}
INSTANCE_STATES = ["pending", "running", "stopping", "stopped", "shutting-down"]
VOLUME_STATES = ["creating", "available", "in-use", "error"]
NAT_STATES = ["pending", "available"]
ENDPOINT_STATES = ["pendingAcceptance", "pending", "available"]
SPOT_STATES = ["open", "active"]
ELB_TAG_BATCH = 20
SWEEP_ORDER = ("spot-request", "instance", "load-balancer", "classic-load-balancer", "nat-gateway", "vpc-endpoint",
               "elastic-ip", "volume", "snapshot")
BUDGET_ARN = ":budgets::"
GCP_BILLABLE = ("compute.googleapis.com/Instance", "compute.googleapis.com/Disk", "compute.googleapis.com/Snapshot",
                "compute.googleapis.com/Address", "compute.googleapis.com/Router", "compute.googleapis.com/ForwardingRule",
                "compute.googleapis.com/GlobalAddress", "compute.googleapis.com/GlobalForwardingRule",
                "compute.googleapis.com/Image", "compute.googleapis.com/MachineImage", "storage.googleapis.com/Bucket")
GCP_NOT_LEFTOVER = ("monitoring.googleapis.com/NotificationChannel",)
GCP_ASSET_LAG = 600
GCP_POLL = 30
DESTROY_GRACE = 600
GCP_TIMEOUT = 120
LIVE_TIMEOUT = 3600
AWS_PROFILES = (("vendor", "FDE_AWS_VENDOR_PROFILE"), ("customer", "FDE_AWS_CUSTOMER_PROFILE"))
DEFAULT_PROFILE_REASON = ("profile `default` thường mang credential dài hạn hay credential chung của máy; dùng profile "
                          "SSO riêng của lab để chi phí và quyền chỉ rơi vào đúng tài khoản lab")


def mirror_dir() -> Path:
    return ROOT / "data" / "raw" / "fde-tofu-plugins"


def _provider_dir(source: str) -> Path:
    base = testkit.tofu_plugin_dir() if source == "hashicorp/aws" else mirror_dir()
    return base / testkit.TOFU_REGISTRY / source / PROVIDERS[source] / testkit._tofu_platform()


def provider_present(source: str) -> bool:
    return any(_provider_dir(source).glob("terraform-provider-*"))


def mirror() -> list[Path]:
    """Tải một lần các provider ghim: `hashicorp/aws` vào mirror của testkit (dùng chung với track DevOps), google và
    azurerm vào `mirror_dir()`. Chạy `tofu init` trong sandbox với cấu hình do fdecloud viết, không dùng HCL của bài."""
    if not provider_present("hashicorp/aws"):
        testkit.tofu_fetch_providers()
    extra = {source: version for source, version in PROVIDERS.items() if source != "hashicorp/aws" and not provider_present(source)}
    if extra:
        target = mirror_dir()
        target.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="fde-tofu-fetch-"))
        try:
            work, home = root / "work", root / "home"
            work.mkdir()
            home.mkdir()
            lines = [f'    {source.split("/")[1]} = {{ source = "{source}", version = "= {version}" }}' for source, version in extra.items()]
            (work / "main.tf").write_text("terraform {\n  required_providers {\n" + "\n".join(lines) + "\n  }\n}\n", encoding="utf-8")
            env = testkit.tofu_env(home, prefix="fde-mirror", endpoint=DEAD_ENDPOINT, fetch=True)
            config = home / "fde-fetch.tfrc"
            config.write_text(f'disable_checkpoint = true\nplugin_cache_dir = "{target}"\n', encoding="utf-8")
            env["TF_CLI_CONFIG_FILE"] = str(config)
            env["TF_PLUGIN_CACHE_DIR"] = str(target)
            result = testkit.run_sandboxed(["tofu", "init", "-backend=false", "-input=false", "-no-color"],
                                           writable=[root, target], cwd=work, env=env, timeout=FETCH_TIMEOUT)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        missing = [source for source in extra if not provider_present(source)]
        if result.returncode != 0 or missing:
            pytest.fail(f"Tải provider {missing or list(extra)} vào {target} lỗi (mã {result.returncode}):\n"
                        f"{_short(result.stdout + result.stderr)}")
    return [_provider_dir(source) for source in PROVIDERS]


def _short(output: str) -> str:
    lines = [line.rstrip() for line in output.splitlines() if line.strip()]
    return "\n".join(f"    {line}" for line in lines[-OUTPUT_LINES:])


def _walk(root: Path):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(name for name in dirs if name not in SKIP_DIRS)
        for name in sorted(files):
            path = Path(folder) / name
            if path.is_file() and not path.is_symlink():
                yield path


def _symlink_problems(src: Path) -> list[str]:
    root = src.resolve()
    problems = []
    for folder, dirs, files in os.walk(src):
        for name in sorted(dirs + files):
            path = Path(folder) / name
            if path.is_symlink():
                target = path.resolve()
                if target != root and root not in target.parents:
                    problems.append(f"{path.relative_to(src)}: symlink trỏ ra ngoài thư mục bài ({os.readlink(path)}) bị "
                                    "từ chối: kiểm tĩnh chỉ đọc tệp nằm trong bài")
    return problems


@functools.cache
def network_namespace_ready() -> bool:
    """`unshare -rn` (user + network namespace, không cần root) chạy được quanh sandbox bwrap trên máy này không."""
    if not shutil.which("unshare"):
        return False
    probe = Path(tempfile.mkdtemp(prefix="fde-netns-"))
    try:
        argv = ["unshare", "-rn", *testkit.sandbox_command(["true"], writable=[probe], cwd=probe, env={})]
        return subprocess.run(argv, capture_output=True, timeout=30, env={}).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False
    finally:
        shutil.rmtree(probe, ignore_errors=True)


def _needed_providers(src: Path) -> list[str]:
    found = set()
    for path in _walk(src):
        if not path.name.endswith(TOFU_SUFFIXES):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found.update(re.findall(r'source\s*=\s*"(?:registry\.(?:opentofu\.org|terraform\.io)/)?hashicorp/(aws|google|azurerm)"', text))
        found.update(re.findall(r'\b(?:provider|mock_provider)\s+"(aws|google|azurerm)"', text))
        found.update(re.findall(r'\b(?:resource|data)\s+"(aws|google|azurerm)_', text))
    return sorted(f"hashicorp/{name}" for name in found)


def _static_config(home: Path) -> Path:
    config = home / "fde-static.tfrc"
    aws = f"{testkit.TOFU_REGISTRY}/hashicorp/aws"
    others = ", ".join(f'"{testkit.TOFU_REGISTRY}/{source}"' for source in PROVIDERS if source != "hashicorp/aws")
    config.write_text(
        "disable_checkpoint = true\nprovider_installation {\n"
        f'  filesystem_mirror {{\n    path    = "{testkit.tofu_plugin_dir()}"\n    include = ["{aws}"]\n  }}\n'
        f'  filesystem_mirror {{\n    path    = "{mirror_dir()}"\n    include = [{others}]\n  }}\n}}\n',
        encoding="utf-8")
    return config


def _validate_problems(output: str) -> list[str]:
    try:
        diagnostics = json.loads(output).get("diagnostics", [])
    except ValueError:
        return [f"validate:\n{_short(output)}"]
    problems = []
    for item in diagnostics:
        if item.get("severity") != "error":
            continue
        span = item.get("range") or {}
        where = f"{span.get('filename')}:{span.get('start', {}).get('line')}: " if span else ""
        problems.append(f"validate: {where}{item.get('summary', '')}: {item.get('detail', '')[:300]}".rstrip(": "))
    return problems


def static_check(src: Path, *, tests: bool = True) -> list[str]:
    """Kiểm tĩnh cấu hình OpenTofu ở `src`, offline: `fmt -check -recursive`, `init -backend=false` từ mirror,
    `validate`, rồi `tofu test` khi có `*.tftest.hcl` (mọi tệp test phải có `mock_provider` cho từng provider bài dùng).
    Trả danh sách lỗi rút gọn.

    Symlink trỏ ra ngoài `src` bị từ chối; bản chép ở thư mục tạm giữ symlink nguyên dạng (không đi theo). Mọi lệnh chạy
    trong sandbox bwrap của testkit, env `testkit.tofu_env` với endpoint chết và proxy hố đen; khi `unshare -rn` dùng
    được (`network_namespace_ready()`), sandbox còn nằm trong network namespace riêng không có mạng. Thiếu `tofu` thì
    skip kèm link cài; thiếu sandbox thì skip; thiếu provider trong mirror thì skip kèm lệnh
    `uv run python -m fdecloud mirror`.
    """
    src = Path(src)
    if not shutil.which("tofu"):
        pytest.skip(f"Chưa cài tofu: cài theo {TOFU_INSTALL} (xem {GUIDE})")
    testkit.Exercise.require_tool("tofu", testkit.TOFU_MIN_VERSION)
    problems = _symlink_problems(src) or testkit.tofu_config_problems(src)
    if problems:
        return problems
    needed = _needed_providers(src)
    missing = [source for source in needed if not provider_present(source)]
    if missing:
        pytest.skip(f"Provider {', '.join(missing)} chưa có trong mirror: chạy `{MIRROR_COMMAND}` một lần (cần mạng), "
                    "sau đó kiểm tĩnh chạy offline")
    test_files = [path for path in _walk(src) if path.name.endswith(TOFU_TEST_SUFFIXES)]
    root = Path(tempfile.mkdtemp(prefix="fde-static-"))
    try:
        work, home = root / "work", root / "home"
        shutil.copytree(src, work, symlinks=True, ignore=shutil.ignore_patterns(*COPY_IGNORE))
        home.mkdir()
        env = testkit.tofu_env(home, prefix="fde-static", endpoint=DEAD_ENDPOINT)
        env["TF_CLI_CONFIG_FILE"] = str(_static_config(home))
        readonly = [path for path in (testkit.tofu_plugin_dir(), mirror_dir()) if path.is_dir()]
        isolate = ["unshare", "-rn"] if network_namespace_ready() else []

        def tofu(*args: str) -> subprocess.CompletedProcess | None:
            argv = testkit.sandbox_command(["tofu", *args], writable=[work, home], readonly=readonly, cwd=work, env=env)
            try:
                return subprocess.run([*isolate, *argv], capture_output=True, text=True, timeout=STATIC_TIMEOUT, env={})
            except subprocess.TimeoutExpired:
                problems.append(f"{args[0]}: `tofu {' '.join(args)}` chạy quá {STATIC_TIMEOUT} s")
                return None

        result = tofu("fmt", "-check", "-recursive", "-no-color")
        if result is not None and result.returncode != 0:
            files = [line.strip() for line in result.stdout.splitlines() if line.strip()]
            problems.append(f"fmt: chưa chạy `tofu fmt`: {', '.join(files)}" if files else f"fmt:\n{_short(result.stderr)}")
        result = tofu("init", "-backend=false", "-input=false", "-no-color")
        if result is None or result.returncode != 0:
            if result is not None:
                problems.append(f"init:\n{_short(result.stdout + result.stderr)}")
            return problems
        result = tofu("validate", "-json", "-no-color")
        if result is None:
            return problems
        if result.returncode != 0:
            problems.extend(_validate_problems(result.stdout) or [f"validate:\n{_short(result.stdout + result.stderr)}"])
            return problems
        if tests and test_files:
            names = [source.split("/")[1] for source in needed]
            unmocked = {path: [name for name in names if not re.search(rf'^\s*mock_provider\s+"{name}"',
                                                                      path.read_text(encoding="utf-8"), re.M)]
                        for path in test_files}
            unmocked = {path: names for path, names in unmocked.items() if names}
            if unmocked:
                problems.extend(f"test: {path.relative_to(src)} thiếu `mock_provider` cho {', '.join(names)}: test offline "
                                "không được gọi provider thật" for path, names in unmocked.items())
            else:
                result = tofu("test", "-no-color")
                if result is not None and result.returncode != 0:
                    problems.append(f"test:\n{_short(result.stdout + result.stderr)}")
        return problems
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _list(value) -> list:
    if value is None:
        return []
    return [value] if isinstance(value, (str, dict)) else list(value)


def _statements(policy: dict) -> list[dict]:
    return _list(policy.get("Statement"))


def _pattern(text: str, *, fold: bool) -> re.Pattern:
    return re.compile(re.escape(text).replace(r"\*", ".*").replace(r"\?", "."), re.I if fold else 0)


def _matches(patterns: list[str], value: str, *, fold: bool) -> bool:
    return any(_pattern(pattern, fold=fold).fullmatch(value) for pattern in patterns)


def _external_id(statement: dict) -> bool:
    equals = (statement.get("Condition") or {}).get("StringEquals") or {}
    values = [item for key, value in equals.items() if key.lower() == "sts:externalid" for item in _list(value)]
    return bool(values) and all(isinstance(item, str) and item.strip() for item in values)


def iam_problems(policy: dict, *, kind: str) -> list[str]:
    """Lint một policy IAM theo luật công bố trong `setup/fde/CLOUD.md`; mỗi lỗi nêu statement và mã luật `[…]`."""
    if kind not in ("trust", "permission"):
        raise ValueError(f"kind phải là 'trust' hoặc 'permission', không phải {kind!r}")
    problems = []
    for index, statement in enumerate(_statements(policy), 1):
        where = f"Statement {index}" + (f" ({statement['Sid']})" if statement.get("Sid") else "")

        def add(rule: str, detail: str = "") -> None:
            problems.append(f"{where}: [{rule}] {IAM_RULES[rule]}{detail}")

        for key in ("NotAction", "NotPrincipal"):
            if key in statement:
                add("no-not", f" (có `{key}`)")
        if statement.get("Effect") != "Allow":
            continue
        actions = [str(action).lower() for action in _list(statement.get("Action"))]
        resources = _list(statement.get("Resource"))
        broad = "NotResource" in statement or any(resource == "*" or str(resource).endswith("/*") for resource in resources)
        if {"*", "*:*"} & set(actions):
            add("action-star")
        elif broad and any(_pattern(action, fold=True).fullmatch("iam:passrole") for action in actions):
            add("passrole-star")
        if "kms:*" in actions:
            add("kms-star")
        star = "NotResource" in statement or "*" in resources
        wide = sorted(set(actions) & set(SERVICE_STAR))
        if star and wide:
            add("service-star", f" (có {wide})")
        if kind != "trust" or "NotPrincipal" in statement:
            continue
        principal = statement.get("Principal")
        if not isinstance(principal, dict):
            add("principal-specific", f" (đang là {principal!r})")
            continue
        wild = [key for key in ("Service", "Federated") if "*" in [str(item) for item in _list(principal.get(key))]]
        if wild:
            add("principal-wildcard", f" (ở {wild})")
        aws = _list(principal.get("AWS"))
        bad = [item for item in aws if not (isinstance(item, str) and PRINCIPAL_ARN.fullmatch(item))]
        if bad:
            add("principal-specific", f" (sai: {bad})")
        if aws and not _external_id(statement):
            add("external-id")
    return problems


def iam_warnings(policy: dict) -> list[str]:
    """Cảnh báo (không chặn) cho trust policy, luật `IAM_WARNINGS` trong `setup/fde/CLOUD.md`."""
    warned = []
    for index, statement in enumerate(_statements(policy), 1):
        if statement.get("Effect") != "Allow" or not isinstance(statement.get("Principal"), dict):
            continue
        roots = [item for item in _list(statement["Principal"].get("AWS"))
                 if isinstance(item, str) and ROOT_PRINCIPAL.fullmatch(item)]
        condition = statement.get("Condition") or {}
        keys = {key.lower() for block in condition.values() if isinstance(block, dict) for key in block}
        if roots and keys <= {"sts:externalid"}:
            where = f"Statement {index}" + (f" ({statement['Sid']})" if statement.get("Sid") else "")
            warned.append(f"{where}: [root-principal] {IAM_WARNINGS['root-principal']}")
    return warned


def _applies(statement: dict, action: str, resource: str) -> bool:
    if "Condition" in statement:
        raise ValueError("allowed() là bộ đánh giá tập con: không hỗ trợ Condition (xem luật trong setup/fde/CLOUD.md)")
    if any("${" in str(item) for key in ("Action", "NotAction", "Resource", "NotResource") for item in _list(statement.get(key))):
        raise ValueError("allowed() là bộ đánh giá tập con: không hỗ trợ biến policy `${...}` (xem luật trong setup/fde/CLOUD.md)")
    if "NotAction" in statement:
        action_ok = not _matches(_list(statement["NotAction"]), action, fold=True)
    else:
        action_ok = _matches(_list(statement.get("Action")), action, fold=True)
    if "NotResource" in statement:
        resource_ok = not _matches(_list(statement["NotResource"]), resource, fold=False)
    else:
        resource_ok = _matches(_list(statement.get("Resource")), resource, fold=False)
    return action_ok and resource_ok


def _decide(policies: list[dict], action: str, resource: str) -> bool:
    allow = False
    for policy in policies:
        for statement in _statements(policy):
            if _applies(statement, action, resource):
                if statement.get("Effect") == "Deny":
                    return False
                allow = allow or statement.get("Effect") == "Allow"
    return allow


def allowed(policies: list[dict], action: str, resource: str, *, boundary: dict | None = None) -> bool:
    """Bộ đánh giá tập con của IAM: cần một Allow khớp, Deny khớp ở đâu cũng thắng; có `boundary` thì boundary cũng
    phải cho phép (giao). Action không phân biệt hoa thường, Resource có; wildcard `*` và `?`; hỗ trợ `NotAction`,
    `NotResource`; statement có `Condition` hay biến policy `${...}` thì ValueError."""
    return _decide(policies, action, resource) and (boundary is None or _decide([boundary], action, resource))


def _line(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _ignored(patterns: list[str], name: str) -> bool:
    ignored = False
    for raw in patterns:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        negate = line.startswith("!")
        pattern = line[1:] if negate else line
        pattern = pattern.lstrip("/").removeprefix("**/")
        if not pattern.endswith("/") and fnmatch.fnmatchcase(name, pattern):
            ignored = not negate
    return ignored


def _resource_reference(text: str, match) -> bool:
    if not match.lastindex:
        return False
    ref = RESOURCE_REFERENCE.match(text, match.start(match.lastindex))
    return bool(ref) and (ref.end() == len(text) or not re.match(r"[\w\[.]", text[ref.end()]))


def _secret_hits(text: str) -> list[tuple[int, str]]:
    hits = []
    for kind, pattern in SECRET_PATTERNS.items():
        for match in pattern.finditer(text):
            value = match.group(match.lastindex or 0)
            if "EXAMPLE" in match.group(0) or REFERENCE.match(value) or _resource_reference(text, match):
                continue
            hits.append((_line(text, match.start()), kind))
    return hits


def _secret_file(name: str) -> bool:
    return (name in SECRET_FILE_NAMES or name.endswith(SECRET_FILE_SUFFIXES)
            or (name.startswith(".env.") and not name.endswith(".example")))


def _output_hits(text: str) -> list[tuple[int, str]]:
    hits = []
    for match in OUTPUT_BLOCK.finditer(text):
        name, body = match.group(1), match.group(2)
        value = OUTPUT_VALUE.search(body)
        attribute = value.group(1).strip().rsplit(".", 1)[-1] if value else ""
        if attribute in PLAIN_ATTRIBUTES or name.endswith(PLAIN_SUFFIXES):
            continue
        if SECRET_WORD.search(f"{name} {attribute}") and not SENSITIVE.search(body):
            hits.append((_line(text, match.start()), "unsensitive-output"))
    return hits


def secret_problems(tree: Path) -> list[str]:
    """Quét `tree` tìm secret trong `.tf`, `.tfvars`, `.json`, `.sh`, `.md`, `.yaml`… và tệp `*.tfstate*`; kiểm
    `.gitignore` chặn state và tfvars. Mỗi lỗi dạng `tệp:dòng: [loại] gợi ý`, không bao giờ in giá trị secret. Giá trị
    có chữ `EXAMPLE` (quy ước ví dụ của AWS), tham chiếu `var.`/`local.`… và tham chiếu thuộc tính tài nguyên
    `<loại>.<tên>.<thuộc tính>` (vd. `azuread_application_password.app.value`) không tính."""
    tree = Path(tree)
    problems = []
    for path in _walk(tree):
        rel = path.relative_to(tree)
        if ".tfstate" in path.name:
            problems.append(f"{rel}: [tfstate] {SECRET_HINTS['tfstate']}")
            continue
        if _secret_file(path.name):
            problems.append(f"{rel}: [secret-file] {SECRET_HINTS['secret-file']}")
            continue
        if not path.name.endswith(SCAN_SUFFIXES):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _secret_hits(text) + (_output_hits(text) if path.name.endswith((".tf", ".tofu")) else [])
        if path.name.endswith(".sh"):
            hits += [(_line(text, match.start()), "secret-argv") for match in SECRET_ARGV.finditer(text)]
        problems.extend(f"{rel}:{line}: [{kind}] {SECRET_HINTS[kind]}" for line, kind in sorted(hits))
    gitignore = tree / ".gitignore"
    if not gitignore.is_file():
        problems.append(f".gitignore: [gitignore] thiếu tệp; {SECRET_HINTS['gitignore']}")
    else:
        patterns = gitignore.read_text(encoding="utf-8").splitlines()
        problems.extend(f".gitignore: [gitignore] không chặn `{name}`; {SECRET_HINTS['gitignore']}"
                        for name in GITIGNORE_SAMPLES if not _ignored(patterns, name))
    return problems


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _plain(cell: str) -> str:
    return cell.replace("*", "").replace("`", "").strip()


def _usd(cell: str) -> float | None:
    match = NUMBER.search(cell.replace("\u00a0", ""))
    return float(match.group(0).replace(",", ".")) if match else None


def _cleanup_section(text: str) -> str | None:
    headings = list(HEADING.finditer(text))
    for index, heading in enumerate(headings):
        if "dọn dẹp" in heading.group(2).casefold():
            level = len(heading.group(1))
            end = next((h.start() for h in headings[index + 1:] if len(h.group(1)) <= level), len(text))
            return text[heading.end():end]
    return None


def cost_problems(cost_md: Path, *, cap_usd: float) -> list[str]:
    """Kiểm bảng chi phí `COST.md` theo mẫu trong `setup/fde/CLOUD.md`: cột `Tài nguyên | Đơn giá | Thời gian |
    Thành tiền`, ≥3 dòng tài nguyên, dòng `Tổng` bằng tổng các dòng và ≤ `cap_usd`, có ngày lấy giá và nguồn (URL),
    có mục `Dọn dẹp` chứa `tofu destroy` và `leftovers`."""
    path = Path(cost_md)
    if not path.is_file():
        return [f"{path}: thiếu bảng chi phí COST.md"]
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    problems = []
    header = next((i for i, line in enumerate(lines) if line.strip().startswith("|")
                   and all(column in map(_plain, _cells(line)) for column in COST_COLUMNS)), None)
    if header is None:
        problems.append(f"{path.name}: thiếu cột của bảng chi phí: cần `{' | '.join(COST_COLUMNS)}`")
    else:
        column = [_plain(cell) for cell in _cells(lines[header])].index("Thành tiền")
        rows = []
        for line in lines[header + 2:]:
            if not line.strip().startswith("|"):
                break
            rows.append(_cells(line))
        totals = [row for row in rows if _plain(row[0]).casefold() == "tổng"]
        data = [row for row in rows if row not in totals]
        if len(data) < MIN_COST_ROWS:
            problems.append(f"{path.name}: bảng cần ≥{MIN_COST_ROWS} dòng tài nguyên (đang có {len(data)})")
        amounts = [_usd(row[column]) if column < len(row) else None for row in data]
        if None in amounts:
            problems.append(f"{path.name}: có dòng không đọc được số ở cột `Thành tiền`")
        if not totals:
            problems.append(f"{path.name}: thiếu dòng Tổng (ô đầu là `Tổng`, cột `Thành tiền` là tổng USD)")
        else:
            total = _usd(totals[0][column]) if column < len(totals[0]) else None
            if total is None:
                problems.append(f"{path.name}: dòng Tổng không có số ở cột `Thành tiền`")
            else:
                if total > cap_usd:
                    problems.append(f"{path.name}: Tổng {total:g} USD vượt trần {cap_usd:g} USD của lab")
                if None not in amounts and abs(sum(amounts) - total) > max(0.01, 0.005 * len(amounts)):
                    problems.append(f"{path.name}: Tổng {total:g} USD không khớp tổng các dòng {sum(amounts):.4g} USD")
    if not PRICE_DATE.search(text):
        problems.append(f"{path.name}: thiếu ngày lấy giá (dòng `Ngày lấy giá: YYYY-MM-DD`)")
    if not PRICE_SOURCE.search(text):
        problems.append(f"{path.name}: thiếu nguồn giá (dòng có `Nguồn:` kèm URL trang giá)")
    section = _cleanup_section(text)
    if section is None:
        problems.append(f"{path.name}: thiếu mục `## Dọn dẹp` (lệnh `tofu destroy` rồi `fdecloud leftovers`)")
    else:
        for needle in ("tofu destroy", "leftovers"):
            if needle not in section:
                problems.append(f"{path.name}: mục Dọn dẹp thiếu `{needle}`")
    return problems


@dataclass(frozen=True)
class CloudEnv:
    provider: str
    env: dict[str, str]
    run_id: str
    tags: dict[str, str]
    cap_usd: float


ENV_FILE = ROOT / "setup" / ".env"
LIVE_LINE = re.compile(r"^\s*(?:export\s+)?FDE_CLOUD_LIVE\s*=", re.M)


def _env_file_sets_live() -> bool:
    """`setup/.env` (testkit nạp vào os.environ) có dòng `FDE_CLOUD_LIVE=` đang bật: không tin cờ đó."""
    try:
        return bool(LIVE_LINE.search(ENV_FILE.read_text(encoding="utf-8")))
    except OSError:
        return False


GCP_IDENTITY_VARS = ("FDE_GCP_IMPERSONATE_SA", "FDE_GCP_CREDENTIALS_FILE")


def _credential_type(path: str) -> str | None:
    try:
        data = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data.get("type") if isinstance(data, dict) else None


def _gcp_identity_env(source) -> dict[str, str]:
    """Danh tính GCP của lab, ưu tiên impersonate. `FDE_GCP_IMPERSONATE_SA`: OpenTofu (`GOOGLE_IMPERSONATE_SERVICE_ACCOUNT`)
    và `gcloud` (`CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT`) đều mượn service account đó bằng đăng nhập của chính bạn,
    không cần key JSON. `FDE_GCP_CREDENTIALS_FILE`: ADC cho OpenTofu (`GOOGLE_APPLICATION_CREDENTIALS`); chỉ khi tệp là
    key service account (`"type": "service_account"`) mới đặt `CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE` cho `gcloud`, vì
    tài liệu của gcloud mô tả thuộc tính đó cho key service account; tệp ADC người dùng (`authorized_user`) thì `gcloud`
    dùng phiên `gcloud auth login` của bạn."""
    env = {}
    target = source.get("FDE_GCP_IMPERSONATE_SA", "").strip()
    credentials = source.get("FDE_GCP_CREDENTIALS_FILE", "").strip()
    if credentials:
        env["GOOGLE_APPLICATION_CREDENTIALS"] = credentials
        if _credential_type(credentials) == "service_account":
            env["CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE"] = credentials
    if target:
        env["GOOGLE_IMPERSONATE_SERVICE_ACCOUNT"] = target
        env["CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT"] = target
    return env


def _budget() -> float | None:
    try:
        value = float(os.environ.get("FDE_CLOUD_BUDGET_USD", ""))
    except ValueError:
        return None
    return value if math.isfinite(value) and value > 0 else None


def require_cloud(provider: str, *, cap_usd: float, customer: bool = False) -> CloudEnv:
    """Cổng của test live: skip trừ khi có đủ `FDE_CLOUD_LIVE=1`, biến profile/project của `provider` và
    `FDE_CLOUD_BUDGET_USD` ≤ `cap_usd`. `customer=True` (chỉ AWS, lab hai account như C1) đòi thêm
    `FDE_AWS_CUSTOMER_PROFILE`. `CloudEnv.env` dựng từ đầu (PATH, HOME, LANG và đúng profile/project đã khai),
    không mang `AWS_*`, `GOOGLE_*`, `ARM_*`, `AZURE_*` nào của môi trường; `run_id` mới mỗi lần, `tags` gồm
    `fde-run` và `fde-expires` (ngày mai)."""
    if provider not in PROFILE_VARS:
        raise ValueError(f"provider phải là một trong {sorted(PROFILE_VARS)}, không phải {provider!r}")
    if customer and provider != "aws":
        raise ValueError("customer=True chỉ dùng với provider 'aws' (FDE_AWS_CUSTOMER_PROFILE)")
    missing = [] if os.environ.get("FDE_CLOUD_LIVE") == "1" else ["FDE_CLOUD_LIVE=1"]
    if _env_file_sets_live():
        missing = [f"FDE_CLOUD_LIVE=1 trong môi trường của shell (xoá dòng FDE_CLOUD_LIVE khỏi {ENV_FILE}: cờ có phí "
                   "chỉ bật cho từng lần chạy, không nằm trong tệp)"]
    required = [*PROFILE_VARS[provider], *(["FDE_AWS_CUSTOMER_PROFILE"] if customer else [])]
    missing += [name for name in required if not os.environ.get(name, "").strip()]
    if provider == "gcp" and not any(os.environ.get(name, "").strip() for name in GCP_IDENTITY_VARS):
        missing.append(" hoặc ".join(GCP_IDENTITY_VARS))
    if provider == "aws":
        missing += [f"{name} khác `default` ({DEFAULT_PROFILE_REASON})" for _label, name in AWS_PROFILES
                    if os.environ.get(name, "").strip().lower() == "default"]
    budget = _budget()
    if budget is None or budget > cap_usd:
        missing.append(f"FDE_CLOUD_BUDGET_USD (số USD dương ≤ {cap_usd:g} USD, trần của lab)")
    if missing:
        pytest.skip(f"Bỏ qua là bình thường, không cần cloud để hoàn thành bài. Test live (có phí) chỉ chạy khi đủ ba điều kiện; còn thiếu: {', '.join(missing)}. "
                    f'Đọc mục "Chi phí và dọn dẹp" ({COST_GUIDE}) trước khi bật.')
    value = {name: os.environ[name].strip() for name in PROFILE_VARS[provider]}
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", str(Path.home())),
           "LANG": "C.UTF-8"}
    if provider == "aws":
        region = value["FDE_AWS_REGION"]
        env.update({"AWS_PROFILE": value["FDE_AWS_VENDOR_PROFILE"], "AWS_REGION": region, "AWS_DEFAULT_REGION": region,
                    "AWS_EC2_METADATA_DISABLED": "true", "AWS_SDK_LOAD_CONFIG": "1"})
        customer = os.environ.get("FDE_AWS_CUSTOMER_PROFILE", "").strip()
        if customer:
            env["FDE_AWS_CUSTOMER_PROFILE"] = customer
    elif provider == "gcp":
        project = value["FDE_GCP_PROJECT"]
        env.update({"GOOGLE_CLOUD_PROJECT": project, "CLOUDSDK_CORE_PROJECT": project, **_gcp_identity_env(os.environ)})
    else:
        env["ARM_SUBSCRIPTION_ID"] = value["FDE_AZURE_SUBSCRIPTION"]
    run_id = uuid.uuid4().hex[:12]
    tags = {RUN_TAG: run_id, EXPIRES_TAG: (date.today() + timedelta(days=1)).isoformat()}
    return CloudEnv(provider, env, run_id, tags, cap_usd)


class Interrupted(BaseException):
    """SIGTERM hay SIGHUP trong lúc `live_stack` chạy: raise để khối `finally` vẫn destroy."""


def _run_group(argv: list[str], *, cwd: Path, env: dict[str, str], timeout: float) -> subprocess.CompletedProcess:
    """Chạy `argv` trong process group riêng. Ctrl-C (hay `Interrupted`) và quá `timeout`: gửi SIGINT cho cả group rồi
    chờ tới khi tiến trình tự thoát (OpenTofu nhả state lock và ghi state khi nhận SIGINT), không giết sớm. Quá giờ thì
    raise `subprocess.TimeoutExpired` sau khi tiến trình đã thoát."""
    process = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGINT)
        stdout, stderr = process.communicate()
        raise subprocess.TimeoutExpired(argv, timeout, output=stdout, stderr=stderr) from None
    except BaseException:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGINT)
        while True:
            try:
                process.communicate()
                break
            except (KeyboardInterrupt, Interrupted):
                continue
        raise
    return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)


class LiveStack:
    """Một cấu hình OpenTofu apply thật bằng credential của `CloudEnv`. Chỉ dùng qua `live_stack`."""

    def __init__(self, workdir: Path, env: dict[str, str], timeout: float):
        self.workdir, self.env, self.timeout = workdir, env, timeout

    def run(self, *args: str, check: bool = True, timeout: float | None = None) -> subprocess.CompletedProcess:
        result = _run_group(["tofu", *args], cwd=self.workdir, env=self.env, timeout=timeout or self.timeout)
        if check and result.returncode != 0:
            pytest.fail(f"`tofu {' '.join(args)}` lỗi:\n{_short(result.stderr or result.stdout)}")
        return result

    def apply(self) -> None:
        self.run("apply", "-auto-approve", "-input=false", "-no-color")

    def output(self) -> dict:
        data = json.loads(self.run("output", "-json").stdout or "{}")
        return {name: item.get("value") for name, item in data.items()}


def _raise_interrupted(signum, _frame):
    raise Interrupted(f"nhận tín hiệu {signal.Signals(signum).name}")


@contextmanager
def _signals_raise():
    try:
        previous = {sig: signal.signal(sig, _raise_interrupted) for sig in (signal.SIGTERM, signal.SIGHUP)}
    except ValueError:
        previous = {}
    try:
        yield
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def _cloud_leftovers(cloud: CloudEnv) -> list[str]:
    if cloud.provider == "aws":
        return leftovers("aws", run_id=cloud.run_id)
    if cloud.provider == "gcp":
        deadline = time.monotonic() + GCP_ASSET_LAG
        while True:
            found = leftovers("gcp", run_id=cloud.run_id, project=cloud.env.get("GOOGLE_CLOUD_PROJECT"))
            if not found or time.monotonic() > deadline:
                return found
            time.sleep(GCP_POLL)
    return []


def _destroy_script(root: Path, workdir: Path, env: dict[str, str]) -> Path:
    keep = {name: value for name, value in env.items() if name != "PATH"}
    script = root / "destroy.sh"
    script.write_text("#!/usr/bin/env bash\nset -euo pipefail\n"
                      + "".join(f"export {name}={_shell_quote(value)}\n" for name, value in sorted(keep.items()))
                      + f"tofu -chdir={_shell_quote(str(workdir))} destroy -auto-approve -input=false\n", encoding="utf-8")
    script.chmod(0o700)
    return script


def _shell_quote(value: str) -> str:
    return "'" + value.replace("'", "'\"'\"'") + "'"


@contextmanager
def live_stack(src: Path, cloud: CloudEnv, *, variables: dict | None = None, timeout: float = LIVE_TIMEOUT,
               check_leftovers=None):
    """Chép `src` vào thư mục tạm, `init` bằng provider trong mirror offline, rồi trả `LiveStack` để test `apply`.

    Env là `cloud.env` cộng `TF_VAR_tags` (tag/label `fde-run`, `fde-expires`), `TF_VAR_run_id` và `variables`
    (`TF_VAR_<tên>`; giá trị không phải chuỗi được mã hoá JSON). `tofu` chạy trong process group riêng: Ctrl-C, SIGTERM
    hay SIGHUP gửi SIGINT cho nó và chờ nó tự thoát, rồi khối `finally` vẫn chạy.

    Khi thoát, kể cả khi lỗi: (1) `destroy -auto-approve` (quá giờ hay lỗi đều được bắt, không che lỗi gốc); (2) destroy
    lỗi thì **giữ** thư mục tạm (state nằm ở đó) và in đường dẫn `destroy.sh` để chạy lại; thành công thì xoá; (3) kiểm
    `leftovers` của `run_id` (GCP thì chờ tối đa `GCP_ASSET_LAG` giây vì Cloud Asset Inventory trễ). Destroy lỗi hay còn
    sót: `pytest.fail` kèm lệnh `leftovers`/`sweep`; nếu đã có lỗi đang lan ra thì in ra stderr để không che lỗi gốc.
    `check_leftovers(cloud) -> list[str]` thay bước (3) trong test."""
    root = Path(tempfile.mkdtemp(prefix=f"fde-live-{cloud.run_id}-"))
    workdir = root / "work"
    shutil.copytree(src, workdir, ignore=shutil.ignore_patterns(*COPY_IGNORE))
    env = dict(cloud.env)
    env["TF_CLI_CONFIG_FILE"] = str(_static_config(root))
    env["TF_IN_AUTOMATION"] = "1"
    env["TF_VAR_tags"] = json.dumps(cloud.tags)
    env["TF_VAR_run_id"] = cloud.run_id
    for name, value in (variables or {}).items():
        env[f"TF_VAR_{name}"] = value if isinstance(value, str) else json.dumps(value)
    stack = LiveStack(workdir, env, timeout)
    check = check_leftovers or _cloud_leftovers
    failed = False
    with _signals_raise():
        try:
            stack.run("init", "-input=false", "-no-color")
            yield stack
        except BaseException:
            failed = True
            raise
        finally:
            problems = []
            try:
                result = stack.run("destroy", "-auto-approve", "-input=false", "-no-color", check=False,
                                   timeout=max(timeout, DESTROY_GRACE))
                destroyed, detail = result.returncode == 0, result.stderr
            except subprocess.TimeoutExpired as error:
                destroyed, detail = False, f"destroy quá {error.timeout:.0f} s"
            except BaseException as error:
                destroyed, detail = False, f"destroy bị ngắt: {error!r}"
            if destroyed:
                shutil.rmtree(root, ignore_errors=True)
            else:
                script = _destroy_script(root, workdir, env)
                problems.append(f"`tofu destroy` lỗi, tài nguyên có thể còn chạy và tính phí:\n{_short(detail or '')}\n"
                                f"State giữ ở {workdir}; chạy lại: bash {script}")
            try:
                left = check(cloud)
            except Exception as error:
                left = [f"không chạy được leftovers: {error}"]
            if left:
                problems.append("Còn tài nguyên sau destroy:\n" + "\n".join(left))
            if problems:
                message = "\n".join(problems) + (
                    f"\nKiểm: uv run python -m fdecloud leftovers {cloud.provider} --run-id {cloud.run_id}\n"
                    f"Xoá (AWS): uv run python -m fdecloud sweep aws --run-id {cloud.run_id} --yes")
                if failed:
                    print(message, file=sys.stderr)
                else:
                    pytest.fail(message)


def _cost_budgets(session, cap_usd: float | None) -> tuple[str, list[str]]:
    from botocore.exceptions import ClientError

    account = session.client("sts").get_caller_identity()["Account"]
    try:
        budgets = session.client("budgets", region_name="us-east-1").describe_budgets(AccountId=account).get("Budgets", [])
    except ClientError as error:
        if error.response["Error"].get("Code") != "NotFoundException":
            raise
        budgets = []
    found = [f"{b['BudgetName']}: {float(b['BudgetLimit']['Amount']):g} {b['BudgetLimit'].get('Unit', 'USD')}/{b['TimeUnit']}"
             for b in budgets if b.get("BudgetType") == "COST" and b.get("BudgetLimit")
             and (cap_usd is None or float(b["BudgetLimit"]["Amount"]) <= cap_usd)]
    return account, found


def require_budget(cloud: CloudEnv, *, profile: str | None = None, session=None) -> list[str]:
    """Cổng thứ tư của test live AWS: account của `profile` (mặc định profile vendor của `cloud`) phải có ít nhất một budget
    loại COST với hạn mức ≤ trần của lab (`describe_budgets`), không thì skip kèm lệnh dựng budget. Budget chỉ gửi cảnh
    báo, không dừng chi tiêu; nó là lưới an toàn cuối, không thay cho teardown. Trả danh sách budget tìm thấy."""
    if cloud.provider != "aws":
        raise ValueError("require_budget hiện chỉ cho aws")
    import boto3

    profile = profile or cloud.env["AWS_PROFILE"]
    session = session or boto3.session.Session(profile_name=profile, region_name=cloud.env["AWS_REGION"])
    account, found = _cost_budgets(session, cloud.cap_usd)
    if not found:
        pytest.skip(f"Account {account} (profile {profile}) chưa có budget COST ≤ {cloud.cap_usd:g} USD: apply bài budget "
                    f"của lab trước (C1 basic 01, C3 basic 01), kiểm bằng `uv run python -m fdecloud budget aws "
                    f"--profile {profile} --cap {cloud.cap_usd:g}`, rồi chạy lại.")
    return found


def _aws_sessions(region: str) -> dict:
    import boto3

    profiles = {label: os.environ.get(name, "").strip() for label, name in AWS_PROFILES}
    for label, name in AWS_PROFILES:
        if profiles[label].lower() == "default":
            raise ValueError(f"{name}=default bị từ chối: {DEFAULT_PROFILE_REASON}")
    if not profiles["vendor"]:
        raise ValueError("Cần FDE_AWS_VENDOR_PROFILE (profile SSO của lab) để quét tài khoản; không dùng credential mặc định")
    return {label: boto3.session.Session(profile_name=profile, region_name=region)
            for label, profile in profiles.items() if profile}


def _aws_client(session, name: str, region: str):
    """Client có trần thời gian. Khoá vì `Session.client` không an toàn khi nhiều luồng cùng gọi."""
    from botocore.config import Config

    config = Config(connect_timeout=5, read_timeout=20, retries={"total_max_attempts": 3, "mode": "standard"})
    with AWS_CLIENT_LOCK:
        return session.client(name, region_name=region, config=config)


def _tags(items) -> dict[str, str]:
    return {item["Key"]: item["Value"] for item in items or []}


def _pages(client, operation: str, key: str, **params):
    for page in client.get_paginator(operation).paginate(**params):
        yield from page[key]


def _aws_load_balancers(elbv2) -> list[tuple[str, str, dict]]:
    arns = [item["LoadBalancerArn"] for item in _pages(elbv2, "describe_load_balancers", "LoadBalancers")]
    tags = {}
    for index in range(0, len(arns), ELB_TAG_BATCH):
        for item in elbv2.describe_tags(ResourceArns=arns[index:index + ELB_TAG_BATCH])["TagDescriptions"]:
            tags[item["ResourceArn"]] = _tags(item.get("Tags"))
    return [("load-balancer", arn, tags.get(arn, {})) for arn in arns]


def _aws_classic_load_balancers(elb) -> list[tuple[str, str, dict]]:
    names = [item["LoadBalancerName"] for item in _pages(elb, "describe_load_balancers", "LoadBalancerDescriptions")]
    tags = {}
    for index in range(0, len(names), ELB_TAG_BATCH):
        for item in elb.describe_tags(LoadBalancerNames=names[index:index + ELB_TAG_BATCH])["TagDescriptions"]:
            tags[item["LoadBalancerName"]] = _tags(item.get("Tags"))
    return [("classic-load-balancer", name, tags.get(name, {})) for name in names]


def _aws_billable(session, region: str) -> list[tuple[str, str, dict]]:
    ec2 = _aws_client(session, "ec2", region)
    found = []
    for reservation in _pages(ec2, "describe_instances", "Reservations",
                              Filters=[{"Name": "instance-state-name", "Values": INSTANCE_STATES}]):
        found += [("instance", item["InstanceId"], _tags(item.get("Tags"))) for item in reservation["Instances"]]
    found += [("spot-request", item["SpotInstanceRequestId"], _tags(item.get("Tags")))
              for item in _pages(ec2, "describe_spot_instance_requests", "SpotInstanceRequests",
                                 Filters=[{"Name": "state", "Values": SPOT_STATES}])]
    found += [("volume", item["VolumeId"], _tags(item.get("Tags")))
              for item in _pages(ec2, "describe_volumes", "Volumes", Filters=[{"Name": "status", "Values": VOLUME_STATES}])]
    found += [("snapshot", item["SnapshotId"], _tags(item.get("Tags")))
              for item in _pages(ec2, "describe_snapshots", "Snapshots", OwnerIds=["self"])]
    found += [("elastic-ip", item.get("AllocationId") or item.get("PublicIp"), _tags(item.get("Tags")))
              for item in ec2.describe_addresses()["Addresses"]]
    found += [("nat-gateway", item["NatGatewayId"], _tags(item.get("Tags")))
              for item in _pages(ec2, "describe_nat_gateways", "NatGateways", Filters=[{"Name": "state", "Values": NAT_STATES}])]
    found += [("vpc-endpoint", item["VpcEndpointId"], _tags(item.get("Tags")))
              for item in _pages(ec2, "describe_vpc_endpoints", "VpcEndpoints",
                                 Filters=[{"Name": "vpc-endpoint-state", "Values": ENDPOINT_STATES}])]
    found += _aws_load_balancers(_aws_client(session, "elbv2", region))
    return found + _aws_classic_load_balancers(_aws_client(session, "elb", region))


def _aws_tagged(tagging, run_id: str | None) -> list[tuple[str, str]]:
    tag_filter = {"Key": RUN_TAG, **({"Values": [run_id]} if run_id else {})}
    return [(item["ResourceARN"], _tags(item.get("Tags")).get(RUN_TAG, ""))
            for item in _pages(tagging, "get_resources", "ResourceTagMappingList", TagFilters=[tag_filter])
            if BUDGET_ARN not in item["ResourceARN"]]


def _aws_inventory(session, region: str, run_id: str | None):
    billable = _aws_billable(session, region)
    tagged = _aws_tagged(_aws_client(session, "resourcegroupstaggingapi", region), run_id)
    ids = {ident for _kind, ident, _tags in billable}
    other = [(arn, run) for arn, run in tagged if arn not in ids and not any(arn.endswith(f"/{ident}") for ident in ids)]
    return billable, other


def _aws_scan(region: str | None, sessions: dict | None, run_id: str | None) -> list[tuple]:
    """`(account, session, region, billable, other, lỗi)` của từng account và region. Có `region` thì chỉ quét region đó;
    không thì quét mọi region đang bật của từng account. Region không quét được trả `lỗi` khác rỗng, không coi là sạch."""
    from botocore.exceptions import BotoCoreError, ClientError

    home = _region(region)
    targets = []
    for label, session in (sessions or _aws_sessions(home)).items():
        names = [home]
        if not (region or "").strip():
            listed = _aws_client(session, "ec2", home).describe_regions(AllRegions=False)["Regions"]
            names += sorted({item["RegionName"] for item in listed} - {home})
        targets += [(label, session, name) for name in names]

    def scan(target):
        label, session, name = target
        try:
            return (*target, *_aws_inventory(session, name, run_id), "")
        except (BotoCoreError, ClientError) as error:
            return (*target, [], [], f"[{label}] chưa quét được region {name}: {error}")

    with ThreadPoolExecutor(AWS_SCAN_WORKERS) as pool:
        return list(pool.map(scan, targets))


def _region(region: str | None) -> str:
    region = (region or os.environ.get("FDE_AWS_REGION", "")).strip()
    if not region:
        raise ValueError("Cần region: truyền --region hoặc đặt FDE_AWS_REGION")
    return region


def _require_aws(provider: str) -> None:
    if provider != "aws":
        raise NotImplementedError(f"{provider}: sweep chỉ có cho aws; leftovers có cho aws và gcp")


def _gcp_runner(args: list[str]) -> str:
    env = {name: value for name, value in os.environ.items() if not name.startswith(("AWS_", "GOOGLE_", "ARM_", "AZURE_"))}
    env.update(_gcp_identity_env(os.environ))
    result = subprocess.run(["gcloud", *args], capture_output=True, text=True, timeout=GCP_TIMEOUT, env=env)
    if result.returncode != 0:
        raise ValueError(f"gcloud {' '.join(args[:3])} lỗi: {_short(result.stderr)}")
    return result.stdout


def _gcp_search(runner, project: str, **flags: str) -> list[dict]:
    args = ["asset", "search-all-resources", f"--scope=projects/{project}", "--format=json"]
    args += [f"--{name.replace('_', '-')}={value}" for name, value in flags.items()]
    try:
        data = json.loads(runner(args) or "[]")
    except ValueError as error:
        raise ValueError(f"gcloud asset search-all-resources trả về không phải JSON: {error}") from None
    return data if isinstance(data, list) else []


def _gcp_leftovers(run_id: str | None, project: str | None, runner=None) -> list[str]:
    project = (project or os.environ.get("FDE_GCP_PROJECT", "")).strip()
    if not project:
        raise ValueError("Cần project: truyền --project hoặc đặt FDE_GCP_PROJECT")
    runner = runner or _gcp_runner
    found, seen = [], set()
    for item in _gcp_search(runner, project, asset_types=",".join(GCP_BILLABLE)):
        labels = item.get("labels") or {}
        if RUN_TAG in labels and run_id is not None and labels[RUN_TAG] != run_id:
            continue
        seen.add(item.get("name"))
        found.append(f"[{project}] {item.get('assetType')} {item.get('name')}: "
                     + (f"{RUN_TAG}={labels[RUN_TAG]}" if RUN_TAG in labels else f"không có label {RUN_TAG}"))
    query = f"labels.{RUN_TAG}={run_id}" if run_id else f"labels.{RUN_TAG}:*"
    for item in _gcp_search(runner, project, query=query):
        if item.get("name") not in seen and item.get("assetType") not in GCP_NOT_LEFTOVER:
            found.append(f"[{project}] {item.get('assetType')} {item.get('name')}: "
                         f"{RUN_TAG}={(item.get('labels') or {}).get(RUN_TAG, '')}")
    return found


def _run_id(run_id: str | None) -> str | None:
    return (run_id or "").strip() or None


def leftovers(provider: str, *, run_id: str | None, region: str | None = None, sessions: dict | None = None,
              project: str | None = None, runner=None) -> list[str]:
    """Tài nguyên còn sót. Rỗng nghĩa là sạch.

    AWS: quét mọi region đang bật (hay chỉ `region` khi truyền vào), account vendor và (nếu đặt `FDE_AWS_CUSTOMER_PROFILE`) customer: (1) mọi tài nguyên tính
    phí (instance, spot request, volume, snapshot, Elastic IP, NAT gateway, VPC endpoint, load balancer ELBv2) không mang
    tag `fde-run` hoặc mang đúng `run_id` (hay mọi `fde-run` khi `run_id` rỗng); (2) mọi tài nguyên khác mang tag
    `fde-run` khớp (qua Resource Groups Tagging API). Region không quét được cũng là một mục trong danh sách.

    GCP: quét project (`project` hay `FDE_GCP_PROJECT`) bằng `gcloud asset search-all-resources` (Cloud Asset Inventory,
    cần API `cloudasset.googleapis.com`): (1) mọi tài nguyên tính phí trong `GCP_BILLABLE` (VM, disk, snapshot, IP tĩnh,
    Cloud Router, forwarding rule, bucket) không mang label `fde-run` hoặc mang đúng `run_id`; (2) mọi tài nguyên khác
    mang label `fde-run` khớp. `runner(args) -> stdout` thay `gcloud` trong test."""
    run_id = _run_id(run_id)
    if provider == "gcp":
        return _gcp_leftovers(run_id, project, runner)
    _require_aws(provider)
    found = []
    for label, _session, region, billable, other, error in _aws_scan(region, sessions, run_id):
        found += [error] if error else []
        found += [f"[{label}] {kind} {ident} ({region}): "
                  + (f"{RUN_TAG}={tags[RUN_TAG]}" if RUN_TAG in tags else f"không có tag {RUN_TAG}")
                  for kind, ident, tags in billable if RUN_TAG not in tags or run_id is None or tags[RUN_TAG] == run_id]
        found += [f"[{label}] {arn}: {RUN_TAG}={run}" for arn, run in other]
    return found


def _delete(session, region: str, kind: str, ident: str) -> None:
    ec2 = session.client("ec2", region_name=region)
    if kind == "spot-request":
        ec2.cancel_spot_instance_requests(SpotInstanceRequestIds=[ident])
    elif kind == "instance":
        ec2.terminate_instances(InstanceIds=[ident])
    elif kind == "load-balancer":
        session.client("elbv2", region_name=region).delete_load_balancer(LoadBalancerArn=ident)
    elif kind == "classic-load-balancer":
        session.client("elb", region_name=region).delete_load_balancer(LoadBalancerName=ident)
    elif kind == "nat-gateway":
        ec2.delete_nat_gateway(NatGatewayId=ident)
    elif kind == "vpc-endpoint":
        ec2.delete_vpc_endpoints(VpcEndpointIds=[ident])
    elif kind == "elastic-ip":
        ec2.release_address(AllocationId=ident)
    elif kind == "volume":
        ec2.delete_volume(VolumeId=ident)
    else:
        ec2.delete_snapshot(SnapshotId=ident)


def sweep(provider: str, run_id: str | None, *, yes: bool = False, region: str | None = None,
          sessions: dict | None = None) -> list[str]:
    """Xoá tài nguyên tính phí mang đúng `fde-run=<run_id>` ở account vendor và customer (không bao giờ đụng tài nguyên
    thiếu tag hay của run khác). Spot request bị huỷ trước khi terminate instance, để spot không dựng lại instance.
    Phạm vi region như `leftovers`. `yes=False` chỉ liệt kê ("sẽ xoá …"). Tài nguyên khác mang tag đó được báo "xoá tay". Thiếu `run_id` thì ValueError."""
    run_id = _run_id(run_id)
    if run_id is None or not RUN_ID.fullmatch(run_id):
        raise ValueError("sweep cần run_id cụ thể (`--run-id`, chữ số/chữ cái, không wildcard) để chỉ xoá tài nguyên của đúng một lần chạy")
    _require_aws(provider)
    from botocore.exceptions import ClientError

    report = []
    for label, session, region, billable, other, error in _aws_scan(region, sessions, run_id):
        report += [error] if error else []
        targets = sorted(((kind, ident) for kind, ident, tags in billable if tags.get(RUN_TAG) == run_id),
                         key=lambda item: SWEEP_ORDER.index(item[0]))
        manual = [f"xoá tay [{label}] {arn} ({RUN_TAG}={run})" for arn, run in other if run == run_id]
        if not yes:
            report += [f"sẽ xoá [{label}] {kind} {ident} ({region})" for kind, ident in targets] + manual
            continue
        for kind, ident in targets:
            try:
                _delete(session, region, kind, ident)
                report.append(f"đã xoá [{label}] {kind} {ident} ({region})")
            except ClientError as error:
                report.append(f"chưa xoá được [{label}] {kind} {ident} ({region}): "
                              f"{error.response['Error'].get('Code')}; chạy lại sweep sau")
        report += manual
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fdecloud", description="Công cụ Cloud lab của track FDE")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("mirror", help="tải một lần các provider ghim vào mirror offline")
    scan = commands.add_parser("leftovers", help="liệt kê tài nguyên còn sót (tính phí hoặc mang tag fde-run)")
    scan.add_argument("provider", choices=sorted(PROFILE_VARS))
    scan.add_argument("--run-id")
    scan.add_argument("--region", help="chỉ quét region này (AWS); mặc định mọi region đang bật")
    scan.add_argument("--project")
    budget = commands.add_parser("budget", help="liệt kê budget COST của account (chỉ đọc); exit 1 khi không có cái nào ≤ --cap")
    budget.add_argument("provider", choices=["aws"])
    budget.add_argument("--profile", required=True)
    budget.add_argument("--cap", type=float)
    clean = commands.add_parser("sweep", help="xoá tài nguyên mang đúng fde-run=<run-id>")
    clean.add_argument("provider", choices=sorted(PROFILE_VARS))
    clean.add_argument("--run-id", required=True)
    clean.add_argument("--region", help="chỉ dọn region này; mặc định mọi region đang bật")
    clean.add_argument("--yes", action="store_true", help="xoá thật; thiếu thì chỉ liệt kê")
    args = parser.parse_args(argv)
    try:
        if args.command == "mirror":
            for path in mirror():
                print(path)
            return 0
        if args.command == "budget":
            if args.profile.strip().lower() == "default":
                raise ValueError(f"--profile default bị từ chối: {DEFAULT_PROFILE_REASON}")
            import boto3

            account, found = _cost_budgets(boto3.session.Session(profile_name=args.profile), args.cap)
            print("\n".join(f"{account} {item}" for item in found) if found else
                  f"Account {account} chưa có budget COST" + (f" ≤ {args.cap:g} USD" if args.cap else "") + ".")
            return 0 if found else 1
        if args.command == "leftovers":
            items = leftovers(args.provider, run_id=args.run_id, region=args.region, project=args.project)
            print("\n".join(items) if items else "Không còn tài nguyên sót.")
            return 1 if items else 0
        items = sweep(args.provider, args.run_id, yes=args.yes, region=args.region)
        print("\n".join(items) if items else f"Không có tài nguyên nào mang {RUN_TAG}={args.run_id}.")
        if not args.yes and items:
            print("Chưa xoá gì: chạy lại với --yes để xoá đúng các mục trên.")
            return 1
        return 0 if all(item.startswith("đã xoá") for item in items) else 1
    except (pytest.skip.Exception, pytest.fail.Exception) as error:
        print(error.msg, file=sys.stderr)
        return 2
    except (ValueError, NotImplementedError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
