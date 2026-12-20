import re
import shutil
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise, use_solution

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
BLOCK = re.compile(r'^resource\s+"(google_[a-z_]+)"\s+"([^"]+)"\s*\{(.*?)^\}', re.M | re.S)
ATTR = r'^\s*{name}\s*=\s*"([^"]*)"'
IMPERSONATION = {"roles/iam.serviceAccountTokenCreator", "roles/iam.serviceAccountUser", "roles/iam.workloadIdentityUser"}
PRIMITIVE = {"roles/owner", "roles/editor"}
PUBLIC = ("allUsers", "allAuthenticatedUsers", "domain:")


def attr(body: str, name: str) -> str | None:
    match = re.search(ATTR.format(name=name), body, re.M)
    return match.group(1) if match else None


def gcp_iam_problems(text: str) -> list[str]:
    problems = []
    for kind, name, body in BLOCK.findall(text):
        if "_iam_" not in kind:
            continue
        where = f"{kind}.{name}"
        if kind.endswith(("_iam_binding", "_iam_policy")):
            problems.append(f"{where}: [gcp-authoritative] dùng *_iam_member; binding/policy ghi đè quyền người khác đã cấp")
            continue
        role, member = attr(body, "role"), attr(body, "member") or ""
        if role in PRIMITIVE:
            problems.append(f"{where}: [gcp-primitive] không cấp {role}")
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


BAD = {
    "gcp-impersonation-scope": 'resource "google_project_iam_member" "x" {\n  role   = "roles/iam.serviceAccountTokenCreator"\n'
                               '  member = "serviceAccount:a@b.iam.gserviceaccount.com"\n}\n',
    "gcp-authoritative": 'resource "google_service_account_iam_binding" "x" {\n  role    = "roles/iam.serviceAccountTokenCreator"\n'
                         '  members = ["serviceAccount:a@b.iam.gserviceaccount.com"]\n}\n',
    "gcp-public-member": 'resource "google_service_account_iam_member" "x" {\n  role   = "roles/iam.serviceAccountTokenCreator"\n'
                         '  member = "allUsers"\n}\n',
    "gcp-primitive": 'resource "google_project_iam_member" "x" {\n  role   = "roles/editor"\n'
                     '  member = "serviceAccount:a@b.iam.gserviceaccount.com"\n}\n',
    "gcp-impersonation-member": 'resource "google_service_account_iam_member" "x" {\n  role   = "roles/iam.serviceAccountUser"\n'
                                '  member = "user:someone@example.com"\n}\n',
}


@pytest.mark.parametrize("rule", list(BAD))
def test_rules_catch_bad_bindings(rule):
    if not use_solution():
        pytest.skip("Kiểm của bộ chấm, chỉ chạy với SOLUTION=1")
    assert any(f"[{rule}]" in p for p in gcp_iam_problems(BAD[rule])), gcp_iam_problems(BAD[rule])


def test_live_vendor_can_impersonate():
    cloud = fdecloud.require_cloud("gcp", cap_usd=5)
    import os
    import subprocess

    vendor = os.environ.get("FDE_GCP_VENDOR_SA", "").strip()
    if not vendor:
        pytest.skip("Cần FDE_GCP_VENDOR_SA: email service account bên nhà cung cấp mà credential của lab dùng")
    project = cloud.env["GOOGLE_CLOUD_PROJECT"]
    with fdecloud.live_stack(ex.path("access"), cloud, variables={"project": project, "vendor_sa_email": vendor}) as stack:
        stack.apply()
        target = stack.output()["customer_sa_email"]
        env = dict(cloud.env)
        token = subprocess.run(["gcloud", "auth", "print-access-token", f"--impersonate-service-account={target}"],
                               env=env, capture_output=True, text=True, timeout=120)
        assert token.returncode == 0 and token.stdout.strip(), token.stderr
    assert not fdecloud.leftovers("gcp", run_id=cloud.run_id, project=project)
