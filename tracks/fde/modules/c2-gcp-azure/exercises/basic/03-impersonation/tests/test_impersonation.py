import re
import shutil
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise, use_solution

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
HEADER = re.compile(r'^\s*resource\s+"(google_[a-z0-9_]+)"\s+"([^"]+)"\s*\{', re.M)
ATTR = r'^\s*{name}\s*=\s*(.+?)\s*$'
LITERAL = re.compile(r'"[^"$%]*"')
TEMPLATE_MEMBER = re.compile(r'"(serviceAccount|user|group):[^"]*"')
IMPERSONATION = {"roles/iam.serviceAccountTokenCreator", "roles/iam.serviceAccountUser", "roles/iam.workloadIdentityUser"}
DENIED_ROLES = {"roles/owner", "roles/editor", "roles/viewer", "roles/iam.serviceAccountAdmin",
                "roles/iam.serviceAccountKeyAdmin"}
FORBIDDEN_TYPES = {"google_service_account_key"}
PUBLIC = ("allUsers", "allAuthenticatedUsers", "domain:")


def blocks(text: str) -> list[tuple[str, str, str]]:
    found = []
    for match in HEADER.finditer(text):
        depth, pos = 1, match.end()
        while depth and pos < len(text):
            depth += {"{": 1, "}": -1}.get(text[pos], 0)
            pos += 1
        found.append((match.group(1), match.group(2), text[match.end():pos - 1]))
    return found


def attr(body: str, name: str) -> str | None:
    match = re.search(ATTR.format(name=name), body, re.M)
    return match.group(1) if match else None


def gcp_iam_problems(text: str) -> list[str]:
    problems = []
    for kind, name, body in blocks(text):
        where = f"{kind}.{name}"
        if kind in FORBIDDEN_TYPES:
            problems.append(f"{where}: [gcp-sa-key] không tạo key JSON cho service account; dùng impersonate")
            continue
        if "_iam_" not in kind:
            continue
        if kind.endswith(("_iam_binding", "_iam_policy")):
            problems.append(f"{where}: [gcp-authoritative] dùng *_iam_member; binding/policy ghi đè quyền người khác đã cấp")
            continue
        raw_role, raw_member = attr(body, "role"), attr(body, "member")
        if raw_role is None or not LITERAL.fullmatch(raw_role):
            problems.append(f"{where}: [gcp-literal] `role` phải là chuỗi viết thẳng (\"roles/...\"), không qua biến, "
                            f"local hay nội suy (đang là {raw_role!r})")
            continue
        if raw_member is None or not (LITERAL.fullmatch(raw_member) or TEMPLATE_MEMBER.fullmatch(raw_member)):
            problems.append(f"{where}: [gcp-literal] `member` phải là chuỗi bắt đầu bằng loại danh tính viết thẳng "
                            f"(\"serviceAccount:...\"), không qua biến hay local (đang là {raw_member!r})")
            continue
        role, member = raw_role.strip('"'), raw_member.strip('"')
        if role in DENIED_ROLES:
            problems.append(f"{where}: [gcp-denied-role] không cấp {role}")
        if any(member.startswith(p) for p in PUBLIC) or member in PUBLIC:
            problems.append(f"{where}: [gcp-public-member] member không được là {member}")
        if role in IMPERSONATION and kind != "google_service_account_iam_member":
            problems.append(f"{where}: [gcp-impersonation-scope] {role} chỉ cấp trên một service account cụ thể, "
                            "không ở mức project, folder hay organization")
        if role in IMPERSONATION and not member.startswith("serviceAccount:"):
            problems.append(f"{where}: [gcp-impersonation-member] {role} chỉ cho một service account (serviceAccount:...)")
    return problems


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def test_published_iam_rules():
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(ex.path("access").rglob("*.tf")))
    assert 'resource "google_service_account_iam_member"' in text, "chưa cấp quyền impersonate nào"
    problems = gcp_iam_problems(text)
    assert not problems, "\n".join(problems)


