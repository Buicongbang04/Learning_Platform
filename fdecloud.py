"""Hạ tầng chấm bài Cloud của track FDE: kiểm IaC offline, lint IAM, quét secret, bảng chi phí, cổng credential, leftovers.

Mọi kiểm tĩnh chạy offline: `tofu` chạy trong sandbox của `testkit` với proxy hố đen, provider lấy từ mirror trên đĩa.
Test live chỉ chạy khi `require_cloud` thấy đủ ba điều kiện (`FDE_CLOUD_LIVE=1`, profile/project của lab, ngân sách
`FDE_CLOUD_BUDGET_USD` ≤ trần của lab); thiếu thì skip. Luật IAM, luật secret và cách cài: `setup/fde/CLOUD.md`.

    uv run python -m fdecloud mirror
    uv run python -m fdecloud leftovers aws [--run-id ID] [--region R]
    uv run python -m fdecloud sweep aws --run-id ID [--region R] [--yes]
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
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
EXPIRES_TAG = "fde-expires"
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{2,63}")
SKIP_DIRS = frozenset({".git", ".terraform", "node_modules", ".venv"})
TOFU_TEST_SUFFIXES = (".tftest.hcl", ".tofutest.hcl")
TOFU_SUFFIXES = (".tf", ".tofu", *TOFU_TEST_SUFFIXES)
COPY_IGNORE = (".terraform", "*.tfstate", "*.tfstate.*", ".terraform.tfstate.lock.info")

IAM_RULES = {
    "star-star": 'Allow có `"Action": "*"` cùng `"Resource": "*"` là quyền admin toàn account',
    "no-not": "không dùng `NotAction` hay `NotPrincipal`: chúng cấp mọi thứ trừ phần liệt kê",
    "principal-specific": "`Principal.AWS` phải là ARN account/role/user cụ thể (hoặc số account 12 chữ số), không `*`",
    "external-id": 'trust cho `Principal.AWS` phải có `Condition.StringEquals."sts:ExternalId"` khác rỗng',
    "passrole-star": "`iam:PassRole` không được trên `Resource: \"*\"`: liệt kê đúng ARN role được chuyển",
    "kms-star": "không dùng `kms:*`: liệt kê đúng hành động KMS cần (vd. `kms:Decrypt`)",
}
PRINCIPAL_ARN = re.compile(r"\d{12}|arn:aws:iam::\d{12}:(root|(role|user)/[\w+=,.@/-]+)")

SCAN_SUFFIXES = (".tf", ".tofu", ".hcl", ".tfvars", ".tfvars.example", ".json", ".sh", ".md", ".yaml", ".yml")
SECRET_PATTERNS = {
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "aws-session-key": re.compile(r"\bASIA[0-9A-Z]{16}\b"),
    "aws-secret-key": re.compile(r"(?i)aws_secret_access_key[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9/+=]{40})(?![A-Za-z0-9/+=])"),
    "private-key-block": re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"),
    "gcp-private-key": re.compile(r"\"private_key\"\s*:\s*\"([^\"]{16,})\""),
    "client-secret": re.compile(r"(?i)\bclient_secret[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9~._\-+/=]{16,})"),
}
SECRET_HINTS = {
    "aws-access-key": "access key AWS dài hạn (AKIA…): dùng profile SSO, không ghi key vào tệp",
    "aws-session-key": "access key AWS tạm (ASIA…): credential phiên không được nằm trong tệp",
    "aws-secret-key": "`aws_secret_access_key` có giá trị thật: dùng profile, không ghi key vào tệp",
    "private-key-block": "khối private key (`-----BEGIN … PRIVATE KEY-----`)",
    "gcp-private-key": '`"private_key"` của key JSON service account: dùng ADC hoặc impersonation, không commit key',
    "client-secret": "`client_secret` có giá trị thật: lấy từ biến môi trường hay secret manager",
    "unsensitive-output": "output mang secret (password/secret/token/private key) thiếu `sensitive = true`",
    "tfstate": "tệp state OpenTofu/Terraform chứa secret dạng rõ: không để trong cây bài, chặn bằng .gitignore",
    "gitignore": ".gitignore phải chặn `*.tfstate*` và `*.tfvars` (cho phép `*.tfvars.example`)",
}
REFERENCE = re.compile(r"(var|local|data|module|each|self)\.")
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
    "gcp": ("FDE_GCP_PROJECT", "FDE_GCP_CREDENTIALS_FILE"),
    "azure": ("FDE_AZURE_SUBSCRIPTION",),
}
INSTANCE_STATES = ["pending", "running", "stopping", "stopped", "shutting-down"]
VOLUME_STATES = ["creating", "available", "in-use", "error"]
NAT_STATES = ["pending", "available"]
ENDPOINT_STATES = ["pendingAcceptance", "pending", "available"]
SWEEP_ORDER = ("instance", "nat-gateway", "vpc-endpoint", "elastic-ip", "volume")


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
    for path in sorted(root.rglob("*")):
        if path.is_file() and not SKIP_DIRS.intersection(path.relative_to(root).parts):
            yield path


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
    `validate`, rồi `tofu test` khi có `*.tftest.hcl` (mọi tệp test phải có `mock_provider`). Trả danh sách lỗi rút gọn.

    Chạy trên bản chép ở thư mục tạm, qua `testkit.run_sandboxed` (skip khi không có sandbox), env `testkit.tofu_env`
    với endpoint chết và proxy hố đen nên không request nào ra mạng. Thiếu `tofu` thì skip kèm link cài; thiếu provider
    trong mirror thì skip kèm lệnh `uv run python -m fdecloud mirror`.
    """
    src = Path(src)
    if not shutil.which("tofu"):
        pytest.skip(f"Chưa cài tofu: cài theo {TOFU_INSTALL} (xem {GUIDE})")
    testkit.Exercise.require_tool("tofu", testkit.TOFU_MIN_VERSION)
    problems = testkit.tofu_config_problems(src)
    if problems:
        return problems
    missing = [source for source in _needed_providers(src) if not provider_present(source)]
    if missing:
        pytest.skip(f"Provider {', '.join(missing)} chưa có trong mirror: chạy `{MIRROR_COMMAND}` một lần (cần mạng), "
                    "sau đó kiểm tĩnh chạy offline")
    test_files = [path for path in _walk(src) if path.name.endswith(TOFU_TEST_SUFFIXES)]
    root = Path(tempfile.mkdtemp(prefix="fde-static-"))
    try:
        work, home = root / "work", root / "home"
        shutil.copytree(src, work, ignore=shutil.ignore_patterns(*COPY_IGNORE))
        home.mkdir()
        env = testkit.tofu_env(home, prefix="fde-static", endpoint=DEAD_ENDPOINT)
        env["TF_CLI_CONFIG_FILE"] = str(_static_config(home))
        readonly = [path for path in (testkit.tofu_plugin_dir(), mirror_dir()) if path.is_dir()]

        def tofu(*args: str) -> subprocess.CompletedProcess | None:
            try:
                return testkit.run_sandboxed(["tofu", *args], writable=[work, home], readonly=readonly, cwd=work, env=env,
                                             timeout=STATIC_TIMEOUT)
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
            unmocked = [path for path in test_files
                        if not re.search(r'^\s*mock_provider\s+"', path.read_text(encoding="utf-8"), re.M)]
            if unmocked:
                problems.extend(f"test: {path.relative_to(src)} không có `mock_provider`: test offline không được gọi "
                                "provider thật" for path in unmocked)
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
    value = (statement.get("Condition") or {}).get("StringEquals", {}).get("sts:ExternalId")
    values = _list(value)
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
        if "*" in actions and "*" in resources:
            add("star-star")
        elif "*" in resources and any(_pattern(action, fold=True).fullmatch("iam:passrole") for action in actions):
            add("passrole-star")
        if "kms:*" in actions:
            add("kms-star")
        if kind != "trust" or "NotPrincipal" in statement:
            continue
        principal = statement.get("Principal")
        if not isinstance(principal, dict):
            add("principal-specific", f" (đang là {principal!r})")
            continue
        aws = _list(principal.get("AWS"))
        bad = [item for item in aws if not (isinstance(item, str) and PRINCIPAL_ARN.fullmatch(item))]
        if bad:
            add("principal-specific", f" (sai: {bad})")
        if aws and not _external_id(statement):
            add("external-id")
    return problems