def test_offline_plan_and_secrets(tmp_path):
    problems = fdecloud.static_check(staged(ex.path("access"), tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(ex.path("access"))
    assert not problems, "\n".join(problems)


def member_block(kind: str, role: str, member: str, indent: str = "") -> str:
    return (f'{indent}resource "{kind}" "x" {{\n{indent}  role   = {role}\n{indent}  member = {member}\n{indent}}}\n')


SA = '"serviceAccount:a@b.iam.gserviceaccount.com"'
BAD = {
    "gcp-impersonation-scope": member_block("google_project_iam_member", '"roles/iam.serviceAccountTokenCreator"', SA),
    "gcp-authoritative": 'resource "google_service_account_iam_binding" "x" {\n  role    = "roles/iam.serviceAccountTokenCreator"\n'
                         '  members = ["serviceAccount:a@b.iam.gserviceaccount.com"]\n}\n',
    "gcp-public-member": member_block("google_service_account_iam_member", '"roles/iam.serviceAccountTokenCreator"',
                                      '"allUsers"'),
    "gcp-denied-role": member_block("google_project_iam_member", '"roles/editor"', SA),
    "gcp-impersonation-member": member_block("google_service_account_iam_member", '"roles/iam.serviceAccountUser"',
                                             '"user:someone@example.com"'),
    "gcp-sa-key": 'resource "google_service_account_key" "k" {\n  service_account_id = google_service_account.x.name\n}\n',
}
BYPASSES = {
    "role-qua-local": (member_block("google_project_iam_member", "local.creator", SA), "gcp-literal"),
    "role-noi-suy": (member_block("google_project_iam_member", '"roles/iam.${"serviceAccountTokenCreator"}"', SA),
                     "gcp-literal"),
    "member-qua-bien": (member_block("google_service_account_iam_member", '"roles/iam.serviceAccountTokenCreator"',
                                     "var.who"), "gcp-literal"),
    "thut-dau-dong": (member_block("google_project_iam_member", '"roles/iam.serviceAccountTokenCreator"', SA, "  "),
                      "gcp-impersonation-scope"),
    "viewer": (member_block("google_project_iam_member", '"roles/viewer"', SA), "gcp-denied-role"),
    "sa-admin": (member_block("google_project_iam_member", '"roles/iam.serviceAccountAdmin"', SA), "gcp-denied-role"),
}


@pytest.mark.parametrize("case", list(BYPASSES))
def test_rules_catch_bypasses(case):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    text, rule = BYPASSES[case]
    assert any(f"[{rule}]" in p for p in gcp_iam_problems(text)), gcp_iam_problems(text)


@pytest.mark.parametrize("rule", list(BAD))
def test_rules_catch_bad_bindings(rule):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    assert any(f"[{rule}]" in p for p in gcp_iam_problems(BAD[rule])), gcp_iam_problems(BAD[rule])


def test_live_vendor_can_impersonate():
    cloud = fdecloud.require_cloud("gcp", cap_usd=5)
    import os
    import subprocess

    vendor = (os.environ.get("FDE_GCP_VENDOR_SA", "") or os.environ.get("FDE_GCP_IMPERSONATE_SA", "")).strip()
    if not vendor:
        pytest.skip("Cần FDE_GCP_VENDOR_SA (hay FDE_GCP_IMPERSONATE_SA): email service account bên nhà cung cấp mà lab "
                    "dùng; không cần key JSON, impersonate là đủ")
    project = cloud.env["GOOGLE_CLOUD_PROJECT"]
    with fdecloud.live_stack(ex.path("access"), cloud, variables={"project": project, "vendor_sa_email": vendor}) as stack:
        stack.apply()
        target = stack.output()["customer_sa_email"]
        env = dict(cloud.env)
        chain = ",".join(filter(None, [env.get("CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT"), target]))
        token = subprocess.run(["gcloud", "auth", "print-access-token", f"--impersonate-service-account={chain}"],
                               env=env, capture_output=True, text=True, timeout=120)
        assert token.returncode == 0 and token.stdout.strip(), token.stderr