def _applies(statement: dict, action: str, resource: str) -> bool:
    if "Condition" in statement:
        raise ValueError("allowed() là bộ đánh giá tập con: không hỗ trợ Condition (xem luật trong setup/fde/CLOUD.md)")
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
    `NotResource`; statement có `Condition` thì ValueError."""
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


def _secret_hits(text: str) -> list[tuple[int, str]]:
    hits = []
    for kind, pattern in SECRET_PATTERNS.items():
        for match in pattern.finditer(text):
            value = match.group(match.lastindex or 0)
            if "EXAMPLE" in match.group(0) or REFERENCE.match(value):
                continue
            hits.append((_line(text, match.start()), kind))
    return hits


def _output_hits(text: str) -> list[tuple[int, str]]:
    hits = []
    for match in OUTPUT_BLOCK.finditer(text):
        name, body = match.group(1), match.group(2)
        value = OUTPUT_VALUE.search(body)
        attribute = value.group(1).strip().rsplit(".", 1)[-1] if value else ""
        if SECRET_WORD.search(f"{name} {attribute}") and not SENSITIVE.search(body):
            hits.append((_line(text, match.start()), "unsensitive-output"))
    return hits


def secret_problems(tree: Path) -> list[str]:
    """Quét `tree` tìm secret trong `.tf`, `.tfvars`, `.json`, `.sh`, `.md`, `.yaml`… và tệp `*.tfstate*`; kiểm
    `.gitignore` chặn state và tfvars. Mỗi lỗi dạng `tệp:dòng: [loại] gợi ý`, không bao giờ in giá trị secret. Giá trị
    có chữ `EXAMPLE` (quy ước ví dụ của AWS) và tham chiếu `var.`/`local.`… không tính."""
    tree = Path(tree)
    problems = []
    for path in _walk(tree):
        rel = path.relative_to(tree)
        if ".tfstate" in path.name:
            problems.append(f"{rel}: [tfstate] {SECRET_HINTS['tfstate']}")
            continue
        if not path.name.endswith(SCAN_SUFFIXES):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _secret_hits(text) + (_output_hits(text) if path.name.endswith((".tf", ".tofu")) else [])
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


def _budget() -> float | None:
    try:
        value = float(os.environ.get("FDE_CLOUD_BUDGET_USD", ""))
    except ValueError:
        return None
    return value if math.isfinite(value) and value > 0 else None


def require_cloud(provider: str, *, cap_usd: float) -> CloudEnv:
    """Cổng của test live: skip trừ khi có đủ `FDE_CLOUD_LIVE=1`, biến profile/project của `provider` và
    `FDE_CLOUD_BUDGET_USD` ≤ `cap_usd`. `CloudEnv.env` dựng từ đầu (PATH, HOME, LANG và đúng profile/project đã khai),
    không mang `AWS_*`, `GOOGLE_*`, `ARM_*`, `AZURE_*` nào của môi trường; `run_id` mới mỗi lần, `tags` gồm
    `fde-run` và `fde-expires` (ngày mai)."""
    if provider not in PROFILE_VARS:
        raise ValueError(f"provider phải là một trong {sorted(PROFILE_VARS)}, không phải {provider!r}")
    missing = [] if os.environ.get("FDE_CLOUD_LIVE") == "1" else ["FDE_CLOUD_LIVE=1"]
    missing += [name for name in PROFILE_VARS[provider] if not os.environ.get(name, "").strip()]
    budget = _budget()
    if budget is None or budget > cap_usd:
        missing.append(f"FDE_CLOUD_BUDGET_USD (số USD dương ≤ {cap_usd:g} USD, trần của lab)")
    if missing:
        pytest.skip(f"Test live trên cloud thật (có phí) chỉ chạy khi đủ ba điều kiện; còn thiếu: {', '.join(missing)}. "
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
        env.update({"GOOGLE_APPLICATION_CREDENTIALS": value["FDE_GCP_CREDENTIALS_FILE"], "GOOGLE_CLOUD_PROJECT": project,
                    "CLOUDSDK_CORE_PROJECT": project})
    else:
        env["ARM_SUBSCRIPTION_ID"] = value["FDE_AZURE_SUBSCRIPTION"]
    run_id = uuid.uuid4().hex[:12]
    tags = {RUN_TAG: run_id, EXPIRES_TAG: (date.today() + timedelta(days=1)).isoformat()}
    return CloudEnv(provider, env, run_id, tags, cap_usd)


def _aws_session(region: str):
    import boto3

    profile = os.environ.get("FDE_AWS_VENDOR_PROFILE", "").strip()
    if not profile:
        raise ValueError("Cần FDE_AWS_VENDOR_PROFILE (profile SSO của lab) để quét tài khoản; không dùng credential mặc định")
    return boto3.session.Session(profile_name=profile, region_name=region)


def _tags(items) -> dict[str, str]:
    return {item["Key"]: item["Value"] for item in items or []}


def _aws_billable(ec2) -> list[tuple[str, str, dict]]:
    found = []
    pages = ec2.get_paginator("describe_instances").paginate(
        Filters=[{"Name": "instance-state-name", "Values": INSTANCE_STATES}])
    for page in pages:
        for reservation in page["Reservations"]:
            found += [("instance", item["InstanceId"], _tags(item.get("Tags"))) for item in reservation["Instances"]]
    for page in ec2.get_paginator("describe_volumes").paginate(Filters=[{"Name": "status", "Values": VOLUME_STATES}]):
        found += [("volume", item["VolumeId"], _tags(item.get("Tags"))) for item in page["Volumes"]]
    found += [("elastic-ip", item.get("AllocationId") or item.get("PublicIp"), _tags(item.get("Tags")))
              for item in ec2.describe_addresses()["Addresses"]]
    for page in ec2.get_paginator("describe_nat_gateways").paginate(Filters=[{"Name": "state", "Values": NAT_STATES}]):
        found += [("nat-gateway", item["NatGatewayId"], _tags(item.get("Tags"))) for item in page["NatGateways"]]
    pages = ec2.get_paginator("describe_vpc_endpoints").paginate(
        Filters=[{"Name": "vpc-endpoint-state", "Values": ENDPOINT_STATES}])
    for page in pages:
        found += [("vpc-endpoint", item["VpcEndpointId"], _tags(item.get("Tags"))) for item in page["VpcEndpoints"]]
    return found


def _aws_tagged(tagging, run_id: str | None) -> list[tuple[str, str]]:
    tag_filter = {"Key": RUN_TAG, **({"Values": [run_id]} if run_id else {})}
    found = []
    for page in tagging.get_paginator("get_resources").paginate(TagFilters=[tag_filter]):
        found += [(item["ResourceARN"], _tags(item.get("Tags")).get(RUN_TAG, "")) for item in page["ResourceTagMappingList"]]
    return found


def _aws_inventory(session, region: str, run_id: str | None):
    billable = _aws_billable(session.client("ec2", region_name=region))
    tagged = _aws_tagged(session.client("resourcegroupstaggingapi", region_name=region), run_id)
    ids = {ident for _kind, ident, _tags in billable}
    other = [(arn, run) for arn, run in tagged if not any(arn.endswith(f"/{ident}") for ident in ids)]
    return billable, other


def _region(region: str | None) -> str:
    region = region or os.environ.get("FDE_AWS_REGION", "").strip()
    if not region:
        raise ValueError("Cần region: truyền --region hoặc đặt FDE_AWS_REGION")
    return region


def _require_aws(provider: str) -> None:
    if provider != "aws":
        raise NotImplementedError(f"{provider}: leftovers/sweep mới có cho aws; GCP/Azure làm cùng Cloud lab C2")


def leftovers(provider: str, *, run_id: str | None, region: str | None = None, session=None) -> list[str]:
    """Tài nguyên còn sót trong region của lab: (1) mọi tài nguyên tính phí (instance, volume, Elastic IP, NAT gateway,
    VPC endpoint) không mang tag `fde-run` hoặc mang đúng `run_id` (hay mọi `fde-run` khi `run_id` là None); (2) mọi
    tài nguyên khác mang tag `fde-run` khớp (qua Resource Groups Tagging API). Rỗng nghĩa là sạch."""
    _require_aws(provider)
    region = _region(region)
    billable, other = _aws_inventory(session or _aws_session(region), region, run_id)
    found = [f"{kind} {ident} ({region}): " + (f"{RUN_TAG}={tags[RUN_TAG]}" if RUN_TAG in tags else f"không có tag {RUN_TAG}")
             for kind, ident, tags in billable if RUN_TAG not in tags or run_id is None or tags[RUN_TAG] == run_id]
    return found + [f"{arn}: {RUN_TAG}={run}" for arn, run in other]


def _delete(ec2, kind: str, ident: str) -> None:
    if kind == "instance":
        ec2.terminate_instances(InstanceIds=[ident])
    elif kind == "nat-gateway":
        ec2.delete_nat_gateway(NatGatewayId=ident)
    elif kind == "vpc-endpoint":
        ec2.delete_vpc_endpoints(VpcEndpointIds=[ident])
    elif kind == "elastic-ip":
        ec2.release_address(AllocationId=ident)
    else:
        ec2.delete_volume(VolumeId=ident)


def sweep(provider: str, run_id: str | None, *, yes: bool = False, region: str | None = None, session=None) -> list[str]:
    """Xoá tài nguyên tính phí mang đúng `fde-run=<run_id>` (không bao giờ đụng tài nguyên thiếu tag hay của run khác).
    `yes=False` chỉ liệt kê ("sẽ xoá …"). Tài nguyên khác mang tag đó được báo "xoá tay". Thiếu `run_id` thì ValueError."""
    if not run_id or not RUN_ID.fullmatch(run_id.strip()):
        raise ValueError("sweep cần run_id cụ thể (`--run-id`, chữ số/chữ cái, không wildcard) để chỉ xoá tài nguyên của đúng một lần chạy")
    _require_aws(provider)
    region = _region(region)
    session = session or _aws_session(region)
    billable, other = _aws_inventory(session, region, run_id)
    targets = sorted(((kind, ident) for kind, ident, tags in billable if tags.get(RUN_TAG) == run_id),
                     key=lambda item: SWEEP_ORDER.index(item[0]))
    manual = [f"xoá tay {arn} ({RUN_TAG}={run})" for arn, run in other if run == run_id]
    if not yes:
        return [f"sẽ xoá {kind} {ident} ({region})" for kind, ident in targets] + manual
    from botocore.exceptions import ClientError

    ec2 = session.client("ec2", region_name=region)
    done = []
    for kind, ident in targets:
        try:
            _delete(ec2, kind, ident)
            done.append(f"đã xoá {kind} {ident} ({region})")
        except ClientError as error:
            done.append(f"chưa xoá được {kind} {ident} ({region}): {error.response['Error'].get('Code')}; chạy lại sweep sau")
    return done + manual


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fdecloud", description="Công cụ Cloud lab của track FDE")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("mirror", help="tải một lần các provider ghim vào mirror offline")
    scan = commands.add_parser("leftovers", help="liệt kê tài nguyên còn sót (tính phí hoặc mang tag fde-run)")
    scan.add_argument("provider", choices=sorted(PROFILE_VARS))
    scan.add_argument("--run-id")
    scan.add_argument("--region")
    clean = commands.add_parser("sweep", help="xoá tài nguyên mang đúng fde-run=<run-id>")
    clean.add_argument("provider", choices=sorted(PROFILE_VARS))
    clean.add_argument("--run-id", required=True)
    clean.add_argument("--region")
    clean.add_argument("--yes", action="store_true", help="xoá thật; thiếu thì chỉ liệt kê")
    args = parser.parse_args(argv)
    try:
        if args.command == "mirror":
            for path in mirror():
                print(path)
            return 0
        if args.command == "leftovers":
            items = leftovers(args.provider, run_id=args.run_id, region=args.region)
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
